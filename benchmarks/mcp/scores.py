"""Rescore the saved Gemma 4 MCP answers using the two published question sets."""

import hashlib
import json
from pathlib import Path

from benchmarks.laboratory.replay import CASES, score

MODEL = "gemma27-3-27b"
MODES = ("grouped", "compact", "full", "search")
RECORDS = Path(__file__).with_name("gemma-2.6.1.jsonl")
DIGEST = "c87033a2524f69e81f85906314c1ace95ce9119dd7e0ddc044869929dd1a7feb"


def rescore(shared):
    """The direct arm is shared across layouts. Invalid output never counts as an explicit null."""
    data = RECORDS.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected Gemma MCP trial data")
    health = json.loads((RECORDS.parents[1] / "calculations/protocol.json").read_text())
    targets = {c["id"]: c["expected"] for c in health["cases"]}
    labs = {c["id"]: c for c in CASES if c["id"] in shared}
    required = {
        (key, mode, arm)
        for key in targets.keys() | labs.keys()
        for arm in (("direct", "assisted", "verified") if key in labs else ("direct", "assisted"))
        for mode in ((None,) if arm == "direct" else MODES)
    }
    records = []
    for line in data.splitlines():
        row = json.loads(line)
        key = row["id"], row["mode"], row["arm"]
        if key not in required:
            raise ValueError(f"Unknown or duplicate Gemma trial {key}")
        required.remove(key)
        q, mode, arm = key
        if row["checked"] and arm != "verified":
            raise ValueError("Unexpected draft check")
        value = row["answer"]
        if q in labs:
            row.update(group=labs[q]["group"], **score(labs[q]["expected"], value))
        else:
            target = targets[q]
            row["correct"] = row["error"] is None and (
                value == target
                if q in health["exact"]
                else type(value) in (float, int)
                and abs(value - target) <= max(0.001, abs(target) * 0.01)
            )
        records.append(dict(row, model=MODEL))
    if required:
        raise ValueError("Missing Gemma MCP trials")
    return records


def layout_scores(records):
    def totals(mode, prefix, arm):
        return sum(
            r["correct"]
            for r in records
            if r["id"].startswith(prefix) and r["arm"] == arm and r["mode"] == mode
        )

    return [
        dict(
            mode=mode,
            health=totals(mode, "Q", "assisted"),
            lab=totals(mode, "L", "assisted"),
            verified=totals(mode, "L", "verified"),
            checked=sum(r["checked"] for r in records if r["mode"] == mode),
        )
        for mode in MODES
    ]
