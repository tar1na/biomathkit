"""Audit captured answers and reproduce the tables without model calls."""

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from statistics import quantiles

from evaluate import ARMS, CASES, MODELS, correct, menu, parse, protocol, trial_key, validate

from biomathkit import REGISTRY, calculate

BASE = Path(__file__).parent
NAMES = dict(zip(MODELS, ["GPT-6.2 Sol", "Claude Opus 5.5", "Gemini 4 Argon"], strict=True))
DOMAINS = list(dict.fromkeys(c["domain"] for c in CASES))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(spec, records):
    validate()
    require(spec == json.loads(json.dumps(protocol())), "Protocol or code differs from the frozen run")
    rows = {}
    for r in records:
        key = (r["model"], r["arm"], r["id"])
        require(key not in rows, f"Duplicate {key}")
        rows[key] = r
    expected = {(m, a, c["id"]) for m in MODELS for a in ARMS for c in CASES}
    require(rows.keys() == expected, "Incomplete or unexpected trial set")
    for m in MODELS:
        for c in CASES:
            for a in ARMS:
                r = rows[m, a, c["id"]]
                require(
                    r["status"] in {"answered", "invalid_answer", "invalid_tool_sequence", "length"},
                    "Unknown outcome",
                )
                require(
                    1 <= len(r["served"]) <= 3 and all(v == m for v in r["served"]),
                    "Model identity mismatch",
                )
                if r["status"] == "answered":
                    require(parse(r["extract"])[0] == r["answer"], "Mismatch in saved answer")
                else:
                    require(r["answer"] is None and r["extract"] is None, "Invalid error row")
                require(a == "assisted" or not r["tools"], "Direct answer used tools")
                for event in r["tools"]:
                    if not event["ok"]:
                        continue
                    method = event["method"]
                    require(
                        method
                        in menu(c["domain"])["function"]["parameters"]["properties"]["calculator"][
                            "enum"
                        ],
                        "Out of domain tool",
                    )
                    payload = json.dumps(event["inputs"], sort_keys=True).encode()
                    require(
                        hashlib.sha256(payload).hexdigest() == event["inputs_sha256"], "Mismatched call"
                    )
                    calculate(method, **event["inputs"])
    return rows


def verified_output(c, events):
    successful = [v for v in events if v["ok"]]
    require(len(successful) <= 1, "Multiple successful tool calls")
    if not successful or successful[0]["method"] != c["calculator"]:
        return None
    event = successful[0]
    value = calculate(event["method"], **event["inputs"])["result"]
    for field in c["field"].split("."):
        value = value[field]
    return correct(c, value)


def hit(c, r, precision=2):
    return int(r["status"] == "answered" and correct(c, r["answer"], precision))


def pct(x, n):
    return f"{x}/{n} ({100 * x / n:.1f}%)"


def interval(changes):
    # Reuse the same resampled question indices in each arm. Keep ten per domain.
    rng = random.Random(65279)
    strata = [[v for c, v in zip(CASES, changes, strict=True) if c["domain"] == d] for d in DOMAINS]
    values = [
        sum(sum(rng.choices(group, k=len(group))) for group in strata) * 100 / len(CASES)
        for _ in range(10000)
    ]
    cut = quantiles(values, n=40, method="inclusive")
    return f"{cut[0]:+.1f} to {cut[-1]:+.1f}"


