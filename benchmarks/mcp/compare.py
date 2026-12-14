"""Measure four MCP surfaces, optionally with a local Gemma deployment and synthetic cases."""

import argparse
import asyncio
import json
import math
import os
from pathlib import Path
from statistics import median
from time import perf_counter

import httpx
from fastmcp import Client

from biomathkit import REGISTRY, calculate
from biomathkit.mcp import build_mcp
from examples.cases import CASES

MODES = ("grouped", "full", "compact", "search")
ROUTE = "gemma27-3-27b"
TASKS = {
    "bmi": "Body mass index in kg/m² for age 50, 180 cm and 81 kg.",
    "tdee": "Total daily energy expenditure in kcal for an adult age 38, BMR 1697 kcal/day and PAL 1.75.",
    "homa1": "HOMA1 beta cell function in percent for age 50 with fasting insulin 10 µIU/mL and fasting glucose 90 mg/dL.",
    "qtc": "Hodges corrected QT in ms for QT 410 ms and RR 1000 ms.",
    "caffeine-exposure": "Daily caffeine total in mg from three separate intakes of 100, 80 and 40 mg by a 70 kg adult age 39.",
    "caffeine-timing": "Caffeine in mg during the six hours before bedtime at 2026-03-20T23:00:00Z. Doses 90 mg at 09:00 UTC and 65 mg at 17:00 UTC on that day.",
    "lab-conversion": "Convert serum creatinine 1.1 mg/dL to µmol/L.",
    "egfr-u25": "Indexed CKiD U25 creatinine eGFR for a 12-year-old girl with CKD, 150 cm, serum creatinine 0.75 mg/dL.",
    "nutrient-conversion": "Convert vitamin D supplement 800 IU to micrograms.",
    "lipid-panel": "Estimate LDL cholesterol by the Friedewald equation for a fasting panel with total 250, HDL 40, triglycerides 300, all mg/dL.",
    "healthy-eating-index-toddler": "Healthy Eating Index score for a toddler using these food-pattern equivalents.",
    "healthy-eating-index": "Healthy Eating Index score using these food-pattern equivalents.",
    "diet-optimization": "Minimum cost of one day of food subject to these limits.",
    "meal-plan-optimization": "Minimum total cost of this meal plan subject to per-meal constraints.",
    "measurement-trend": "Change in percentage points for comparable hematocrit results 40% on 2025-01-01 and 42% on 2025-02-01.",
    "red-cell-indices": "Mean corpuscular volume in fL given hemoglobin 15 g/dL, hematocrit 45% and RBC 5 trillion per liter.",
}
# Separate transfer set selected before running the final implementation.
TRANSFER = {
    "body-surface-area": "Mosteller body surface area in square meters for 180 cm and 80 kg.",
    "quicki": "Quantitative insulin sensitivity check index for age 50 with fasting insulin 10 µIU/mL and fasting glucose 100 mg/dL.",
    "egfr": "Adult CKD-EPI 2021 indexed eGFR, stable male age 50 with standardized serum creatinine 0.9 mg/dL.",
    "urine-acr": "Spot urine albumin 24 mg/L and urine creatinine 80 mg/dL in the same sample. What is the ratio in mg/g?",
    "apri": "AST to platelet ratio index for age 50 with chronic HCV. AST 40 U/L, upper limit 40 U/L and platelets 200 billion/L.",
    "iron-panel": "Transferrin saturation percent from same-draw iron 80 µg/dL and UIBC 240 µg/dL.",
    "protein-panel": "Serum albumin to globulin ratio for total protein 70 g/L and albumin 42 g/L.",
    "fruit-vegetable-intake": "How many more grams reach the WHO fruit and vegetable minimum for an 8-year-old who ate 290 g today?",
    "mineral-equivalents": "Elemental magnesium in mg from 403.04 mg of magnesium oxide compound.",
    "glucose-management-indicator": "GMI in percent for a 40-year-old with 14 days of CGM data, 90 percent coverage and mean sensor glucose 150 mg/dL.",
    "cooking-yield": "What is the cooking yield factor (fraction) for 500 g raw and 350 g cooked?",
    "ankle-brachial-index": "Ankle brachial index from systolic readings in mmHg: left arm 110, right arm 120, dorsalis pedis 108 and posterior tibial 100.",
}
TASKS.update(TRANSFER)
STRUCTURED = {
    "healthy-eating-index-toddler",
    "healthy-eating-index",
    "diet-optimization",
    "meal-plan-optimization",
}


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def problem(slug):
    inputs, key, expected, _ = CASES[slug]
    if slug == "lab-conversion":
        key, expected = "observation.value", 97.24
    question = TASKS[slug]
    if slug in STRUCTURED:
        question += " " + compact(inputs)
    return question, key, expected


