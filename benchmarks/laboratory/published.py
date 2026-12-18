"""Reproduce the shared laboratory tables and standalone explorer from recorded answers."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from benchmarks.mcp import scores
from benchmarks.wellness.replay import read as wellness_read
from benchmarks.wellness.replay import summarize as wellness_summary
from benchmarks.wellness.replay import table as wellness_table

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
    audit(rows, legacy_envelope=True)
    summary = results(rows)
    if sum(m["completed"] for m in summary) != len(rows):
        raise ValueError("Ineligible records in the publication set")
    return rows, summary


def current():
    """Use full MCP for every laboratory model and keep the original shared IDs."""
    archived, _ = replay()
    shared = cohort(archived)[2]
    gemma = scores.rescore(shared)
    full = [r for r in gemma if r["mode"] in (None, "full")]
    rows = scores.cloud_results(shared)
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

GPT‑6.2 Sol, Claude Opus 5.5 and Gemma 4 answered the same {shared} questions. Both tool conditions used BioMathKit 2.6.1 in full MCP mode with all 95 calculators. These percentages pool the three models’ final answers.

{headline(rows)}

The conversion category covers requests with a supported conversion. We scored incompatible requests separately. The last column includes every final reply, including cases with no completed draft check.

[All nine categories and sample sizes](#results-by-question-type) · [Inspect individual replies](benchmark-explorer.html) · [Reproduce the scores](https://github.com/tar1na/biomathkit/tree/main/benchmarks/laboratory)

## Which results count?

Each model had 594 scheduled trials across three conditions. We kept the original 198 shared question IDs, excluding L011 and L185. Unusable replies count as misses. The host can check a draft only when it has a valid calculation and a usable result field.

| Model | Provider | Completion | Draft checks completed |
|---|---|---:|---:|
"""
    providers = {"gpt-6.2-sol": "OpenAI", "claude-opus-5-5": "Anthropic", scores.MODEL: "Local AWQ"}
    for m in summary:
        model = next(key for key in providers if LABELS[key] == m["name"])
        checked = sum(r["checked"] for r in rows if r["model"] == model)
        scheduled = shared * len(ARMS)
        text += f"| {m['name']} | {providers[model]} | {100 * m['completed'] / scheduled:.1f}% | {checked} |\n"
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

We pinned GPT‑6.2 Sol to `openai/gpt-6.2-sol` and Claude Opus 5.5 to `claude-opus-5-5` on Anthropic. We checked the deployment ID and returned model for each response. Gemma 4 ran locally with AWQ quantization. The scorer allows a numeric tolerance of 0.00001 relative or 0.00000001 absolute. One final answer counts per question and condition. Each model chose its own inputs and could attempt two calculations. A model could also answer without a tool call.

Questions reuse templates. The results describe these deployments and cannot establish clinical accuracy or isolate the effect of any single feature. The [health and nutrition benchmark](https://github.com/tar1na/biomathkit/tree/main/benchmarks/calculations) uses a separate question set and scoring rule.

[GPT and Claude MCP records](https://github.com/tar1na/biomathkit/blob/main/benchmarks/mcp/cloud-2.6.1.jsonl) · [Scoring rules](https://github.com/tar1na/biomathkit/blob/main/benchmarks/laboratory/replay.py) · [Independent arithmetic checks](verification.md)
"""
    text += f"\nGPT and Claude MCP records SHA-256 `{scores.CLOUD_DIGEST}`\n\nGemma MCP records SHA-256 `{scores.DIGEST}`\n"
    results = wellness_summary(*wellness_read())
    text += f"""
## Preventive health benchmark

A separate test used 500 questions based on published data, including meals, sleep, activity and lab values. We tested the five-tool compact MCP layout in the BioMathKit 3.0.0rc1 preview.

{wellness_table(results)}

Changes are in percentage points. The models had to return a correctly formatted JSON answer. Of Claude’s 36 unaided misses, 25 failed that format check. GPT missed two percentage changes. Discovery stops and invalid replies counted as misses. We refined the adapter using Gemma on this question set before testing Claude and GPT. The Gemma repeat scored {results["All"][3]["direct"] / 5:.1f}% alone and {results["All"][3]["assisted"] / 5:.1f}% with tools. These are development results. They cannot establish clinical validity.

[Review the 500 questions, recorded results and source data](https://github.com/tar1na/biomathkit/tree/main/benchmarks/wellness)

## What’s the cheapest lunch?

[Download menu A](https://biomathkit.com/downloads/nutrition/Lunch-menu-A.pdf) and ask your AI assistant the two questions below. The prices and nutrition targets are fictional.

> I’m picking up lunch at this bowl bar.
>
> 1. What’s the cheapest bowl I can order that meets all the targets on my sheet?
> 2. If they’re out of chicken, what’s the cheapest bowl that still works, and how much more would I pay?
>
> Please put the two orders side by side in one table. Show the grams of each ingredient, the total price, calories, protein, fiber and sodium.

We tried five menus, each with 220,500 possible orders. We checked every combination independently. Each model had five fresh chats per menu in each condition. A pass required both cheapest orders, their prices, the extra cost and the nutrition totals.

| Model | AI alone | With BioMathKit |
|---|---:|---:|
| Claude Opus 5.5 | 20% | 100% |
| GPT-6.2 Sol | 84% | 100% |
| Gemma 4 26B A4B IT (AWQ) | 0% | 100% |

- **Claude** hit the 12,288-token response limit in 20 of 25 unaided chats. All five that finished passed. Unfinished answers count as misses.
- **GPT** found both cheapest orders every time. In four unaided chats on menu A, it reported 560.75 kcal for a bowl that adds up to 568.25 kcal.
- **Gemma** originally scored 0% with tools. We used those failures to improve [MCP discovery](https://github.com/tar1na/biomathkit/commit/9766cc9a1444775f93552121c47b0f776924ea33), then repeated both Gemma conditions on the same menus. Gemma selected the optimizer in all 25 assisted chats. Claude and GPT results use the earlier build.

This test used compact MCP with the optional optimizer. The [Claude Desktop extension](mcp.md#claude-desktop) includes the optimizer. For a CLI installation, [add the optimization extra](mcp.md#troubleshooting) and start `biomathkit mcp --mode compact`.

[Explore the nutrition benchmark](https://biomathkit.com/#nutrition-benchmark) · [Read the report](https://biomathkit.com/downloads/nutrition/Nutrition-benchmark.pdf) · [Download all runs and scoring code](https://biomathkit.com/downloads/nutrition/Nutrition-evidence.zip)

## Health and nutrition benchmark

In the separate 60-question comparison, 11 of 12 models improved. It used different software versions and scoring rules. [See all 12 models](https://biomathkit.com/#health-benchmark).
"""
    (ROOT / "docs/benchmark.md").write_text(text, encoding="utf-8")
    (ROOT / "docs/benchmark-explorer.html").write_text(
        render(rows, scores.CLOUD_DIGEST, mcp_digest=scores.DIGEST), encoding="utf-8"
    )


if __name__ == "__main__":
    generate()