def build(rows):
    totals = []
    details = []
    lines = [
        "# Calculation benchmark results",
        "",
        "The [study design and limitations](README.md) explain the two conditions, answer key and accuracy threshold. Each model answered the same 60 questions twice in separate conversations. The headline scores measure the final answer. The change is in percentage points (pp).",
        "",
        "| Router model | Direct | With BioMathKit | Change (pp) | Wrong → right | Right → wrong | 95% resampling range (pp) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in MODELS:
        pairs = [tuple(hit(c, rows[m, a, c["id"]]) for a in ARMS) for c in CASES]
        n = len(pairs)
        left = sum(direct for direct, _ in pairs)
        right = sum(r for _, r in pairs)
        gains = pairs.count((0, 1))
        losses = pairs.count((1, 0))
        change = 100 * (right - left) / n
        ci = interval([after - before for before, after in pairs])
        lines.append(
            f"| {NAMES[m]} | {pct(left, n)} | {pct(right, n)} | {change:+.1f} | {gains} | {losses} | {ci} |"
        )
        totals.append((NAMES[m], pct(left, n), pct(right, n), f"{change:+.1f} pp"))
    lines += [
        "",
        "## By domain",
        "",
        "Each cell gives the number correct out of 10, direct → assisted.",
        "",
        "| Domain | " + " | ".join(NAMES.values()) + " |",
        "|---|---:|---:|---:|",
    ]
    for d in DOMAINS:
        sub = [c for c in CASES if c["domain"] == d]
        values = [
            " → ".join(str(sum(hit(c, rows[m, a, c["id"]]) for c in sub)) for a in ARMS) for m in MODELS
        ]
        lines.append(f"| {d} | " + " | ".join(values) + " |")
    lines += [
        "",
        "## Tool use and answer format",
        "",
        "The denominator includes all 60 questions, including missing or invalid final answers. A valid call means that BioMathKit ran. The model may still have chosen the wrong method or inputs, or copied the wrong output.",
        "",
        "| Model | Requested a tool | Valid call | Intended method ran | Replayed output passed | No usable final answer, direct / assisted |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for m in MODELS:
        calls = [rows[m, "assisted", c["id"]]["tools"] for c in CASES]
        counts = [
            sum(bool(t) for t in calls),
            sum(any(v["ok"] for v in t) for t in calls),
            sum(
                any(v["ok"] and v["method"] == c["calculator"] for v in t)
                for c, t in zip(CASES, calls, strict=True)
            ),
        ]
        counts.append(sum(verified_output(c, t) is True for c, t in zip(CASES, calls, strict=True)))
        bad = " / ".join(
            str(sum(rows[m, a, c["id"]]["status"] != "answered" for c in CASES)) for a in ARMS
        )
        lines.append(f"| {NAMES[m]} | " + " | ".join(map(str, counts)) + f" | {bad} |")
    lines += [
        "",
        "## Sensitivity to numerical tolerance",
        "",
        "Counts out of 60. The 1% setting is the primary result. The other thresholds are sensitivity checks. The three exact-match items stay fixed.",
        "",
        "| Model | 0.1% direct → assisted | 1% direct → assisted | 10% direct → assisted |",
        "|---|---:|---:|---:|",
    ]
    for m in MODELS:
        cells = [
            " → ".join(str(sum(hit(c, rows[m, a, c["id"]], p) for c in CASES)) for a in ARMS)
            for p in (3, 2, 1)
        ]
        lines.append(f"| {NAMES[m]} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Per-question audit",
        "",
        "Each pair shows the direct result first. A check mark is a pass and a cross is a miss. Scoring uses full precision. See [the recorded answers](trials.jsonl) for exact values, tool selections and successful inputs.",
        "",
    ]
    for c in CASES:
        details.append("")
        details.append(f"### {c['id']} · {c['domain']}")
        details.extend(
            [
                "",
                c["question"],
                "",
                f"Reference `{json.dumps(c['expected'])}` · [`{c['calculator']}`](../../docs/api/{REGISTRY[c['calculator']].category}.md#{c['calculator']}) · field `{c['field']}`",
                "",
            ]
        )
        for m in MODELS:
            pair = []
            for a in ARMS:
                r = rows[m, a, c["id"]]
                value = json.dumps(r["answer"]) if r["status"] == "answered" else r["status"]
                pair.append(("✓" if hit(c, r) else "✗") + f" `{value}`")
            details.append(f"- {NAMES[m]} " + " → ".join(pair))
    return "\n".join(lines + details) + "\n", totals


def readme_table(totals):
    return "\n".join(
        [
            "| Model | Without tools | With BioMathKit | Change |",
            "|---|---:|---:|---:|",
            *["| " + " | ".join(row) + " |" for row in totals],
        ]
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", type=Path, help="Directory of completed evaluations to summarize")
    parser.add_argument("--out", type=Path, default=BASE)
    args = parser.parse_args()
    if args.collect:
        spec = json.loads((args.collect / "protocol.json").read_text())
        records = [
            json.loads((args.collect / (trial_key(m, a, c) + ".json")).read_text())
            for c in CASES
            for m in MODELS
            for a in ARMS
        ]
    else:
        spec = json.loads((args.out / "protocol.json").read_text())
        records = [json.loads(s) for s in (args.out / "trials.jsonl").read_text().splitlines()]
    rows = audit(spec, records)
    report, totals = build(rows)
    for result in totals:
        print(*result)
    print(Counter(r["status"] for r in records))
    if args.collect:
        args.out.mkdir(exist_ok=True, parents=True)
        (args.out / "protocol.json").write_bytes((args.collect / "protocol.json").read_bytes())
        (args.out / "trials.jsonl").write_text(
            "".join(json.dumps(r, sort_keys=True, allow_nan=False) + "\n" for r in records)
        )
        (args.out / "results.md").write_text(report)
    else:
        require(report == (args.out / "results.md").read_text(), "Published report differs from replay")


if __name__ == "__main__":
    main()
