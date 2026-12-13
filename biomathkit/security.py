"""Bound the ASGI request before deserialization. Never log inputs or headers."""

import asyncio
import json
import logging
import secrets
import time
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import uuid4

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram, ProcessCollector
from starlette.requests import ClientDisconnect, Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .config import Settings, hash_key

LOG = logging.getLogger("biomathkit")
PUBLIC = {
    "/",
    "/health",
    "/ready",
    "/version",
    "/source",
    "/docs",
    "/docs/oauth2-redirect",
    "/redoc",
    "/openapi.json",
    "/v2/units",
    "/v2/populations",
    "/v2/nutrients",
    "/v2/activity-levels",
    "/v2/calculators",
    "/v2/datasets",
    "/v2/references",
}


class Stats:
    def __init__(self) -> None:
        self.registry = CollectorRegistry()
        ProcessCollector(registry=self.registry)
        self.count = Counter("biomathkit_requests", "Requests", ["status"], registry=self.registry)
        self.duration = Histogram("biomathkit_seconds", "Request duration", registry=self.registry)
        self.active = Gauge("biomathkit_active", "Active requests", registry=self.registry)


class Limiter:
    def __init__(self, cfg: Settings) -> None:
        self.window = 0
        self.counts: dict[str, int] = {}
        self.redis: Any = None
        if cfg.redis_url:
            from redis.asyncio import Redis

            self.redis = Redis.from_url(cfg.redis_url, socket_timeout=2, socket_connect_timeout=2)

    async def allow(self, bucket: str, n: int, limit: int) -> bool:
        window = int(time.time()) // 60
        if self.redis:
            async with self.redis.pipeline(transaction=True) as p:
                key = f"biomathkit:{window}:{bucket}"
                p.incrby(key, n)
                p.expire(key, 120)
                used, _ = await p.execute()
                return bool(used <= limit)
        if self.window != window:
            self.counts.clear()
            self.window = window
        if bucket not in self.counts and len(self.counts) >= 50000:
            return False
        used = self.counts.get(bucket, 0)
        if used + n > limit:
            return False
        self.counts[bucket] = used + n
        return True


class Gate:
    def __init__(self, app: ASGIApp, cfg: Settings, stats: Stats, limiter: Limiter) -> None:
        self.app, self.cfg, self.stats, self.limiter = app, cfg, stats, limiter
        self.slots = asyncio.Semaphore(cfg.concurrency)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = time.monotonic()
        ident = uuid4().hex
        status = 0

        async def respond(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                message["headers"].extend(
                    [
                        (b"x-request-id", ident.encode()),
                        (b"cache-control", b"no-store"),
                        (b"x-content-type-options", b"nosniff"),
                    ]
                )
            await send(message)

        async def error(code: int, msg: str) -> None:
            headers = {
                401: {"WWW-Authenticate": "Bearer"},
                429: {"Retry-After": str(60 - int(time.time()) % 60)},
            }.get(code, {})
            await JSONResponse({"error": {"code": msg, "request_id": ident}}, code, headers)(
                scope, receive, respond
            )

        self.stats.active.inc()
        try:
            async with asyncio.timeout(self.cfg.timeout):
                await self.process(scope, receive, respond, error)
        except ClientDisconnect:
            pass
        except TimeoutError:
            if not status:
                await error(504, "timeout")
        except Exception:
            if not status:
                await error(500, "internal_error")
        finally:
            elapsed = time.monotonic() - started
            self.stats.active.dec()
            self.stats.count.labels(str(status)).inc()
            self.stats.duration.observe(elapsed)
            LOG.info(
                json.dumps(
                    dict(
                        id=ident,
                        route=getattr(scope.get("route"), "path", "unknown"),
                        status=status,
                        seconds=round(elapsed, 6),
                    )
                )
            )

    async def process(
        self, scope: Scope, receive: Receive, send: Send, error: Callable[[int, str], Awaitable[None]]
    ) -> None:
        req = Request(scope, receive)
        path = scope["path"].removeprefix(scope.get("root_path", ""))
        cfg = self.cfg
        origin = req.headers.get("origin")
        if (
            origin
            and origin not in cfg.origins
            and origin != f"{req.url.scheme}://{req.headers.get('host')}"
        ):
            return await error(403, "origin_denied")
        public = req.method in ("GET", "HEAD") and (
            path in PUBLIC or path.startswith("/v2/calculators/")
        )
        if path == "/metrics" and (not cfg.metrics or not cfg.operators):
            return await error(404, "disabled")
        if path.startswith("/mcp") and not cfg.mcp:
            return await error(404, "disabled")
        ip = hash_key(req.client.host if req.client else "local").hex()
        if path not in ("/health", "/ready") and not await self.limiter.allow(
            "ip:" + ip, 1, max(300, cfg.limit * 5)
        ):
            return await error(429, "ip_limit")
        bucket = "local"
        keys = cfg.operators if path == "/metrics" else cfg.keys
        if not public and keys:
            auth = req.headers.getlist("authorization")
            prefix, _, token = (auth[0] if len(auth) == 1 else "").partition(" ")
            digest = hash_key(token)
            if prefix.lower() != "bearer" or not any([secrets.compare_digest(digest, k) for k in keys]):
                return await error(401, "unauthorized")
            bucket = digest.hex()
        if self.slots.locked():
            return await error(503, "busy")
        async with self.slots:
            cost = 1
            if req.method == "POST":
                if (
                    req.headers.get("content-type", "").split(";")[0].strip().lower()
                    != "application/json"
                ):
                    return await error(415, "json_required")
                body = bytearray()
                async for part in req.stream():
                    if len(body) + len(part) > cfg.body:
                        return await error(413, "too_large")
                    body.extend(part)
                if path == "/v2/batch":
                    try:
                        items = json.loads(body)
                    except (ValueError, RecursionError):
                        return await error(422, "invalid_json")
                    if not isinstance(items, list) or not 1 <= len(items) <= cfg.batch:
                        return await error(422, "batch_size")
                    cost = len(items)
                original = receive
                delivered = False

                async def replay() -> Message:
                    nonlocal delivered
                    if delivered:
                        return await original()
                    delivered = True
                    return {"type": "http.request", "body": bytes(body), "more_body": False}

                receive = replay
            if not public and not await self.limiter.allow(bucket, cost, cfg.limit):
                return await error(429, "rate_limit")
            await self.app(scope, receive, send)
