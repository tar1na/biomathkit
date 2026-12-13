"""One fixed paired evaluation. Only synthetic questions and model-produced tool arguments go on the wire."""

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import random
import re
import threading
import time
from pathlib import Path

import httpx
from cases import CASES

from biomathkit import REGISTRY, __version__, calculate

MODELS = ("gpt-6.2-sol", "claude-opus-5-5", "gemini-4-argon")
SEED = 20261213
MAX_TOKENS = 4096
SYSTEM = """You are answering a synthetic calculation benchmark, not giving medical advice. Solve the problem in the requested unit. Return a JSON object with one field named answer. Its value must be one finite JSON number with at least five significant figures when possible, or null if the requested quantity cannot be determined. Return only the JSON object. No extra text or units. If calculation tools are available, use one call with your own inputs. Otherwise solve the problem yourself. No internet, external code execution or other aids."""
FINAL = "Now give the final answer in the requested unit, using the original JSON format."
ARMS = ("direct", "assisted")
EXACT = {"Q07", "Q40", "Q48"}


def correct(case, value, decimals=2):
    target = case["expected"]
    if case["id"] in EXACT:
        return value == target
    return value is not None and abs(value - target) <= max(
        10 ** (-decimals - 1), abs(target) * 10 ** (-decimals)
    )


def parse(text):
    if not isinstance(text, str):
        raise ValueError
    # Tolerate commentary and Markdown surrounding the final JSON answer.
    blocks = re.findall(r'\{\s*"answer"\s*:[^{}]*\}', text)
    if not blocks:
        raise ValueError
    x = json.loads(blocks[-1])
    if type(x) is not dict or set(x) != {"answer"}:
        raise ValueError
    v = x["answer"]
    if v is not None and (type(v) not in (int, float) or not math.isfinite(v)):
        raise ValueError
    return v, blocks[-1]


def validate():
    assert __version__ == "2.0.0" and len(CASES) == 60
    assert len(set(c["question"] for c in CASES)) == len(CASES)
    for c in CASES:
        r = calculate(c["calculator"], **c["inputs"])["result"]
        for k in c["field"].split("."):
            r = r[k]
        if r != c["expected"]:
            assert abs(c["expected"] - r) < (0.001 if c["id"] == "Q30" else 1e-8), c["id"]


def signature(schema, definitions):
    if "$ref" in schema:
        return signature(definitions[schema["$ref"].split("/")[-1]], definitions)
    if "anyOf" in schema:
        return "|".join(signature(v, definitions) for v in schema["anyOf"] if v.get("type") != "null")
    if "enum" in schema:
        return "|".join(schema["enum"])
    if "items" in schema:
        return "[" + signature(schema["items"], definitions) + "]"
    if "properties" in schema:
        fields = [
            k + ("" if k in schema.get("required", []) else "?") + ":" + signature(v, definitions)
            for k, v in schema["properties"].items()
        ]
        return "{" + ", ".join(fields) + "}"
    if "additionalProperties" in schema:
        return "{nutrient_id:number}"
    return schema.get("type", "value")


def menu(domain):
    methods = sorted({c["calculator"] for c in CASES if c["domain"] == domain})
    specs = []
    for slug in methods:
        schema = REGISTRY[slug].request.model_json_schema()
        specs.append(slug + " " + signature(schema, schema.get("$defs", {})))
    help_text = (
        "Run one BioMathKit 2.0.0 calculation. Encode inputs_json as a JSON object string using the fields below. ? means optional. For age provide exactly one age unit or a pair of dates. Nutrient keys include units such as energy_kcal, protein_g, fiber_g, iron_mg and vitamin_c_mg. Each item needs a short unique ID.\n"
        + "\n".join(specs)
    )
    return dict(
        type="function",
        function=dict(
            name="calculate",
            description=help_text,
            parameters=dict(
                type="object",
                properties=dict(
                    calculator=dict(type="string", enum=methods), inputs_json=dict(type="string")
                ),
                required=["calculator", "inputs_json"],
            ),
        ),
    )


def trial_key(model, arm, c):
    return f"{model}__{arm}__{c['id']}"


def protocol():
    return dict(
        version=__version__,
        models=MODELS,
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        cases_sha256=hashlib.sha256(Path(__file__).with_name("cases.py").read_bytes()).hexdigest(),
        seed=SEED,
        max_tokens=MAX_TOKENS,
        system=SYSTEM,
        final=FINAL,
        menus={d: menu(d) for d in sorted({c["domain"] for c in CASES})},
        tolerance="abs(error) <= max(0.001, 0.01 * abs(expected))",
        exact=sorted(EXACT),
        cases=CASES,
    )


class RequestFailure(Exception):
    pass


