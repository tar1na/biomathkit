"""Resumable model experiment. The model chooses all tool inputs. No case keys sent."""

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import random
import threading
from collections import Counter
from pathlib import Path

import httpx

from biomathkit import REGISTRY, __version__, calculate
from biomathkit.core import DatasetUnavailable

from .cases import CASES
from .replay import check, score

MODELS = (
    "gpt-6.2-sol",
    "claude-opus-5-5",
    "gemini-4-argon",
    "gemma27-3-27b",
    "qwen4-max",
    "qwen4-35b-a3b",
    "qwen3.8-omni-flash",
    "qwen3.5-omni-plus",
    "glm-5.4",
    "kimi-k3.1-pro",
    "grok-4.6",
    "gpt-oss-120b",
)
ARMS = ("direct", "assisted", "verified")
ROOT = Path(__file__).resolve().parents[2]
SKILL = (ROOT / "skills/biomathkit/SKILL.md").read_text()
SYSTEM = """Solve the synthetic measurement problem. Use only provided information and available tools. No diagnosis or treatment. Respond only with JSON {"answer":number,"unit":"requested unit","comparator":"="}. Preserve at least six significant figures where possible. Use 1 as the unit string for ratios and scores. Preserve <, <=, >, >=. For missing or not_detected, answer null and retain the target unit and comparator. If the requested conversion is impossible return {"answer":null,"unit":null,"comparator":"unsupported"}. Use exactly the spelling of units in the question."""
ALLOWED = (
    "lab-conversion",
    "lab-panel",
    "egfr",
    "egfr-u25",
    "urine-acr",
    "fib-4",
    "apri",
    "iron-panel",
    "measurement-trend",
    "nutrient-conversion",
    "reference-change",
    "mineral-equivalents",
    "protein-panel",
    "red-cell-indices",
    "homa1",
    "lipid-panel",
)


def signature(node, defs):
    if "$ref" in node:
        return signature(defs[node["$ref"].split("/")[-1]], defs)
    if "anyOf" in node:
        return "|".join(signature(v, defs) for v in node["anyOf"])
    if "properties" in node:
        return (
            "{"
            + ",".join(
                k + ("" if k in node.get("required", []) else "?") + ":" + signature(v, defs)
                for k, v in node["properties"].items()
            )
            + "}"
        )
    if "items" in node:
        return "[" + signature(node["items"], defs) + "]"
    if "enum" in node:
        return "|".join(map(str, node["enum"]))
    if "const" in node:
        return json.dumps(node["const"])
    return node.get("type", "object")


def tools():
    lines = []
    for name in ALLOWED:
        schema = REGISTRY[name].request.model_json_schema()
        lines.append(name + " " + signature(schema, schema.get("$defs", {})))
    return (
        """You can call BioMathKit up to twice. To call it, return only {"calculator":"tool-id","inputs":{...},"field":"result field path without result prefix"}. After a call you receive the actual tool response. For the last call select the field to report. Use observation.value for a lab conversion, observations.0.value for the first panel row, issue_count for inconsistencies. Supply your own inputs. ? means optional.\n"""
        + "\n".join(lines)
    )


TOOLS = tools()


def protocol():
    return dict(
        models=MODELS,
        arms=ARMS,
        cases=CASES,
        system=SYSTEM,
        skill=SKILL,
        tools=TOOLS,
        version=__version__,
        max_tokens=4096,
        seed=250,
    )


def parse(raw):
    obj = json.loads(raw)
    if type(obj) is not dict:
        raise ValueError("object required")
    return obj


def trial(ask, model, arm, c):
    system = SYSTEM
    if arm != "direct":
        system += "\n" + TOOLS
    if arm == "verified":
        system += (
            "\nApply this skill. The host checks a draft against the last call and returns verification before your final reply. This benchmark requires only the specified answer JSON.\n"
            + SKILL
        )
    messages = [dict(role="system", content=system), dict(role="user", content=c["question"])]
    calls = []
    draft = None
    verification = None
    answer = None
    error = None
    try:
        for index in range(3):
            msg = parse(ask(model, messages))
            if "calculator" not in msg or arm == "direct":
                answer = msg
                break
            if index == 2 or msg["calculator"] not in ALLOWED:
                raise ValueError("invalid tool sequence")
            calls.append(msg)
            try:
                result = calculate(msg["calculator"], **msg["inputs"])
            except (TypeError, KeyError, ValueError, DatasetUnavailable):
                result = {"error": "invalid_tool_input"}
            messages.extend(
                [
                    dict(role="assistant", content=json.dumps(msg)),
                    dict(
                        role="user",
                        content="BioMathKit returned " + json.dumps(result, ensure_ascii=False),
                    ),
                ]
            )
        if arm == "verified" and calls and answer is not None:
            draft = answer
            answer = None
            call = calls[-1]
            try:
                verification = calculate(
                    "verify-answer",
                    calculator=call["calculator"],
                    inputs=call["inputs"],
                    field=call["field"],
                    reported_value=draft["answer"],
                    reported_unit=draft["unit"],
                    reported_comparator=draft["comparator"],
                )["result"]
            except (TypeError, KeyError, ValueError, DatasetUnavailable):
                verification = {"error": "claim_not_verifiable"}
            messages.extend(
                [
                    dict(role="assistant", content=json.dumps(draft)),
                    dict(
                        role="user",
                        content="Verification "
                        + json.dumps(verification, ensure_ascii=False)
                        + ". Return only your final answer JSON.",
                    ),
                ]
            )
            answer = parse(ask(model, messages))
    except (ValueError, TypeError, OverflowError, KeyError):
        error = "invalid_output"
    # Measure reporting fidelity separately from correctness of the selected inputs.
    faithful = None
    if calls and answer is not None:
        call = calls[-1]
        try:
            last = calculate(call["calculator"], **call["inputs"])["result"]
            if call["calculator"] == "lab-conversion" and last["observation"]["issue"]:
                target = dict(answer=None, unit=None, comparator="unsupported")
            else:
                claim = calculate(
                    "verify-answer",
                    calculator=call["calculator"],
                    inputs=call["inputs"],
                    field=call["field"],
                    reported_value=None,
                )["result"]
                target = dict(
                    answer=claim["expected"],
                    unit=claim["expected_unit"],
                    comparator=claim["expected_comparator"],
                )
            faithful = score(target, answer)["correct"]
        except (ValueError, TypeError, KeyError, DatasetUnavailable):
            pass
    metrics = score(c["expected"], answer)
    return dict(
        id=c["id"],
        group=c["group"],
        model=model,
        arm=arm,
        answer=answer,
        draft=draft,
        faithful=faithful,
        verification=verification,
        calls=calls,
        error=error,
        **metrics,
    )


