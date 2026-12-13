"""Run another cohort against the frozen questions, prompts and scoring rules."""

import argparse
import concurrent.futures
import hashlib
import json
import math
import random
import re
from pathlib import Path

import httpx
from evaluate import ARMS, CASES, SEED, RequestFailure, Router, protocol, trial, trial_key, validate

LABELS = {
    "gemma27-3-27b": "Gemma 4 26B A4B IT (AWQ)",
    "qwen4-max": "Qwen4 Max",
    "qwen4-35b-a3b": "Qwen4 35B A3B",
    "qwen3.8-omni-flash": "Qwen3.8 Omni Flash",
    "qwen3.5-omni-plus": "Qwen3.5 Omni Plus",
    "glm-5.4": "GLM-5.4",
    "kimi-k3.1-pro": "Kimi K3.1 Pro",
    "grok-4.6": "Grok 4.6",
    "gpt-oss-120b": "GPT-OSS 120B",
}


def streamed(client, url, payload):
    """Ignore reasoning deltas and require a complete response from one route."""
    with client.stream("POST", url, json=dict(payload, stream=True)) as response:
        if response.status_code != 200:
            return response
        text = []
        finish = None
        unexpected_call = False
        for line in response.iter_lines():
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            if chunk.get("model") != payload["model"]:
                raise RequestFailure("model_mismatch")
            for part in chunk.get("choices", []):
                if part["index"] != 0:
                    raise RequestFailure("unexpected_choice")
                delta = part.get("delta") or {}
                unexpected_call |= bool(delta.get("tool_calls"))
                text.append(delta.get("content") or "")
                finish = part.get("finish_reason") or finish
        else:
            raise RequestFailure("incomplete_stream")
        if not finish:
            raise RequestFailure("missing_finish_reason")
        message = {"role": "assistant", "content": "".join(text)}
        if unexpected_call:
            # There are no tools on this turn. Let trial() reject an unsolicited call.
            message["tool_calls"] = [{}]
        choice = {"message": message, "finish_reason": finish}
        return httpx.Response(
            200,
            headers={"x-litellm-response-cost": response.headers.get("x-litellm-response-cost", "0")},
            json={"model": payload["model"], "choices": [choice]},
        )


class RouteClient:
    """Preserve the full deployment ID on the wire, including a provider prefix."""

    def __init__(self, client, models, stream_text):
        self.stream_text = stream_text
        self.client = client
        self.routes = {m.split("/")[-1]: m for m in models}
        if len(self.routes) != len(models):
            raise ValueError("Ambiguous route names")

    def post(self, url, *, json):
        route = self.routes[json["model"]]
        payload = dict(json, model=route)
        if route == "gpt-oss-120b":
            # This endpoint rejects its own optional metadata on assistant history.
            payload["messages"] = [
                {k: v for k, v in msg.items() if k != "provider_specific_fields"}
                for msg in payload["messages"]
            ]
        if self.stream_text and not payload.get("tools"):
            return streamed(self.client, url, payload)
        return self.client.post(url, json=payload)


class AdditionalRouter(Router):
    def __init__(self, cap, models, timeout=210, stream_text=False):
        super().__init__(cap)
        self.client.timeout = httpx.Timeout(timeout)
        self.client = RouteClient(self.client, models, stream_text)

    def request(self, model, messages, tools):
        choice, served = super().request(model.split("/")[-1], messages, tools)
        if served != model:
            raise RequestFailure("model_mismatch")
        return choice, served


def filename(model, arm, case):
    return trial_key(model.replace("/", "_"), arm, case) + ".json"


