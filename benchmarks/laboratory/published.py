"""Reproduce the v2.5 release table and standalone explorer from eligible records."""

import hashlib
import json
from collections import Counter
from pathlib import Path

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


def results(rows):
    counts = Counter(r["model"] for r in rows)
    models = [m for m in MODELS if eligible(counts[m])]
    if not models:
        raise ValueError("No eligible model")
    shared = set.intersection(
        *({r["id"] for r in rows if r["model"] == m and r["arm"] == arm} for m in models for arm in ARMS)
    )
    if not shared:
        raise ValueError("No shared questions")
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
    spec = json.dumps(protocol(), ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if hashlib.sha256(spec.encode()).hexdigest() != DIGEST:
        raise ValueError("Use the frozen 2.5.0 checkout to replay this benchmark")
    rows = [json.loads(line) for line in TRIALS.read_text().splitlines()]
    audit(rows)
    summary = results(rows)
    if sum(m["completed"] for m in summary) != len(rows):
        raise ValueError("Ineligible records in the publication set")
    return rows, summary


def generate():
    rows, summary = replay()
    report = comparisons(rows)
    intro = """# Can an AI report the right laboratory result?

**All three qualifying models answered more questions correctly with BioMathKit.** The biggest improvement was on unit conversions. Across those questions, accuracy went from 30.8% without tools to 76.1% with tools and 81.2% with the skill and verification.

[Inspect the questions and model replies](benchmark-explorer.html) · [Laboratory guide](laboratory.md) · [Reproduce the comparison](https://github.com/tar1na/biomathkit/tree/v2.5.0/benchmarks/laboratory)

## Why six decimal places?

We asked GPT‑6.2 Sol to convert a synthetic 25-hydroxyvitamin D result of **80 nmol/L** to ng/mL. It answered **32.051282 ng/mL** on its own and **32 ng/mL** after calling BioMathKit. Under the [NIH convention](https://ods.od.nih.gov/factsheets/VitaminD-HealthProfessional/), divide by 2.5. The difference is small, but the extra digits suggest a precision absent from the source measurement. [Inspect trial L010](benchmark-explorer.html#L010).

## Same question, nearly a tenfold difference

We asked Gemma 4 to convert a synthetic creatinine result of **1.25 mg/dL** to µmol/L. In trial L007 the model reported **1,104.38 µmol/L** on its own. In a separate conversation it called `lab-conversion` with the correct analyte and units, then reported **110.5 µmol/L**.

Check the arithmetic with the [CDC conversion factor](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm). Multiplying 1.25 by 88.4 gives 110.5. [Inspect both replies and the tool arguments](benchmark-explorer.html#L007).

The scoring rule is strict. Some other answers missed by a small amount because they used different rounding or conversion factors. A benchmark miss alone says nothing about the clinical importance of a difference.

## Which results count?

On 14 December 2026 we tested BioMathKit 2.5.0 on 200 synthetic questions in three conditions. After the runs, we set the publication threshold at **more than 90% completion**. A model needed at least 541 of 600 scheduled trials recorded. We excluded four runs that stopped when provider quotas ran out. This selection can affect how well the results generalize.

Invalid model answers count as completed attempts and score as misses. Infrastructure failures are unavailable. We kept 1,798 records. Claude was missing a tool-assisted reply for L185 and Gemma a direct reply for L011 after retries. This leaves 198 questions with all three conditions recorded for all three models. A pass requires the right number, unit and qualifier together.

| Model | Completed trials |
|---|---:|
"""
    intro += "".join(
        f"| {m['name']} | {100 * m['completed'] / (len(CASES) * len(ARMS)):.1f}% |\n" for m in summary
    )
    details = """
## What the verifier can miss

A successful replay means the proposed number agrees with the selected calculation and inputs. It cannot establish that the agent copied the original report correctly. In question L178, Gemma omitted the shared sample ID. The panel checker flagged uncertainty about whether the values came from one draw. Gemma treated the issue as an arithmetic contradiction and changed a correct answer to an incorrect one.

Among 478 checkable drafts on the shared questions, one changed from wrong to right and one from right to wrong. Differences between the second and third conditions include the effect of the skill, the model's choice of inputs and run-to-run variation. This single run cannot tell us how much any one component helped.

## Method and limitations

The GPT‑6.2 Sol deployment used OpenAI, Claude Opus 5.5 used Anthropic and Gemma 4 26B A4B IT used a local AWQ deployment. We used one final answer per question and condition. The scorer allows a numeric tolerance of 0.00001 relative or 0.00000001 absolute and requires the specified unit spelling and qualifier. For an impossible conversion the correct response requires a null number and unit plus the unsupported qualifier. That strict reporting rule explains why even a verbal refusal may fail.

Questions reuse templates. An exploratory Gemma pilot informed the response format and result-path handling. We excluded pilot replies and restarted the comparison with a frozen protocol. This development set cannot establish clinical accuracy, safety or performance on another deployment. Earlier articles about Claude reporting 6.9 describe a separate 60-question study with different scoring.

[Saved trials](https://github.com/tar1na/biomathkit/blob/v2.5.0/benchmarks/laboratory/trials.jsonl) · [Scoring rules](https://github.com/tar1na/biomathkit/blob/v2.5.0/benchmarks/laboratory/replay.py) · [Independent arithmetic checks](verification.md)
"""
    text = (
        intro
        + "\n## Shared questions across every model (198)\n"
        + report.split("## Shared questions across every model (198)\n", 1)[1]
        + details
    )
    (ROOT / "docs/benchmark.md").write_text(text + f"\nProtocol SHA-256 `{DIGEST}`\n", encoding="utf-8")
    (ROOT / "docs/benchmark-explorer.html").write_text(render(rows, DIGEST), encoding="utf-8")


if __name__ == "__main__":
    generate()
