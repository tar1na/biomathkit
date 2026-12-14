"""Resumable model experiment. The model chooses all tool inputs. No case keys sent."""

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import random
import re
import threading
from collections import Counter
from pathlib import Path

import httpx

from biomathkit import REGISTRY, __version__, calculate
from biomathkit.core import DatasetUnavailable

from .cases import CASES
from .replay import check, score
from .routes import pin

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
# Preserve the exact instruction set used in the published comparison.
SKILL = Path(__file__).with_name("skill-2.5.0.md").read_text()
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
        outputs = REGISTRY[name].response.model_fields["result"].annotation.model_fields
        lines.append(
            name + " " + signature(schema, schema.get("$defs", {})) + " -> " + ", ".join(outputs)
        )
    return (
        """You can call BioMathKit up to twice. To call it, return only {"calculator":"tool-id","inputs":{...},"field":"result field path without result prefix"}. After a call you receive the actual tool response. For the last call select the field to report. Use observation.value for a lab conversion, observations.0.value for the first panel row, issue_count for inconsistencies. Supply your own inputs. ? means optional.\n"""
        + "\n".join(lines)
    )


TOOLS = tools()


def sample_cases():
    # Keep every pilot prefix stable when extending the run, including all groups early.
    rng = random.Random(250)
    buckets = {k: [c for c in CASES if c["group"] == k] for k in sorted({c["group"] for c in CASES})}
    for group in buckets.values():
        rng.shuffle(group)
    result = []
    while remaining := [group for group in buckets.values() if group]:
        rng.shuffle(remaining)
        result.extend(group.pop() for group in remaining)
    return result


def protocol(*, version=__version__):
    return dict(
        models=MODELS,
        arms=ARMS,
        cases=CASES,
        system=SYSTEM,
        skill=SKILL,
        tools=TOOLS,
        version=version,
        max_tokens=4096,
        seed=250,
        order=[c["id"] for c in sample_cases()],
        parsing="Single JSON object, optionally wrapped in one Markdown code fence.",
        verification="Replay the chosen path, using the single measurement for a lab conversion when omitted.",
        absolute_tolerance=1e-8,
        relative_tolerance=1e-5,
    )