def probe(router, model):
    """Check that the endpoint accepts both turns before starting a new model."""
    tool = dict(
        type="function",
        function=dict(
            name="echo_number",
            description="Echo a number",
            parameters=dict(type="object", properties={"n": {"type": "number"}}, required=["n"]),
        ),
    )
    messages = [dict(role="user", content="Use echo_number once to echo 12 then relay the result.")]
    choice, _ = router.request(model, messages, [tool])
    msg = choice["message"]
    calls = msg.get("tool_calls") or []
    if len(calls) != 1 or calls[0]["function"]["name"] != "echo_number":
        raise RequestFailure("missing echo tool call")
    messages.append(
        {k: msg[k] for k in ("content", "role", "tool_calls", "provider_specific_fields") if k in msg}
    )
    messages.append(dict(role="tool", tool_call_id=calls[0]["id"], content='{"n":12}'))
    messages.append(dict(role="user", content="Now give the final answer in the original format."))
    choice, _ = router.request(model, messages, None)
    if not choice["message"].get("content"):
        raise RequestFailure("no final text")


def frozen_protocol():
    """Check the published key before using its exact values on every platform."""
    data = Path(__file__).with_name("protocol.json").read_bytes()
    if (
        hashlib.sha256(data).hexdigest()
        != "85ae7e1d1d4c422ee3a13a8a976e3f79ce4638c2567f0f701b4379b4e6df0380"
    ):
        raise ValueError("Frozen protocol checksum mismatch")
    saved = json.loads(data)
    local = json.loads(json.dumps(protocol()))
    # Platform math libraries can round log, exp and cos differently.
    # Only floating-point key values may vary. Never change the scoring threshold.
    for expected, actual in zip(saved["cases"], local["cases"], strict=True):
        x, y = expected["expected"], actual["expected"]
        if type(x) is float and type(y) is float and math.isclose(x, y, rel_tol=1e-12, abs_tol=1e-12):
            actual["expected"] = x
        if actual != expected:
            raise ValueError(f"Calculation benchmark changed at {expected['id']}")
    if local != saved:
        fields = sorted(k for k in local.keys() | saved.keys() if local.get(k) != saved.get(k))
        raise ValueError(f"Benchmark protocol differs in {fields}")
    return saved


def run():
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    cli.add_argument("--model", help="Check and run a single chat route instead of the published group")
    cli.add_argument("--timeout", type=float, default=210, help="Timeout per request in seconds")
    cli.add_argument(
        "--stream-text", action="store_true", help="Stream turns without tools for slow endpoints"
    )
    cli.add_argument("--workers", type=int, default=6)
    cli.add_argument("--cap", type=float, default=10)
    args = cli.parse_args()
    validate()
    if args.model is not None:
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]*(?:/[a-zA-Z0-9_.:-]+)?", args.model):
            cli.error("Supply a model ID")
        path, models = args.directory, (args.model,)
    else:
        path, models = args.directory, tuple(LABELS)
    path.mkdir(exist_ok=True, parents=True)
    spec = dict(frozen_protocol(), models=models)
    dest = path / "protocol.json"
    frozen = json.dumps(spec, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    if dest.exists() and dest.read_text() != frozen:
        raise ValueError("Batch changed")
    router = AdditionalRouter(args.cap, models, args.timeout, args.stream_text)
    if args.model and not dest.exists():
        probe(router, args.model)
    dest.write_text(frozen)
    jobs = [(m, a, c) for m in models for a in ARMS for c in CASES]
    random.Random(SEED).shuffle(jobs)

    def work(job):
        f = path / filename(*job)
        if f.exists():
            return
        try:
            row = trial(router, *job)
        except RequestFailure as exc:
            print(f.name, str(exc), flush=True)
            return
        if args.stream_text:
            row["stream_text"] = True
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
        tmp.replace(f)

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        for i, _ in enumerate(pool.map(work, jobs), 1):
            if i % 12 == 0:
                print(i, "requests", router.calls, "reported cost", round(router.cost, 3), flush=True)
    if any(not (path / filename(*job)).exists() for job in jobs):
        raise SystemExit("Incomplete batch. Resume to fill missing trials.")


if __name__ == "__main__":
    run()
