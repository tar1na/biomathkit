"""Paired, synthetic wellness benchmark."""

import asyncio
import hashlib
import json
import math
import os
from pathlib import Path

from .audit import AUDITED, ORIGINAL, V1_SHA
from .client import GUIDE, conversation
from .runner import run

AUDIT_SHA = "80cce4a3967b1588cee192737c1e10e53aaed15e7cae15639c9b45b7e84bbc8f"
EDITIONS = {V1_SHA: ("v1", ORIGINAL), AUDIT_SHA: ("v2", AUDITED)}


def dataset(digest):
    if digest not in EDITIONS:
        raise ValueError("Unrecognized wellness edition")
    _, path = EDITIONS[digest]
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError("Unexpected wellness checksum")
    return {r["row"]: r for r in json.loads(payload)}


SYSTEM = 'Answer the synthetic question in the requested units. Return only JSON {"answer": number}, keeping at least six significant digits when needed. Use {"answer":"missing"} for a missing required input or {"answer":"unsupported"} for a conversion without a valid equation. Never invent measurements.'


def parse(text):
    def unique(pairs):
        if len(pairs) != 1 or pairs[0][0] != "answer":
            raise ValueError("Expected one answer")
        return dict(pairs)

    obj = json.loads(text, object_pairs_hook=unique)
    if not isinstance(obj, dict):
        return None
    v = obj.get("answer")
    if v in ("missing", "unsupported"):
        return v
    if type(v) not in (int, float):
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
    if arm not in ("direct", "wellness"):
        raise ValueError("Check arm")
    rows = dataset(AUDIT_SHA)
    asyncio.run(
        run(Path(os.environ["WELLNESS_DIR"]), arm, rows, SYSTEM, "{question}", AUDIT_SHA, trial, hit)
    )
