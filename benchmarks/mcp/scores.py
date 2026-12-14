"""Rescore the saved MCP answers using the two published question sets."""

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


CLOUD_RECORDS = RECORDS.with_name("cloud-2.6.1.jsonl")
CLOUD_DIGEST = "7b0df3aea068294bd6f80fd5c1672b81d2b511c51678d758282030053c5ffc1b"
ROUTES = {"claude-opus-5-5": "claude-opus-5-5", "gpt-6.2-sol": "openai/gpt-6.2-sol"}


def cloud_results(shared):
    """Require one direct and two full MCP answers per model and shared question."""
    data = CLOUD_RECORDS.read_bytes()
    if hashlib.sha256(data).hexdigest() != CLOUD_DIGEST:
        raise ValueError("Unexpected cloud MCP trial data")
    labs = {c["id"]: c for c in CASES if c["id"] in shared}
    required = {
        (model, key, arm)
        for model in ROUTES
        for key in labs
        for arm in ("direct", "assisted", "verified")
    }
    records = []
    for line in data.splitlines():
        row = json.loads(line)
        model, key, arm = row["model"], row["id"], row["arm"]
        if (model, key, arm) not in required or row["route"] != ROUTES[model]:
            raise ValueError("Unexpected model, route or duplicate trial")
        required.remove((model, key, arm))
        if row["mode"] != (None if arm == "direct" else "full") or (arm == "direct" and row["calls"]):
            raise ValueError("Wrong tool interface")
        if row["checked"] and arm != "verified":
            raise ValueError("Unexpected draft check")
        if row["error"] and row["answer"] is not None:
            raise ValueError("Invalid trial contains an answer")
        question = labs[key]
        row.update(group=question["group"], **score(question["expected"], row["answer"]))
        records.append(row)
    if required:
        raise ValueError("Missing full MCP trial")
    return records