def value_for(result, path):
    for k in path.split("."):
        result = result[k]
    return result


async def catalog(client):
    tools = await client.list_tools()
    wire = [t.model_dump(mode="json", by_alias=True, exclude_none=True) for t in tools]
    definitions = [
        dict(
            type="function",
            function=dict(name=t["name"], description=t["description"], parameters=t["inputSchema"]),
        )
        for t in wire
    ]
    return definitions, len(compact(wire).encode())


def correct(value, expected):
    return type(value) in (float, int) and math.isclose(value, expected, rel_tol=1e-5, abs_tol=1e-8)


async def trial(client, definitions, ask, slug):
    question, key, expected = problem(slug)
    instructions = (
        getattr(client, "instructions", None)
        or getattr(client.initialize_result, "instructions", None)
        or ""
    )
    messages = [
        dict(
            role="system",
            content=instructions
            + " This is a synthetic routing evaluation. Use the available tools to obtain the requested result. Use at most three tool calls. Do not invent extra data. Return only the final numeric answer without units or prose, or null if unavailable.",
        ),
        dict(role="user", content=question),
    ]
    attempts = []
    counts = [0, 0]
    start = perf_counter()
    final = None
    for _ in range(4):
        choice, usage = await ask(messages, definitions if len(attempts) < 3 else [])
        counts[0] += usage["prompt_tokens"]
        counts[1] += usage["completion_tokens"]
        message = choice["message"]
        calls = message.get("tool_calls") or []
        if not calls:
            try:
                final = float(message.get("content") or "")
            except ValueError:
                pass
            if final is not None and not math.isfinite(final):
                final = None
            break
        if len(attempts) + len(calls) > 3:
            break
        messages.append(dict(role="assistant", content=message.get("content"), tool_calls=calls))
        for call in calls:
            name = call["function"]["name"]
            attempt = dict(tool=name, accepted=False, calculator=None, reference_match=False)
            attempts.append(attempt)
            output = {"error": "Invalid tool or arguments"}
            try:
                args = json.loads(call["function"]["arguments"])
                if not isinstance(args, dict) or not any(
                    t["function"]["name"] == name for t in definitions
                ):
                    raise ValueError
                result = await client.call_tool(name, args, raise_on_error=False)
                if result.is_error:
                    output = dict(error=result.content[0].text[:350])
                else:
                    output = result.structured_content
                    method = output.get("calculator") if "result" in output else None
                    attempt.update(accepted=True, calculator=method)
                    if method:
                        source = args.get("inputs", {})
                        if name == "calculate_lipids" and args.get("method") in (
                            "martin_hopkins",
                            "sampson",
                            "non_hdl",
                        ):
                            source = source | {
                                "equation": {
                                    "non_hdl": None,
                                    "martin_hopkins": "martin-hopkins",
                                    "sampson": "sampson",
                                }[args["method"]]
                            }
                        reference = CASES[slug][0]
                        attempt["extra_age"] = (
                            "age_years" in source
                            and "age_years" not in reference
                            and "age_months" not in reference
                        )
                        attempt["matching_inputs"] = method == slug and REGISTRY[
                            slug
                        ].request.model_validate(source) == REGISTRY[slug].request.model_validate(
                            reference
                        )
                    if method == slug:
                        attempt["reference_match"] = correct(value_for(output["result"], key), expected)
            except (TypeError, KeyError, ValueError):
                pass
            messages.append(dict(role="tool", tool_call_id=call["id"], content=compact(output)))
    return dict(
        calls=attempts,
        matching_inputs=any(a.get("matching_inputs") for a in attempts),
        extra_age=any(a.get("extra_age") for a in attempts),
        method_selected=any(a["calculator"] == slug for a in attempts),
        tool_result_correct=any(a["reference_match"] for a in attempts),
        final=final,
        correct=correct(final, expected),
        prompt_tokens=counts[0],
        completion_tokens=counts[1],
        seconds=round(perf_counter() - start, 3),
    )


