"""Reproduce the shared laboratory tables and standalone explorer from recorded answers."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from benchmarks.mcp import scores

from .compare import LABELS, comparisons
from .replay import CASES, check
from .report import audit
from .run import ARMS, MODELS, protocol
from .view import render

ROOT = Path(__file__).resolve().parents[2]
TRIALS = Path(__file__).with_name("trials.jsonl")
DIGEST = "fbddf487820ee409c5c374932931b1ee36c45f7c529d3c2965a4c0cd1ece0aae"


def eligible(completed):
    return completed * 100 > 90 * len(CASES) * len(ARMS)


def cohort(rows):
    counts = Counter(r["model"] for r in rows)
    models = [m for m in MODELS if eligible(counts[m])]
    if not models:
        raise ValueError("No eligible model")
    shared = set.intersection(
        *({r["id"] for r in rows if r["model"] == m and r["arm"] == arm} for m in models for arm in ARMS)
    )
    if not shared:
        raise ValueError("No shared questions")
    return counts, models, shared


FEATURED = {
    "conversion": "Unit conversions",
    "mixed_panel": "Mixed units",
    "multi_step": "Multiple calculations",
    "trend": "Changes over time",
    "nutrient": "Nutrient forms",
}


def featured(rows):
    """Pool only answers to questions completed in all conditions by every eligible model."""
    _, models, shared = cohort(rows)
    table = []
    for group, label in FEATURED.items():
        subset = [r for r in rows if r["model"] in models and r["id"] in shared and r["group"] == group]
        n = len(subset) // len(ARMS)
        table.append(
            dict(
                label=label,
                n=n,
                **{arm: sum(r["correct"] for r in subset if r["arm"] == arm) for arm in ARMS},
            )
        )
    return table


def headline(rows):
    lines = [
        "| Question type | AI alone | With BioMathKit | With skill and verification |",
        "|---|---:|---:|---:|",
    ]
    for row in featured(rows):
        values = [f"{100 * row[a] / row['n']:.1f}%" for a in ARMS]
        lines.append("| " + row["label"] + " | " + " | ".join(values) + " |")
    return "\n".join(lines)


def results(rows):
    counts, models, shared = cohort(rows)
    return [
        dict(
            name=LABELS.get(m, m),
            n=len(shared),
            completed=counts[m],
            **{
                a: sum(
                    r["correct"] for r in rows if r["model"] == m and r["id"] in shared and r["arm"] == a
                )
                for a in ARMS
            },
        )
        for m in models
    ]


def replay():
    check()
    spec = json.dumps(protocol(version="2.5.0"), ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if hashlib.sha256(spec.encode()).hexdigest() != DIGEST:
        raise ValueError("Use the frozen 2.5.0 checkout to replay this benchmark")
    rows = [json.loads(line) for line in TRIALS.read_text().splitlines()]
    audit(rows)
    summary = results(rows)
    if sum(m["completed"] for m in summary) != len(rows):
        raise ValueError("Ineligible records in the publication set")
    return rows, summary


def current():
    """Use one Gemma interface for all headline scores, keeping the archived trials intact."""
    archived, _ = replay()
    shared = cohort(archived)[2]
    gemma = scores.rescore(shared)
    full = [r for r in gemma if r["mode"] in (None, "full")]
    rows = [r for r in archived if r["model"] != scores.MODEL]
    rows.extend(r for r in full if r["id"] in shared)
    if cohort(rows)[2] != shared:
        raise ValueError("Mismatched lab question IDs")
    health = [r for r in full if r["id"].startswith("Q")]
    totals = {a: sum(r["correct"] for r in health if r["arm"] == a) for a in ("direct", "assisted")}
    return rows, results(rows), totals, scores.layout_scores(gemma)


def generate():
    rows, summary, health, layouts = current()
    report = comparisons(rows, matched_only=True)
    unit = featured(rows)[0]
    n = unit["n"]
    gemma = next(m for m in summary if m["name"] == LABELS[scores.MODEL])
    shared = gemma["n"]
    text = f"""# Can an AI report the right laboratory result?

**Unit conversion accuracy rose from {100 * unit["direct"] / n:.1f}% to {100 * unit["verified"] / n:.1f}%.** Each model answered 39 synthetic unit conversions. Across {n} answers per condition, the three models got {unit["direct"]} right alone, {unit["assisted"]} with BioMathKit and {unit["verified"]} with the skill and verification.

