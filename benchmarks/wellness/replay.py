"""Rescore retained preventive-health answers with Python's standard library."""

import hashlib
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
QUESTIONS = "9a9a936db4e51182746faac253b519fd0bca1284a63148ad866f7274df3722c5"
MODELS = ("Claude Opus 5.5", "GPT-6.2 Sol", "Gemma 4 26B A4B IT (AWQ)")
REPEAT = "Gemma 4 repeat"


def correct(question, answer):
    key = question["expected"]
    if isinstance(key, str):
        return answer == key
    if type(answer) not in (int, float) or not math.isfinite(answer):
        return False
    if question["decimals"] is not None:
        return answer == key
    return math.isclose(answer, key, rel_tol=1e-5, abs_tol=1e-8)


def read():
    raw = (HERE / "wellness-v3.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != QUESTIONS:
        raise ValueError("Unexpected question bytes")
    questions = {q["row"]: q for q in json.loads(raw)}
    if set(questions) != set(range(1, 501)):
        raise ValueError("Incomplete question set")
    trials = {}
    for line in (HERE / "paired.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        key = (r["model"], r["row"])
        if key in trials:
            raise ValueError(f"Duplicate {key}")
        for arm in ("alone", "compact"):
            side = r[arm]
            if bool(side["error"]) + bool(side["stop"]) + int(side["answer"] is not None) != 1:
                raise ValueError(f"Invalid terminal state {key}")
            if side["correct"] != correct(questions[r["row"]], side["answer"]):
                raise ValueError(f"Incorrect grade {key}")
        trials[key] = r
    if set(trials) != {(m, i) for m in (*MODELS, REPEAT) for i in questions}:
        raise ValueError("Incomplete pairs")
    return questions, trials


def summarize(questions, trials):
    groups = {"All": list(questions)}
    for field in ("group", "evidence"):
        for label in sorted({q[field] for q in questions.values()}):
            groups[label] = [i for i, q in questions.items() if q[field] == label]
    out = {}
    for group, ids in groups.items():
        scores = []
        for model in (*MODELS, REPEAT):
            rows = [trials[model, i] for i in ids]
            direct, assisted = [sum(r[k]["correct"] for r in rows) for k in ("alone", "compact")]
            changes = Counter(int(r["compact"]["correct"]) - int(r["alone"]["correct"]) for r in rows)
            scores.append(
                dict(
                    name=model,
                    n=len(ids),
                    direct=direct,
                    assisted=assisted,
                    gains=changes[1],
                    losses=changes[-1],
                    invalid_alone=sum(bool(r["alone"]["error"]) for r in rows),
                    invalid_compact=sum(bool(r["compact"]["error"]) for r in rows),
                    stops=sum(bool(r["compact"]["stop"]) for r in rows),
                    used=sum(bool(r["methods"]) for r in rows),
                )
            )
        out[group] = scores
    return out


def table(scores):
    return "\n".join(
        [
            "| Model | AI alone | With BioMathKit | Change |",
            "|---|---:|---:|---:|",
            *[
                f"| {r['name']} | {100 * r['direct'] / r['n']:.1f}% | {100 * r['assisted'] / r['n']:.1f}% | {100 * (r['assisted'] - r['direct']) / r['n']:+.1f} pp |"
                for r in scores["All"][:3]
            ],
        ]
    )


def span(rows, arm):
    """Lowest and highest model score, as the root README reports them."""
    low, high = (f"{pick(100 * r[arm] / r['n'] for r in rows):.1f}%" for pick in (min, max))
    return low if low == high else f"{low} to {high}"


if __name__ == "__main__":
    scores = summarize(*read())
    if scores != json.loads((HERE / "scores.json").read_bytes()):
        raise ValueError("Published summary mismatch")
    print(table(scores))