class Router:
    def __init__(self, cap):
        base = os.environ["BMK_BENCH_URL"].rstrip("/")
        if not base.startswith("https://"):
            raise ValueError("Use an HTTPS inference endpoint")
        self.client = httpx.Client(
            base_url=base + "/",
            headers={
                "Authorization": "Bearer " + os.environ["BMK_BENCH_KEY"],
                "Cache-Control": "no-cache, no-store",
            },
            timeout=100,
            follow_redirects=False,
        )
        self.lock = threading.Lock()
        self.cap = cap
        self.cost = 0.0
        self.calls = 0

    def request(self, model, messages, tools):
        payload = dict(model=model, messages=messages, max_tokens=MAX_TOKENS)
        if tools:
            payload["tools"] = tools
        for attempt in range(3):
            with self.lock:
                if self.cost >= self.cap:
                    raise RequestFailure("budget")
                self.calls += 1
            try:
                r = self.client.post("chat/completions", json=payload)
                if r.status_code == 429 or r.status_code >= 500:
                    issue = f"http_{r.status_code}"
                elif r.status_code != 200:
                    raise RequestFailure(f"http_{r.status_code}")
                else:
                    d = r.json()
                    with self.lock:
                        self.cost += float(r.headers.get("x-litellm-response-cost") or 0)
                    served = d.get("model", "")
                    if served.split("/")[-1] != model and not re.fullmatch(
                        re.escape(model) + r"-\d{4}-\d{2}-\d{2}", served.split("/")[-1]
                    ):
                        raise RequestFailure("model_mismatch")
                    return d["choices"][0], served
            except httpx.TransportError:
                issue = "network"
            time.sleep(2**attempt)
        raise RequestFailure(issue)


def trial(router, model, arm, c):
    question = c["question"]
    messages = [dict(role="system", content=SYSTEM), dict(role="user", content=question)]
    tool = menu(c["domain"])
    allowed = tool["function"]["parameters"]["properties"]["calculator"]["enum"]
    log = []
    served = []

    def record(status, answer=None, extract=None):
        return dict(
            model=model,
            arm=arm,
            id=c["id"],
            status=status,
            answer=answer,
            extract=extract,
            served=served,
            tools=log,
        )

    for turn in range(3):
        choice, actual = router.request(
            model,
            messages,
            [tool] if arm == "assisted" and turn < 2 and not any(ev["ok"] for ev in log) else None,
        )
        served.append(actual)
        msg = choice["message"]
        calls = msg.get("tool_calls") or []
        if not calls:
            try:
                return record("answered", *parse(msg.get("content")))
            except (ValueError, TypeError, OverflowError):
                return record("length" if choice.get("finish_reason") == "length" else "invalid_answer")
        if arm != "assisted" or turn >= 2 or len(calls) > 4 or any(ev["ok"] for ev in log):
            return record("invalid_tool_sequence")
        # Pass protocol metadata (including signatures) back to the same provider only.
        messages.append(
            {
                k: msg[k]
                for k in ("content", "role", "tool_calls", "provider_specific_fields")
                if k in msg
            }
        )
        for i, call in enumerate(calls):
            event = dict(method=None, ok=False)
            try:
                if i or call["function"]["name"] != "calculate":
                    raise ValueError
                args = json.loads(call["function"]["arguments"])
                if args["calculator"] not in allowed:
                    raise ValueError
                event["method"] = args["calculator"]
                inputs = json.loads(args["inputs_json"])
                if not isinstance(inputs, dict):
                    raise ValueError
                response = calculate(event["method"], **inputs)
                event["ok"] = True
                event["inputs"] = inputs
                event["inputs_sha256"] = hashlib.sha256(
                    json.dumps(inputs, sort_keys=True).encode()
                ).hexdigest()
            except (KeyError, ValueError, TypeError, ArithmeticError, RuntimeError, RecursionError):
                response = dict(
                    error="Invalid input. Check field names, types, units and required values. Request one calculation at a time."
                )
            log.append(event)
            messages.append(
                dict(
                    role="tool",
                    tool_call_id=call["id"],
                    content=json.dumps(response, ensure_ascii=False, allow_nan=False),
                )
            )
        if turn == 1 or any(ev["ok"] for ev in log):
            messages.append(dict(role="user", content=FINAL))


def run():
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    cli.add_argument("--workers", type=int, default=6)
    cli.add_argument("--cap", type=float, default=15.0)
    cli.add_argument("--limit", type=int, default=None)
    args = cli.parse_args()
    validate()
    path = args.directory
    path.mkdir(exist_ok=True, parents=True)
    spec = json.dumps(protocol(), sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    dest = path / "protocol.json"
    if dest.exists() and dest.read_text() != spec:
        raise ValueError("Protocol changed")
    dest.write_text(spec)
    router = Router(args.cap)
    jobs = [(m, a, c) for m in MODELS for a in ARMS for c in CASES]
    random.Random(SEED).shuffle(jobs)

    def work(job):
        name = trial_key(*job)
        f = path / (name + ".json")
        if f.exists():
            return "cached"
        try:
            row = trial(router, *job)
        except RequestFailure as exc:
            print(name, str(exc), flush=True)
            return "error"
        f.write_text(json.dumps(row, ensure_ascii=False) + "\n")
        return row["status"]

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        for i, s in enumerate(pool.map(work, jobs[: args.limit]), 1):
            if i % 12 == 0 or i == len(jobs[: args.limit]):
                print(i, s, "requests", router.calls, "reported cost", round(router.cost, 3), flush=True)


if __name__ == "__main__":
    run()