[Try the live demo](https://biomathkit.com/demo) to see how a number, a missing inequality or an unreported nutrient can change an answer.

## Accuracy by question type

These percentages pool GPT‑6.2 Sol and Claude Opus 5.5 using BioMathKit 2.5.0 with Gemma 4 using 2.6.1 in full MCP mode. All three faced the same {shared} questions and scoring rules. The interfaces differ, so the results describe each model with its tools.

{headline(rows)}

All three models answered every supported unit conversion correctly with the skill and verification available. Mixed units, changes over time and nutrient forms scored higher with tools alone. Unsupported requests are scored separately from supported conversions.

[All nine categories and sample sizes](#results-by-question-type) · [Inspect individual replies](benchmark-explorer.html) · [Reproduce the scores](https://github.com/tar1na/biomathkit/tree/main/benchmarks/laboratory)

## Which results count?

The shared set contains 198 of the original 200 questions. L011 and L185 lacked a complete set of responses in the original comparison. An unusable final answer counts as a miss. Each deployment completed more than 90% of its scheduled trials.

| Model | Interface | Scheduled trials | Completion |
|---|---|---:|---:|
"""
    for m in summary:
        local = m is gemma
        scheduled = shared * len(ARMS) if local else len(CASES) * len(ARMS)
        interface = "2.6.1 full MCP" if local else "2.5.0 calculator menu"
        text += (
            f"| {m['name']} | {interface} | {scheduled} | {100 * m['completed'] / scheduled:.1f}% |\n"
        )
    text += (
        "\n## Shared questions across every model (198)\n"
        + report.split("## Shared questions across every model (198)\n", 1)[1]
    )
    text += f"""
## Gemma 4 across MCP layouts

The local Gemma 4 26B A4B IT (AWQ) deployment answered **{100 * gemma["direct"] / shared:.1f}%** of the lab questions and **{100 * health["direct"] / 60:.1f}%** of the separate 60 health questions correctly without tools. Full mode presents all 95 calculators by name. It scored highest on the lab questions. Compact mode scored highest on the health questions.

| MCP layout | Health with tools (60) | Lab with tools (198) | Lab with skill and verification (198) | Drafts checked |
|---|---:|---:|---:|---:|
"""
    for m in layouts:
        text += f"| {m['mode'].title()} | {100 * m['health'] / 60:.1f}% | {100 * m['lab'] / shared:.1f}% | {100 * m['verified'] / shared:.1f}% | {m['checked']} |\n"
    text += """
The health study scores a single number. The laboratory study also requires the exact unit spelling and qualifier. For an unsupported conversion the model must return a null number, a null unit and the unsupported qualifier. In full mode with the skill, Gemma passed just 4 of 20 such questions. Eight answers correctly identified an unsupported conversion but retained a unit.

[Choose an MCP layout](mcp.md) · [Inspect the Gemma records](https://github.com/tar1na/biomathkit/blob/main/benchmarks/mcp/gemma-2.6.1.jsonl)

## Same question, nearly a tenfold difference

We asked Gemma 4 to convert a synthetic creatinine result of **1.25 mg/dL** to µmol/L. In trial L007 the model reported **1,104.38 µmol/L** on its own. With BioMathKit it called the lab conversion tool and reported **110.5 µmol/L**.

Check the arithmetic with the [CDC conversion factor](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm). Multiplying 1.25 by 88.4 gives 110.5. [Inspect the replies](benchmark-explorer.html#L007).

## What the verifier can miss

A successful check means the proposed answer agrees with the selected calculation and inputs. It cannot establish that the agent copied the original report correctly. The third condition includes all final answers, even when the model skipped a tool or its draft could not be checked.

## Method and limitations

The GPT‑6.2 Sol deployment used OpenAI, Claude Opus 5.5 used Anthropic and Gemma 4 used a local AWQ deployment. The scorer allows a numeric tolerance of 0.00001 relative or 0.00000001 absolute. One final answer counts per question and condition. The model chose its own inputs and could attempt two calculations. MCP also allowed up to two discovery calls.

Questions reuse templates. The results describe these deployments and cannot establish clinical accuracy or isolate the effect of any single feature. The [health and nutrition benchmark](https://github.com/tar1na/biomathkit/tree/main/benchmarks/calculations) uses a separate question set and scoring rule.

[GPT and Claude trials](https://github.com/tar1na/biomathkit/blob/v2.5.0/benchmarks/laboratory/trials.jsonl) · [Scoring rules](https://github.com/tar1na/biomathkit/blob/main/benchmarks/laboratory/replay.py) · [Independent arithmetic checks](verification.md)
"""
    text += f"\nLaboratory protocol SHA-256 `{DIGEST}`\n\nGemma MCP records SHA-256 `{scores.DIGEST}`\n"
    (ROOT / "docs/benchmark.md").write_text(text, encoding="utf-8")
    (ROOT / "docs/benchmark-explorer.html").write_text(
        render(rows, DIGEST, mcp_digest=scores.DIGEST), encoding="utf-8"
    )


if __name__ == "__main__":
    generate()
