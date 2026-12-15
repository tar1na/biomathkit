import asyncio
import hashlib
import json
import os
import random
import sys
from pathlib import Path

import httpx
from fastmcp import Client

from benchmarks.laboratory.routes import resolve
from benchmarks.mcp.compare import ROUTE, catalog, compact
from biomathkit import __version__
from biomathkit.mcp import build_mcp

from .client import GUIDE, Infra


def sha(b):
    return hashlib.sha256(b).hexdigest()


def adapter_hash():
    """Identify changes to discovery behavior even if tools/list is unchanged."""
    package = Path(__file__).resolve().parents[2] / "biomathkit"
    return sha(b"\0".join((package / name).read_bytes() for name in ("mcp.py", "mcp_catalog.py")))


def tasks(records, cases, mode):
    ids = list(cases)
    rng = random.Random(262)
    rng.shuffle(ids)
    for i in ids:
        path = records / f"{i:04d}-{mode}.json"
        if not path.exists():
            yield path, i, mode


async def run(root, mode, cases, system, template, source, trial, hit):
    records = root / "trials"
    records.mkdir(parents=True, exist_ok=True)
    for existing in root.glob("*-protocol.json"):
        if json.loads(existing.read_bytes())["source"] != source:
            raise ValueError("Question set changed. Use a fresh directory.")
    base = os.environ["BMK_BENCH_URL"].rstrip("/")
    if not base.startswith("https://"):
        raise ValueError("An HTTPS endpoint is required")
    async with (
        httpx.AsyncClient(
            base_url=base + "/",
            headers={
                "Authorization": "Bearer " + os.environ["BMK_BENCH_KEY"],
                "Cache-Control": "no-store",
            },
            timeout=125,
        ) as http,
        Client(build_mcp("compact", include_specialist=mode == "specialist")) as client,
    ):
        entries = (await http.get("model/info")).raise_for_status().json()["data"]
        dep = resolve(entries, ROUTE)
        meta = next(r["model_info"] for r in entries if r["model_name"] == ROUTE)
        if dep.provider != "hosted_vllm" or any(
            meta.get(k) != 0 for k in ("input_cost_per_token", "output_cost_per_token")
        ):
            raise RuntimeError("Only a zero-rate hosted vLLM route may be used")
        tools, size = await catalog(client)
        ins = getattr(client, "instructions", None) or getattr(
            client.initialize_result, "instructions", None
        )
        assert ins and len(tools) == 5
        pin = root / (mode + "-protocol.json")
        direct = root / "direct-protocol.json"
        if direct.exists() and json.loads(direct.read_bytes())["deployment_hash"] != dep.fingerprint:
            raise RuntimeError("Deployment changed")
        spec = dict(
            version=__version__,
            model=ROUTE,
            provider=dep.provider,
            deployment_hash=dep.fingerprint,
            tools_hash=sha(compact(tools).encode()),
            instructions=ins,
            guide=GUIDE,
            system=system,
            template=template,
            temperature=0,
            max_tokens=4096,
            max_calls=4,
            seed=262,
            source=source,
        )
        if mode != "direct":
            spec["adapter_hash"] = adapter_hash()
        if not pin.exists() and any(records.glob(f"*-{mode}.json")):
            raise ValueError("Existing trials without a protocol file. Use a fresh directory.")
        if pin.exists():
            if spec != json.loads(pin.read_bytes()):
                raise ValueError("Protocol changed. Use a fresh directory.")
        else:
            pin.write_text(json.dumps(spec, indent=2))
        print("verified", dep.provider, __version__, size, len(tools), flush=True)
        sem = asyncio.Semaphore(int(os.getenv("JOBS", 8)))
        done = 0

        async def dispatch(path, i, mode):
            nonlocal done
            async with sem:
                r = cases[i]
                try:
                    record = await trial(
                        client,
                        http,
                        dep,
                        tools,
                        ins,
                        mode,
                        r,
                    )
                except Infra as e:
                    print("incomplete", i, mode, e, flush=True)
                    return
                record.update(row=i, mode=mode, source=source, correct=hit(r, record["value"]))
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps(record, allow_nan=False))
                tmp.replace(path)
                done += 1
                if done % 50 == 0:
                    print(done, "completed", flush=True)

        todo = list(tasks(records, cases, mode))
        if "--probe" in sys.argv:
            todo = todo[:8]
        print("running", len(todo), flush=True)
        await asyncio.gather(*(dispatch(*job) for job in todo))
        print("remaining", len(list(tasks(records, cases, mode))), flush=True)