class Router:
    def __init__(self, cap):
        base = os.environ["BMK_BENCH_URL"].rstrip("/")
        if not base.startswith("https://"):
            raise ValueError("HTTPS required")
        self.client = httpx.Client(
            base_url=base + "/",
            headers={
                "Authorization": "Bearer " + os.environ["BMK_BENCH_KEY"],
                "Cache-Control": "no-store",
            },
            timeout=120,
        )
        self.lock = threading.Lock()
        self.cost = 0.0
        self.cap = cap

    def __call__(self, model, messages):
        with self.lock:
            if self.cost >= self.cap:
                raise RuntimeError("cost threshold reached")
        res = self.client.post(
            "chat/completions", json=dict(model=model, messages=messages, max_tokens=4096)
        )
        res.raise_for_status()
        with self.lock:
            self.cost += float(res.headers.get("x-litellm-response-cost") or 0)
        data = res.json()
        if data.get("model", "").split("/")[-1] != model:
            raise RuntimeError("route mismatch")
        return data["choices"][0]["message"]["content"]


def report(rows):
    results = {}
    for m in sorted({r["model"] for r in rows}):
        matched = [r for r in rows if r["model"] == m]
        complete = set.intersection(*({r["id"] for r in matched if r["arm"] == arm} for arm in ARMS))
        for arm in ARMS:
            records = [r for r in matched if r["id"] in complete and r["arm"] == arm]

            def rate(key, subset):
                return round(100 * sum(r[key] for r in subset) / len(subset), 2) if subset else None

            results[m + "/" + arm] = dict(
                paired=len(complete),
                accuracy=rate("correct", records),
                numeric=rate(
                    "numeric", [r for r in records if r["group"] not in ("missing", "incompatible")]
                ),
                units=rate("unit", [r for r in records if r["group"] != "incompatible"]),
                refusal=rate("correct", [r for r in records if r["group"] == "incompatible"]),
                missing=rate("correct", [r for r in records if r["group"] == "missing"]),
                faithful=rate("faithful", [r for r in records if r["faithful"] is not None]),
                comparable_replies=sum(r["faithful"] is not None for r in records),
                tool_calls=sum(bool(r["calls"]) for r in records),
                verified_calls=sum(
                    r["verification"] is not None and "matches" in r["verification"] for r in records
                ),
            )
    return results


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--models", nargs="+", choices=MODELS, default=MODELS)
    parser.add_argument("--count", type=int, default=200, choices=range(1, 201))
    parser.add_argument("--workers", type=int, default=3, choices=range(1, 13))
    parser.add_argument("--cap", type=float, required=True)
    args = parser.parse_args()
    check()
    if not math.isfinite(args.cap) or args.cap <= 0 or len(set(args.models)) != len(args.models):
        raise ValueError("Invalid threshold or repeated model")
    args.out.mkdir(exist_ok=True, parents=True)
    manifest = json.dumps(protocol(), ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    path = args.out / "protocol.json"
    if path.exists() and path.read_text() != manifest:
        raise ValueError("Protocol changed. Use a new directory.")
    path.write_text(manifest)
    prior = sorted(args.out.glob("trial-*.json"))
    rows = [json.loads(p.read_text()) for p in prior]
    seen = {(r["model"], r["arm"], r["id"]) for r in rows}
    client = Router(args.cap)
    sample = random.Random(250).sample(CASES, args.count)
    jobs = [(m, a, c) for c in sample for m in args.models for a in ARMS if (m, a, c["id"]) not in seen]
    failures = Counter()

    def task(job):
        try:
            return trial(client, *job)
        except (httpx.HTTPError, RuntimeError) as e:
            return str(e) if isinstance(e, RuntimeError) else type(e).__name__

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        for row in pool.map(task, jobs):
            if isinstance(row, str):
                failures[row] += 1
                continue
            key = "-".join(row[k] for k in ("model", "arm", "id"))
            dest = args.out / ("trial-" + key + ".json")
            tmp = dest.with_suffix(".tmp")
            tmp.write_text(json.dumps(row, allow_nan=False) + "\n")
            tmp.replace(dest)
            rows.append(row)
    summary = dict(
        protocol_sha256=hashlib.sha256(manifest.encode()).hexdigest(),
        completed=len(rows),
        unavailable=failures,
        reported_cost_this_run=client.cost,
        results=report(rows),
    )
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(len(rows), "saved trials.", dict(failures))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    run()