def unique_object(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("ambiguous duplicate JSON property")
    return result


def finite(token):
    number = float(token)
    if not math.isfinite(number):
        raise ValueError("nonfinite model output")
    return int(token) if token.lstrip("-").isdecimal() else number


def parse(raw):
    fenced = re.fullmatch(r"\s*```(?:json)?[ \t]*\r?\n(.*?)\r?\n```\s*", raw, re.DOTALL | re.IGNORECASE)
    if fenced:
        raw = fenced[1]
    obj = json.loads(
        raw, object_pairs_hook=unique_object, parse_constant=finite, parse_float=finite, parse_int=finite
    )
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
                    field=call.get("field"),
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
    except (ValueError, TypeError, OverflowError, KeyError, RecursionError):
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
                    field=call.get("field"),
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


class RouteFailure(RuntimeError):
    """Infrastructure or routing problem, excluded from model accuracy."""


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
        self.deployment = None
        self.suspended = threading.Event()

    def __call__(self, model, messages):
        with self.lock:
            if self.cost >= self.cap:
                raise RouteFailure("cost_threshold")
        if self.suspended.is_set() or (self.deployment and self.deployment.model != model):
            raise RouteFailure("route_suspended")
        route = self.deployment.route if self.deployment else model
        res = self.client.post(
            "chat/completions", json=dict(model=route, messages=messages, max_tokens=4096)
        )
        with self.lock:
            try:
                cost = float(res.headers.get("x-litellm-response-cost") or 0)
                if not math.isfinite(cost) or cost < 0:
                    raise ValueError
            except ValueError as exc:
                self.cost = self.cap
                raise RouteFailure("invalid_cost") from exc
            self.cost += cost
        if not res.is_success:
            if res.status_code in {401, 402, 403}:
                self.suspended.set()
            raise RouteFailure(f"http_{res.status_code}")
        try:
            data = res.json()
            if self.deployment and not self.deployment.verify(res.headers, data.get("model")):
                self.suspended.set()
                raise RouteFailure("deployment_mismatch")
            if data["model"].split("/")[-1] != model:
                raise RouteFailure("model_mismatch")
            choice = data["choices"][0]
            text = choice["message"].get("content")
            if choice.get("finish_reason") == "length":
                # A token limit ends the trial as a model failure.
                return ""
            if not isinstance(text, str):
                raise TypeError
            return text
        except (ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
            raise RouteFailure("malformed_response") from exc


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
    parser.add_argument(
        "--pin-litellm",
        action="store_true",
        help="Pin one model to the LiteLLM provider, route and deployment ID. Use a separate output directory per model.",
    )
    parser.add_argument("--models", nargs="+", choices=MODELS, required=True)
    parser.add_argument("--count", type=int, default=200, choices=range(1, 201))
    parser.add_argument("--workers", type=int, default=3, choices=range(1, 13))
    parser.add_argument("--cap", type=float, required=True)
    args = parser.parse_args()
    if args.pin_litellm and len(args.models) != 1:
        parser.error("--pin-litellm requires exactly one model")
    if not args.pin_litellm and (args.out / "route.json").exists():
        parser.error("Use --pin-litellm to resume a pinned run")
    check()
    if not math.isfinite(args.cap) or args.cap <= 0 or len(set(args.models)) != len(args.models):
        raise ValueError("Invalid threshold or repeated model")
    args.out.mkdir(exist_ok=True, parents=True)
    manifest = json.dumps(protocol(), ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    path = args.out / "protocol.json"
    if path.exists() and path.read_text() != manifest:
        raise ValueError("Protocol changed. Use a new directory.")
    prior = sorted(args.out.glob("trial-*.json"))
    if prior and not path.exists():
        raise ValueError("Cannot resume trials without their protocol")
    if not path.exists():
        path.write_text(manifest)
    rows = [json.loads(p.read_text()) for p in prior]
    seen = {(r["model"], r["arm"], r["id"]) for r in rows}
    if len(seen) != len(rows):
        raise ValueError("Duplicate trial in saved results")
    cases = {c["id"]: c for c in CASES}
    for r in rows:
        if r["model"] not in MODELS or r["arm"] not in ARMS or r["id"] not in cases:
            raise ValueError("Saved trial outside protocol")
        case = cases[r["id"]]
        recomputed = score(case["expected"], r["answer"])
        if r["group"] != case["group"] or any(r[k] != v for k, v in recomputed.items()):
            raise ValueError("Saved score does not match the final answer")
    client = Router(args.cap)
    if args.pin_litellm:
        try:
            client.deployment = pin(client.client, args.out, args.models[0], bool(rows))
        except Exception:
            client.client.close()
            raise
    sample = sample_cases()[: args.count]
    jobs = [(m, a, c) for c in sample for m in args.models for a in ARMS if (m, a, c["id"]) not in seen]
    failures = Counter()
    unavailable = []

    def task(job):
        try:
            return trial(client, *job)
        except (httpx.HTTPError, RouteFailure) as e:
            return str(e) if isinstance(e, RuntimeError) else type(e).__name__

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        futures = {pool.submit(task, job): job for job in jobs}
        for future in concurrent.futures.as_completed(futures):
            model, arm, case = futures[future]
            row = future.result()
            if isinstance(row, str):
                failures[row] += 1
                unavailable.append(dict(model=model, arm=arm, id=case["id"], reason=row))
                continue
            key = "-".join(row[k] for k in ("model", "arm", "id"))
            dest = args.out / ("trial-" + key + ".json")
            tmp = dest.with_suffix(".tmp")
            tmp.write_text(json.dumps(row, allow_nan=False) + "\n")
            tmp.replace(dest)
            rows.append(row)
    client.client.close()
    summary = dict(
        protocol_sha256=hashlib.sha256(manifest.encode()).hexdigest(),
        completed=len(rows),
        unavailable=failures,
        unavailable_trials=unavailable,
        reported_cost_this_run=client.cost,
        results=report(rows),
    )
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(len(rows), "saved trials.", dict(failures))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    run()
