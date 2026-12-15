"""Smoke-test the installed artifacts from outside the source tree."""

import asyncio
import json
import os
import socket
import subprocess
import sys
import time
from importlib.util import find_spec
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from biomathkit import __version__, calculate

exe = Path(sys.executable).with_name("biomathkit.exe" if os.name == "nt" else "biomathkit")
example = {"age_years": 35, "height_cm": 175, "weight_kg": 70}
reference = calculate("bmi", **example)
assert reference["result"]["category"] == "normal"
subprocess.run([exe, "verify"], check=True)
assert (
    json.loads(
        subprocess.check_output(
            [exe, "calculate", "bmi", "--height-cm", "175", "--weight-kg", "70", "--age-years", "35"]
        )
    )
    == reference
)


def web():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    server = subprocess.Popen([exe, "serve", "--port", str(port)])
    try:
        for _ in range(100):
            if server.poll() is not None:
                raise RuntimeError("Server exited")
            try:
                with urlopen(url + "/ready", timeout=1) as r:
                    if json.load(r)["ready"]:
                        break
            except URLError:
                time.sleep(0.2)
        else:
            raise RuntimeError("Readiness timeout")
        with urlopen(
            Request(
                url + "/v2/calculate/bmi",
                json.dumps(example).encode(),
                {"Content-Type": "application/json"},
            ),
            timeout=10,
        ) as r:
            assert json.load(r) == reference
        if os.getenv("SDK_DIR"):
            subprocess.run(
                ["npm", "test"],
                env=dict(os.environ, BIOMATHKIT_URL=url),
                cwd=os.environ["SDK_DIR"],
                check=True,
            )
    finally:
        server.terminate()
        server.wait(timeout=12)


async def stdio():
    from fastmcp import Client
    from fastmcp.client.transports import StdioTransport

    async with Client(StdioTransport(command=str(exe), args=["mcp"])) as client:
        assert len(await client.list_tools()) == 21
        sleep = await client.call_tool(
            "calculate_sleep",
            {
                "method": "sleep_variability",
                "inputs": {
                    "timezone": "Europe/Tallinn",
                    "episodes": [
                        {"start": "2026-12-01T23:50:00+02:00", "end": "2026-12-02T07:50:00+02:00"},
                        {"start": "2026-12-03T00:10:00+02:00", "end": "2026-12-03T08:10:00+02:00"},
                    ],
                },
            },
        )
        assert sleep.structured_content["result"]["mean_hours"] == 8
        response = await client.call_tool(
            "calculate_body_composition", {"method": "bmi", "inputs": example}
        )
        assert response.structured_content == reference
    async with Client(StdioTransport(command=str(exe), args=["mcp", "--mode", "full"])) as client:
        assert len(await client.list_tools()) == 114
        response = await client.call_tool("bmi", {"inputs": example})
        assert response.structured_content == reference


if "optimization" in sys.argv:
    r = calculate(
        "diet-optimization",
        candidates=[dict(id="a", max_g=400, cost_per_100g=1, nutrients={"energy_kcal": 100})],
        limits={"energy_kcal": {"minimum": 150}},
    )
    assert r["result"]["cost"] == 1.5
else:
    assert find_spec("scipy") is None
if "api" in sys.argv:
    web()
if "mcp" in sys.argv:
    asyncio.run(stdio())
if len(sys.argv) == 1:
    assert find_spec("fastapi") is None and find_spec("fastmcp") is None
print("Installed", __version__, sys.argv[1:] or "library")
