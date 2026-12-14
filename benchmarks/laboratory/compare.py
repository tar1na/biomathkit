"""Combine independently executed model cohorts with identical frozen protocols."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from .replay import check, score
from .report import GROUPS, QUESTIONS, audit, percent
from .run import ARMS, MODELS, protocol

LABELS = {
    "gemma27-3-27b": "Gemma 4 26B A4B IT (AWQ)",
    "claude-opus-5-5": "Claude Opus 5.5",
    "gpt-6.2-sol": "GPT-6.2 Sol",
    "qwen4-max": "Qwen4 Max",
    "qwen4-35b-a3b": "Qwen4 35B A3B",
    "glm-5.4": "GLM-5.4",
    "kimi-k3.1-pro": "Kimi K3.1 Pro",
}


def read_cohorts(paths):
    check()
    frozen = json.dumps(protocol(), ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    rows = []
    for root in paths:
        if (root / "protocol.json").read_text() != frozen:
            raise ValueError(f"Protocol mismatch in {root}")
        entries = [json.loads(path.read_text()) for path in sorted(root.glob("trial-*.json"))]
        if not entries:
            raise ValueError(f"No recorded trials in {root}")
        rows.extend(entries)
    audit(rows)
    return rows, hashlib.sha256(frozen.encode()).hexdigest()


def comparisons(rows, *, matched_only=False):
    indexed = {(r["model"], r["arm"], r["id"]): r for r in rows}
    if len(indexed) != len(rows):
        raise ValueError("Duplicate trial")
    models = [m for m in MODELS if any(r["model"] == m for r in rows)]
    paired = {m: {k for k in QUESTIONS if all((m, a, k) in indexed for a in ARMS)} for m in models}
    common = set(QUESTIONS).intersection(*paired.values())
    if not common or not models:
        raise ValueError("No complete shared questions")

    def accuracy(model, keys):
        return [sum(indexed.get((model, a, k), {}).get("correct", False) for k in keys) for a in ARMS]

    lines = [
        "# How accurately did the models report laboratory results?",
        "",
        f"The suite contains {len(QUESTIONS)} synthetic questions in three conditions. Model coverage varies. A pass requires the correct number, unit and qualifier together. A missing measurement, a measured zero and a detection limit have different answers.",
        "",
        f"## Shared questions across every model ({len(common)})",
        "",
        "Direct answers used no tools. The second condition allowed up to two BioMathKit calls. The third added the skill and host verification of a draft when the model used a tool and supplied a checkable claim. A model could ignore the tools. The third condition tests these features together.",
        "",
        "| Model | Direct | Tools | Skill and verification | Tools vs direct | Skill and verification vs direct |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for m in models:
        values = accuracy(m, common)
        percentages = " | ".join(percent(v, len(common)) for v in values)
        deltas = " | ".join(f"{100 * (v - values[0]) / len(common):+.1f} pp" for v in values[1:])
        lines.append(f"| {LABELS.get(m, m)} | {percentages} | {deltas} |")
    lines += [
        "",
        "Differences are percentage points computed before rounding. Invalid model output counts as incorrect. The shared comparison omits any question missing a completed condition for any model.",
        "",
    ]
    if not matched_only:
        lines += [
            "## What changed after a draft check?",
            "",
            "The counts below refer only to drafts the verifier could recompute on the shared questions. They compare each draft with its own final answer, using the independent answer key for both. The verifier only sees model-selected inputs. A wrong input can produce a numerically consistent but incorrect answer.",
            "",
            "| Model | Drafts checked | Wrong to correct | Correct to wrong | Net change |",
            "|---|---:|---:|---:|---:|",
        ]
        for m in models:
            transitions = Counter()
            for k in common:
                r = indexed[m, "verified", k]
                if "matches" in (r["verification"] or {}):
                    before = score(QUESTIONS[k]["expected"], r["draft"])["correct"]
                    transitions[before, r["correct"]] += 1
            up, down = transitions[False, True], transitions[True, False]
            lines.append(
                f"| {LABELS.get(m, m)} | {sum(transitions.values())} | {up} | {down} | {up - down:+d} |"
            )
        lines.append("")
    lines += [
        "## Results by question type",
        "",
        "These percentages pool model answers on the shared questions. Several items are variations of the same problem. This is a development benchmark and cannot establish clinical performance.",
        "",
        "| Question type | Questions per model | Direct | Tools | Skill and verification |",
        "|---|---:|---:|---:|---:|",
    ]
    for group, label in GROUPS.items():
        keys = {k for k in common if QUESTIONS[k]["group"] == group}
        if keys:
            pooled = [accuracy(m, keys) for m in models]
            cells = " | ".join(
                percent(sum(values), len(keys) * len(models)) for values in zip(*pooled, strict=True)
            )
            lines.append(f"| {label} | {len(keys)} | {cells} |")
    if matched_only:
        return "\n".join(lines) + "\n"
    lines += [
        "",
        "## Coverage and sensitivity",
        "",
        "The first three percentages below use every complete question for that model. The last three include all scheduled questions and count unavailable answers as misses. These are pessimistic lower bounds, particularly where a quota prevented requests from being sent. They do not measure performance on the unattempted questions.",
        "",
        "| Model | Complete questions | Direct | Tools | Skill and verification | All direct | All tools | All skill and verification |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in models:
        cells = " | ".join(
            percent(v, len(keys)) for keys in (paired[m], QUESTIONS) for v in accuracy(m, keys)
        )
        lines.append(f"| {LABELS.get(m, m)} | {len(paired[m])} | {cells} |")
    excluded = sorted(set(QUESTIONS) - common)
    if excluded:
        lines.extend(["", "Shared comparison exclusions include " + ", ".join(excluded) + "."])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows, digest = read_cohorts(args.directories)
    args.out.write_text(comparisons(rows) + f"\nProtocol SHA-256 `{digest}`\n", encoding="utf-8")
    print(f"Audited {len(rows)} trials across {len({r['model'] for r in rows})} models")


if __name__ == "__main__":
    main()
