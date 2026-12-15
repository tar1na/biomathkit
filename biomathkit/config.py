"""One startup policy for the CLI, HTTP service and deployment rehearsal."""

import os
import re
from collections.abc import Mapping
from hashlib import sha256
from ipaddress import ip_network
from pathlib import Path
from urllib.parse import urlsplit

from .core import verify_data


class ConfigurationError(ValueError):
    pass


def csv_items(raw: str) -> list[str]:
    return [s.strip() for s in raw.replace("\n", ",").split(",") if s.strip()]


def hash_key(key: str) -> bytes:
    return sha256(key.encode()).digest()


def credentials(raw: str | None, path: str | None) -> tuple[bytes, ...]:
    if raw is not None and path is not None:
        raise ConfigurationError("Choose inline keys or a secret file")
    if path is not None:
        try:
            raw = Path(path).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as err:
            raise ConfigurationError("Unreadable key file") from err
    if raw is None:
        return ()
    keys = csv_items(raw)
    if (
        not keys
        or len(set(keys)) != len(keys)
        or any(not re.fullmatch(r"[a-zA-Z0-9._~-]{32,256}", k) for k in keys)
    ):
        raise ConfigurationError("Require unique bearer keys of 32 to 256 URL-safe characters")
    return tuple(map(hash_key, keys))


class Settings:
    def __init__(self, env: Mapping[str, str] | None = None, *, require_auth: bool = False) -> None:
        opts = {
            k.removeprefix("BIOMATHKIT_"): v
            for k, v in (os.environ if env is None else env).items()
            if k.startswith("BIOMATHKIT_")
        }

        def flag(k: str, default: str = "0") -> bool:
            if opts.get(k, default) not in ("0", "1"):
                raise ConfigurationError(f"Invalid flag {k}")
            return opts.get(k, default) == "1"

        def number(k: str, default: int, maximum: int) -> int:
            value = opts.get(k, str(default))
            if (
                not value.isascii()
                or not value.isdigit()
                or len(value) > 10
                or not 1 <= int(value) <= maximum
            ):
                raise ConfigurationError(f"Invalid {k}")
            return int(value)

        self.host = opts.get("HOST", "127.0.0.1")
        self.port = number("PORT", 8000, 65535)
        self.origins = csv_items(opts.get("CORS_ORIGINS", ""))
        self.hosts = csv_items(opts.get("ALLOWED_HOSTS", "localhost,127.0.0.1"))
        if not self.hosts or any(not re.fullmatch(r"[a-zA-Z0-9.-]+", host) for host in self.hosts):
            raise ConfigurationError("Explicit allowed hosts required")
        for value in self.origins:
            o = urlsplit(value)
            if (
                not o.hostname
                or o.scheme not in ("http", "https")
                or o.username is not None
                or "*" in value
                or o.path
                or o.query
                or o.fragment
                or not re.fullmatch(r"https?://[a-zA-Z0-9.-]+(:[0-9]+)?", value)
                or o.port == 0
            ):
                raise ConfigurationError("Explicit CORS origins required")
        self.proxies = csv_items(opts.get("TRUSTED_PROXIES", ""))
        for proxy in self.proxies:
            if ip_network(proxy).prefixlen == 0:
                raise ConfigurationError("Unrestricted proxy trust refused")
        self.root = opts.get("ROOT_PATH", "")
        if not re.fullmatch(r"(/[A-Za-z0-9_-]+)*", self.root):
            raise ConfigurationError("Invalid root path")
        self.keys = credentials(opts.get("API_KEYS"), opts.get("API_KEYS_FILE"))
        self.operators = credentials(None, opts.get("OPERATOR_KEYS_FILE"))
        if set(self.operators) & set(self.keys):
            raise ConfigurationError("Separate operator and client credentials required")
        if "ENABLE_SPECIALIST" in opts:
            opts["ENABLE_SPECIALIST"] = {"true": "1", "false": "0"}.get(
                opts["ENABLE_SPECIALIST"].lower(), opts["ENABLE_SPECIALIST"]
            )
        self.specialist = flag("ENABLE_SPECIALIST")
        self.mcp = flag("MCP_ENABLED")
        self.metrics = flag("METRICS_ENABLED", "1")
        self.limit = number("RATE_LIMIT", 120, 10**7)
        self.batch = number("MAX_BATCH_SIZE", 100, 100)
        self.body = number("MAX_BODY_BYTES", 1048576, 16777216)
        self.timeout = number("REQUEST_TIMEOUT", 15, 300)
        self.concurrency = number("MAX_CONCURRENCY", 32, 1024)
        self.log_level = opts.get("LOG_LEVEL", "INFO").upper()
        if self.log_level not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            raise ConfigurationError("Invalid log level")
        self.redis_url = opts.get("REDIS_URL")
        self.source_url = opts.get("SOURCE_URL")
        if self.source_url and not self.source_url.startswith("https://"):
            raise ConfigurationError("Source URL must be HTTPS")
        native_public = self.host not in ("localhost", "127.0.0.1", "::1") and not flag(
            "LOCAL_CONTAINER"
        )
        if (
            flag("REQUIRE_AUTH")
            or require_auth
            or self.mcp
            or native_public
            or self.proxies
            or self.origins
        ) and not self.keys:
            raise ConfigurationError("Configure client keys for shared access")
        verify_data()
