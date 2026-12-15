"""Audit saved numeric claims and build a paired Markdown report without model calls."""

import argparse
import hashlib
import json
from pathlib import Path

from biomathkit import REGISTRY

from .replay import CASES, check, score
from .run import ARMS, MODELS, protocol, report, trial

QUESTIONS = {c["id"]: c for c in CASES}
GROUPS = {
    "conversion": "Unit conversions",
    "mixed_panel": "Mixed units",
    "incompatible": "Unsupported requests",
    "missing": "Bounds, missing and zero",
    "clinical": "Kidney, liver and iron",
    "trend": "Change over time",
    "nutrient": "Nutrient forms",
    "consistency": "Panel conflicts",
    "multi_step": "Multiple calculations",
}


def audit(rows, *, legacy_envelope=False):
    seen = set()
    for row in rows:
        key = row["model"], row["arm"], row["id"]
        model, arm, ident = key
        if key in seen or model not in MODELS or arm not in ARMS or ident not in QUESTIONS:
            raise ValueError(f"Unknown or duplicate trial {key}")
        seen.add(key)
        responses = list(row["calls"])
        if row["draft"] is not None:
            responses.append(row["draft"])
        # Invalid responses retain the error classification only. Recompute the
        # result of each parsed tool request and check every stored score.
        responses.append(row["answer"])

        def playback(*_, replies=responses):
            return json.dumps(replies.pop(0), allow_nan=False)

        replayed = trial(playback, model, arm, QUESTIONS[ident])
        if legacy_envelope and "original_notes" in (verification := replayed["verification"] or {}):
            # The frozen 2.5.0 experiment sent the static method limitation as
            # original_warnings. Recreate that field before comparing every key.
            spec = REGISTRY[replayed["calls"][-1]["calculator"]]
            verification.pop("original_notes")
            verification["original_warnings"] = [spec.limitation] if spec.limitation else []
        if responses or replayed != row:
            raise ValueError(f"Saved evidence disagrees with local replay {key}")


def percent(num, n):
    return f"{100 * num / n:.1f}%" if n else "—"


def summarize(rows):
    audit(rows)
    totals = report(rows)
    lines = [
        "# Laboratory benchmark results",
        "",
        "Each question has a direct answer, an answer with access to calculations and a third answer with the skill and draft verification available. Only matched questions enter a model’s percentages. A pass requires the number, unit and qualifier together. Invalid output counts as a miss.",
        "",
        "These synthetic problems reuse templates. The results describe specific runs and do not establish clinical accuracy or isolate the effect of the skill from verification.",
        "",
        "| Model | Paired questions | Direct | Tools | Skill and verification |",
        "|---|---:|---:|---:|---:|",
    ]
    details = []
    for model in sorted({r["model"] for r in rows}):
        eligible = set.intersection(
            *({r["id"] for r in rows if r["model"] == model and r["arm"] == arm} for arm in ARMS)
        )
        by_arm = {
            arm: [r for r in rows if r["id"] in eligible and r["arm"] == arm and r["model"] == model]
            for arm in ARMS
        }
        label = "Gemma 4 26B A4B IT (AWQ)" if model == "gemma27-3-27b" else model

        def rates(group=None, arms=by_arm):
            return " | ".join(
                percent(sum(r["correct"] for r in subset), len(subset))
                for arm in ARMS
                for subset in [[r for r in arms[arm] if group is None or r["group"] == group]]
            )

        lines.append(f"| {label} | {len(eligible)} | {rates()} |")
        details.extend(
            [
                "",
                f"## {label}",
                "",
                f"Route `{model}`",
                "",
                "| Question type | Paired | Direct | Tools | Skill and verification |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for group, name in GROUPS.items():
            n = sum(QUESTIONS[k]["group"] == group for k in eligible)
            if n:
                details.append(f"| {name} | {n} | {rates(group)} |")
        details.extend(
            [
                "",
                "| Condition | Numeric | Unit | Correct refusal | Missing or bound handling | Invalid output | Faithful reporting | Comparable replies |",
                "|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for arm, label_arm in zip(ARMS, ("Direct", "Tools", "Skill and verification"), strict=True):
            metrics = totals[model + "/" + arm]
            invalid = percent(sum(r["error"] is not None for r in by_arm[arm]), len(eligible))

            def metric(k, values=metrics):
                return "—" if values[k] is None else f"{values[k]:.1f}%"

            details.append(
                f"| {label_arm} | {metric('numeric')} | {metric('units')} | {metric('refusal')} | {metric('missing')} | {invalid} | {metric('faithful')} | {metrics['comparable_replies']} |"
            )
        checked = [r for r in by_arm["verified"] if "matches" in (r["verification"] or {})]
        changed = [
            (score(QUESTIONS[r["id"]]["expected"], r["draft"])["correct"], r["correct"]) for r in checked
        ]
        improved = sum(not prev and final for prev, final in changed)
        worse = sum(prev and not final for prev, final in changed)
        details.extend(
            [
                "",
                f"In the third condition the host verified {len(checked)} drafts. Among these, {improved} changed from incorrect to correct and {worse} from correct to incorrect. Other trials may have omitted a call or supplied a claim the host could not check.",
            ]
        )
    return "\n".join(
        lines
        + details
        + [
            "",
            "Numeric accuracy excludes missing and incompatible questions. Unit accuracy excludes incompatible questions. Faithful reporting uses only comparable final replies and the model’s own selected tool inputs. A model can repeat an accurate calculation made with the wrong inputs. The audit replays saved structured requests. It cannot recover invalid response text.",
            "",
        ]
    )


def build(root):
    check()
    spec = (root / "protocol.json").read_bytes()
    if json.loads(spec) != json.loads(json.dumps(protocol())):
        raise ValueError("Protocol differs from this checkout")
    rows = [json.loads(path.read_text()) for path in sorted(root.glob("trial-*.json"))]
    if not rows:
        raise ValueError("No trials to audit")
    text = summarize(rows)
    digest = hashlib.sha256(spec).hexdigest()
    (root / "results.md").write_text(text + f"\nProtocol SHA-256 `{digest}`\n")
    print(f"Audited {len(rows)} trials")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    build(parser.parse_args().directory)
