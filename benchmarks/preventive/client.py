"""Shared inference for paired trials. No question keys or notes in the output."""

import asyncio
import json
import re
import time

import httpx

from benchmarks.mcp.compare import compact
from biomathkit import catalog as catalog_map

GUIDE = "Use BioMathKit for matching methods. Search once. If no eligible calculator exists, stop and explain the limitation. Never substitute another equation or guess. Use at most four tool calls including discovery. Return a JSON answer."


class Infra(Exception):
    pass


async def ask(http, dep, msgs, tools):
    payload = dict(model=dep.route, temperature=0, max_tokens=4096, messages=msgs)
    if tools:
        payload["tools"] = tools
    for turn in range(3):
        try:
            r = await http.post("chat/completions", json=payload)
            if r.status_code == 200:
                reply = r.json()
                if (
                    not dep.verify(r.headers, reply["model"])
                    or float(r.headers.get("x-litellm-response-cost") or 0) != 0
                ):
                    raise RuntimeError("Deployment or cost changed")
                return reply["choices"][0], reply["usage"]
            if r.status_code in {400, 401, 402, 403, 404, 413, 422}:
                raise RuntimeError(f"Route refused HTTP {r.status_code}")
            reason = "HTTP " + str(r.status_code)
        except httpx.TransportError as e:
            reason = type(e).__name__
        await asyncio.sleep(2**turn)
    raise Infra(reason)


async def conversation(client, http, dep, tools, mode, system, user, parse):
    msgs = [dict(role="system", content=system), dict(role="user", content=user)]
    stopped = None
    repeated = 0
    searched = False
    described = False
    log = []
    usage = [0, 0]
    v = None
    err = None
    expr = False
    start = time.monotonic()
    for _ in range(5):
        defs = tools if mode != "direct" and len(log) < 4 else []
        if searched:
            defs = [t for t in defs if t["function"]["name"] != "find_calculator"]
        if described:
            defs = [t for t in defs if t["function"]["name"] != "describe_calculator"]
        choice, counts = await ask(http, dep, msgs, defs)
        usage[0] += counts["prompt_tokens"]
        usage[1] += counts["completion_tokens"]
        message = choice["message"]
        calls = message.get("tool_calls") or []
        if not calls:
            reply = message.get("content") or ""
            expr = bool(re.search(r'[Aa]nswer":\s*"?str\(', reply))
            try:
                v = parse(reply)
            except (ValueError, TypeError, OverflowError):
                v = None
            if v is None:
                err = "unparsed"
            break
        if not defs or len(log) + len(calls) > 4:
            err = "invalid_sequence"
            break
        msgs.append(dict(role="assistant", content=message.get("content"), tool_calls=calls))
        for call in calls:
            name = call["function"]["name"]
            if name == "find_calculator":
                if searched:
                    repeated += 1
                    stopped = "discovery_limit"
                    break
                searched = True
            if name == "describe_calculator":
                if described:
                    repeated += 1
                    stopped = "discovery_limit"
                    break
                described = True
            known = any(t["function"]["name"] == name for t in defs)
            e = dict(tool=name if known else "unknown", ok=False, method=None)
            log.append(e)
            out = {"error": "Invalid tool or arguments."}
            try:
                args = json.loads(call["function"]["arguments"])
                if not known or not isinstance(args, dict):
                    raise ValueError()
                res = await client.call_tool(name, args, raise_on_error=False)
                if res.is_error:
                    out = {"error": res.content[0].text[:350]}
                else:
                    out = res.structured_content
                    e["ok"] = True
                    if name == "find_calculator":
                        e["status"] = out["status"]
                        if out["stop"]:
                            stopped = out["status"]
                            break
                    if "result" in out and out.get("calculator") in catalog_map(
                        include_specialist=mode == "specialist"
                    ):
                        e["method"] = out["calculator"]
            except (ValueError, KeyError, TypeError, RecursionError):
                pass
            msgs.append(dict(role="tool", tool_call_id=call["id"], content=compact(out)))
        if stopped:
            break
    return dict(
        stopped=stopped,
        repeated=repeated,
        value=v,
        error=err,
        calls=log,
        expression=expr,
        seconds=round(time.monotonic() - start, 3),
        prompt_tokens=usage[0],
        completion_tokens=usage[1],
    )
