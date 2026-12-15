"""Paired, synthetic wellness benchmark."""

import asyncio
import hashlib
import json
import math
import os
from pathlib import Path

from .cases import DATA
from .client import GUIDE, conversation
from .runner import run

DIGEST = "8cad7e06ee91013909029e1aac16ad51b5354b9cbed78066a7193123bf27d86c"
SYSTEM = 'Answer the synthetic question in the requested units. Return only JSON {"answer": number}, keeping at least six significant digits when needed. Use {"answer":"missing"} for a missing required input or {"answer":"unsupported"} for a conversion without a valid equation. Never invent measurements.'


def parse(text):
    obj = json.loads(text.strip().removeprefix("```json").removesuffix("```"))
    if not isinstance(obj, dict):
        return None
    v = obj.get("answer")
    if v in ("missing", "unsupported"):
        return v
    if isinstance(v, bool):
        return None
    x = float(v)
    return x if math.isfinite(x) else None


def hit(r, v):
    ref = r["expected"]
    if isinstance(ref, str):
        return v == ref
    return type(v) in (float, int) and math.isclose(v, ref, rel_tol=1e-5, abs_tol=1e-8)


async def trial(client, http, dep, tools, ins, mode, r):
    system = SYSTEM if mode == "direct" else ins + "\n" + GUIDE + "\n" + SYSTEM
    result = await conversation(client, http, dep, tools, mode, system, r["question"], parse)
    return result


if __name__ == "__main__":
    arm = os.environ["WELLNESS_ARM"]
    if arm not in ("direct", "wellness") or hashlib.sha256(DATA.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check arm and data digest")
    rows = {r["row"]: r for r in json.loads(DATA.read_text())}
    asyncio.run(
        run(Path(os.environ["WELLNESS_DIR"]), arm, rows, SYSTEM, "{question}", DIGEST, trial, hit)
    )
