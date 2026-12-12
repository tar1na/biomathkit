"""Latency and throughput on synthetic BMI requests. Use only a local test service."""

import json
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen


def run(_: int) -> float:
    start = time.monotonic()
    request = Request(
        "http://127.0.0.1:8000/v1/calculate/bmi",
        data=b'{"age_years":35,"weight_kg":70,"height_cm":175}',
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=10) as response:
        assert json.load(response)["result"]["category"] == "normal"
    return 1000 * (time.monotonic() - start)


start = time.monotonic()
with ThreadPoolExecutor(max_workers=8) as pool:
    times = sorted(pool.map(run, range(100)))
print(
    json.dumps(
        dict(
            samples=len(times),
            concurrency=8,
            requests_per_second=len(times) / (time.monotonic() - start),
            p50_ms=statistics.median(times),
            p95_ms=times[94],
        )
    )
)