def summary(log):
    return dict(
        trials=len(log),
        successful_calls=sum(a["accepted"] for case in log for a in case["calls"]),
        attempted_calls=sum(len(case["calls"]) for case in log),
        **{
            k: sum(r[k] for r in log)
            for k in (
                "matching_inputs",
                "extra_age",
                "method_selected",
                "tool_result_correct",
                "correct",
                "prompt_tokens",
                "completion_tokens",
            )
        },
        median_seconds=round(median(r["seconds"] for r in log), 3),
    )


async def run(ask=None):
    rows = {}
    for slug in TASKS:
        _, key, expected = problem(slug)
        assert correct(value_for(calculate(slug, **CASES[slug][0])["result"], key), expected)
    for mode in MODES:
        async with Client(build_mcp(mode)) as client:
            tools, size = await catalog(client)
            row = rows[mode] = dict(
                tools=len(tools), catalog_bytes=size, definition_bytes=len(compact(tools).encode())
            )
            if ask:
                results = {}
                for slug in TASKS:
                    results[slug] = await trial(client, tools, ask, slug)
                    print(mode, slug, results[slug]["correct"], flush=True)
                row.update(
                    metrics=summary(list(results.values())),
                    transfer=summary([results[k] for k in TRANSFER]),
                    cases=results,
                )
    return rows


async def live():
    base = os.environ["BMK_BENCH_URL"].rstrip("/")
    if not base.startswith("https://"):
        raise ValueError("HTTPS required")
    async with httpx.AsyncClient(
        base_url=base + "/",
        headers={"Authorization": "Bearer " + os.environ["BMK_BENCH_KEY"]},
        timeout=120,
    ) as client:
        response = await client.get("model/info")
        response.raise_for_status()
        (route,) = [r for r in response.json()["data"] if r["model_name"] == ROUTE]
        meta = route["model_info"]
        if (
            route["litellm_params"].get("custom_llm_provider") != "hosted_vllm"
            or not meta.get("id")
            or any(meta.get(k) != 0 for k in ("input_cost_per_token", "output_cost_per_token"))
        ):
            raise ValueError("This pilot requires a verified zero-rate local deployment")

        async def ask(messages, tools):
            payload = dict(model=ROUTE, messages=messages, temperature=0, max_tokens=1024)
            if tools:
                payload["tools"] = tools
            r = await client.post("chat/completions", json=payload)
            if r.status_code != 200:
                raise RuntimeError(f"Model unavailable (HTTP {r.status_code})")
            data = r.json()
            if (
                r.headers.get("x-litellm-model-id") != meta["id"]
                or data["model"] != ROUTE
                or float(r.headers.get("x-litellm-response-cost") or 0) != 0
            ):
                raise RuntimeError("Unexpected deployment or cost")
            return data["choices"][0], data["usage"]

        return await run(ask)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-gemma", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    output = asyncio.run(live() if args.live_gemma else run())
    if args.out:
        args.out.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    for mode, values in output.items():
        print(mode, {k: v for k, v in values.items() if k != "cases"})
