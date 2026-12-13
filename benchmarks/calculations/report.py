"""Audit captured answers and reproduce the tables without model calls."""

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from statistics import quantiles

from additional import LABELS, filename, frozen_protocol
from evaluate import ARMS, MODELS, correct, menu, parse, validate

from biomathkit import REGISTRY, calculate

BASE = Path(__file__).parent
CASES = json.loads((BASE / "protocol.json").read_text())["cases"]
NAMES = dict(zip(MODELS, ["GPT-6.2 Sol", "Claude Opus 5.5", "Gemini 4 Argon"], strict=True))
DOMAINS = list(dict.fromkeys(c["domain"] for c in CASES))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(spec, records, models=MODELS, unavailable=()):
    validate()
    require(
        spec == dict(frozen_protocol(), models=list(models)),
        "Protocol or code differs from the frozen run",
    )
    rows = {}
    for r in records:
        key = (r["model"], r["arm"], r["id"])
        require(key not in rows, f"Duplicate {key}")
        rows[key] = r
    expected = {(m, a, c["id"]) for m in models for a in ARMS for c in CASES}
    blocked = {(m, "direct", q) for m, q in unavailable}
    require(blocked <= expected and len(blocked) == len(unavailable), "Invalid transport exclusions")
    require(rows.keys() == expected - blocked, "Incomplete or unexpected trial set")
    for m in models:
        for c in CASES:
            for a in ARMS:
                if (m, a, c["id"]) in blocked:
                    continue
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
        # A valid call can omit inputs needed to populate a particular subresult.
        if not isinstance(value, dict) or field not in value:
            return False
        value = value[field]
    return correct(c, value)


def hit(c, r, precision=2):
    return int(r["status"] == "answered" and correct(c, r["answer"], precision))


def pct(x, n):
    return f"{x}/{n} ({100 * x / n:.1f}%)"


def interval(changes, cases=CASES):
    # Reuse the same resampled question indices in each arm. Keep ten per domain.
    rng = random.Random(65279)
    strata = [[v for c, v in zip(cases, changes, strict=True) if c["domain"] == d] for d in DOMAINS]
    values = [
        sum(sum(rng.choices(group, k=len(group))) for group in strata) * 100 / len(cases)
        for _ in range(10000)
    ]
    cut = quantiles(values, n=40, method="inclusive")
    return f"{cut[0]:+.1f} to {cut[-1]:+.1f}"


def build(rows, names=NAMES, data_file="trials.jsonl"):
    models = tuple(names)
    matched = {m: [c for c in CASES if (m, "direct", c["id"]) in rows] for m in models}
    partial = any(len(group) != len(CASES) for group in matched.values())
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
    if partial:
        lines[2] = (
            "The [study design](README.md) describes the 60 questions and two conditions. Scores, changes and resampling ranges use only matched pairs. The [timeout list](timeouts.json) identifies direct requests with no completed answer after retries. We kept their assisted answers in the audit. Change is in percentage points (pp)."
        )
    for m in models:
        pairs = [tuple(hit(c, rows[m, a, c["id"]]) for a in ARMS) for c in matched[m]]
        n = len(pairs)
        left = sum(direct for direct, _ in pairs)
        right = sum(r for _, r in pairs)
        gains = pairs.count((0, 1))
        losses = pairs.count((1, 0))
        change = 100 * (right - left) / n
        ci = interval([after - before for before, after in pairs], matched[m])
        lines.append(
            f"| {names[m]} | {pct(left, n)} | {pct(right, n)} | {change:+.1f} | {gains} | {losses} | {ci} |"
        )
        totals.append((names[m], f"{left / n:.1%}", f"{right / n:.1%}", f"{change:+.1f} pp"))
    lines += [
        "",
        "## By domain",
        "",
        "Each cell gives the number correct out of 10, direct → assisted."
        if not partial
        else "Counts show direct → assisted out of ten pairs unless a smaller denominator appears in parentheses.",
        "",
    ]
    by_domain = {}
    for d in DOMAINS:
        by_domain[d] = {}
        for m in models:
            sub = [c for c in matched[m] if c["domain"] == d]
            pair = " → ".join(str(sum(hit(c, rows[m, a, c["id"]]) for c in sub)) for a in ARMS)
            by_domain[d][m] = pair if len(sub) == 10 else f"{pair} (of {len(sub)})"
    if len(models) <= len(DOMAINS):
        lines += ["| Domain | " + " | ".join(names.values()) + " |", "|---|" + "---:|" * len(names)]
        for d, scores in by_domain.items():
            lines.append(f"| {d} | " + " | ".join(scores.values()) + " |")
    else:
        lines += ["| Model | " + " | ".join(DOMAINS) + " |", "|---|" + "---:|" * len(DOMAINS)]
        for m in models:
            lines.append(
                f"| {names[m]} | " + " | ".join(scores[m] for scores in by_domain.values()) + " |"
            )
    lines += [
        "",
        "## Tool use and answer format",
        "",
        (
            "Tool counts cover all 60 assisted responses per model. The final column excludes transport failures. "
            if partial
            else "The denominator includes all 60 questions, including missing or invalid final answers. "
        )
        + "A valid call means that BioMathKit ran. The model may still have chosen the wrong method or inputs, or copied the wrong output.",
        "",
        "| Model | Requested a tool | Valid call | Intended method ran | Replayed output passed | No usable final answer, direct / assisted |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for m in models:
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
            str(
                sum(
                    rows[m, a, c["id"]]["status"] != "answered" for c in CASES if (m, a, c["id"]) in rows
                )
            )
            for a in ARMS
        )
        lines.append(f"| {names[m]} | " + " | ".join(map(str, counts)) + f" | {bad} |")
    if data_file == "additional.jsonl":
        lines += [
            "",
            "## Why answers missed",
            "",
            "Counts for paired trials show direct → assisted. A wrong value includes an incorrect null. An unusable response with a length stop counts only in the token limit column. Each miss appears once.",
            "",
            "| Model | Wrong value | Token limit | Invalid answer | Invalid tool sequence |",
            "|---|---:|---:|---:|---:|",
        ]
        for m in models:
            misses = {
                a: Counter(
                    rows[m, a, c["id"]]["status"] for c in matched[m] if not hit(c, rows[m, a, c["id"]])
                )
                for a in ARMS
            }
            cells = [
                " → ".join(str(misses[a][status]) for a in ARMS)
                for status in ("answered", "length", "invalid_answer", "invalid_tool_sequence")
            ]
            lines.append(f"| {names[m]} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Sensitivity to numerical tolerance",
        "",
        ("Counts out of 60. " if not partial else "Counts use the paired denominators above. ")
        + "The 1% setting is the primary result. The other thresholds are sensitivity checks. The three exact-match items stay fixed.",
        "",
        "| Model | 0.1% direct → assisted | 1% direct → assisted | 10% direct → assisted |",
        "|---|---:|---:|---:|",
    ]
    for m in models:
        cells = [
            " → ".join(str(sum(hit(c, rows[m, a, c["id"]], p) for c in matched[m])) for a in ARMS)
            for p in (3, 2, 1)
        ]
        lines.append(f"| {names[m]} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Per-question audit",
        "",
        f"Each pair shows the direct result first. A check mark is a pass and a cross is a miss. Scoring uses full precision. See [the recorded answers]({data_file}) for exact values, tool selections and successful inputs.",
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
        for m in models:
            pair = []
            for a in ARMS:
                if (m, a, c["id"]) not in rows:
                    pair.append("unavailable")
                    continue
                r = rows[m, a, c["id"]]
                value = json.dumps(r["answer"]) if r["status"] == "answered" else r["status"]
                pair.append(("✓" if hit(c, r) else "✗") + f" `{value}`")
            details.append(f"- {names[m]} " + " → ".join(pair))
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
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--additional", action="store_true", help="Replay the additional routes")
    selection.add_argument("--model", help="Score one new route from additional.py")
    args = parser.parse_args()
    if args.collect and args.out.resolve() == BASE.resolve():
        parser.error("Use --out with a separate directory for a new evaluation")
    names = LABELS if args.additional else NAMES
    if args.model:
        names = {args.model: args.model}
    prefix = "additional" if args.additional else "trials"
    data_file = prefix + ".jsonl"
    result_file = "additional.md" if args.additional else "results.md"
    if args.collect and args.additional and (args.out / "timeouts.json").exists():
        parser.error("Use a fresh output directory without prior exclusions")
    if args.collect:
        spec = json.loads((args.collect / "protocol.json").read_text())
        records = [
            json.loads((args.collect / filename(m, a, c)).read_text())
            for c in CASES
            for m in names
            for a in ARMS
        ]
    else:
        spec = json.loads((args.out / "protocol.json").read_text())
        if args.additional:
            require(spec["models"] == list(MODELS), "Unexpected original model list")
            spec["models"] = list(names)
        records = [json.loads(s) for s in (args.out / data_file).read_text().splitlines()]
    exclusions = args.out / "timeouts.json"
    unavailable = (
        json.loads(exclusions.read_text())
        if args.additional and not args.collect and exclusions.is_file()
        else []
    )
    rows = audit(spec, records, tuple(names), unavailable)
    report, totals = build(rows, names, data_file)
    for result in totals:
        print(*result)
    print(Counter(r["status"] for r in records))
    if args.collect:
        args.out.mkdir(exist_ok=True, parents=True)
        if args.additional:
            (args.out / "protocol.json").write_bytes((BASE / "protocol.json").read_bytes())
        else:
            (args.out / "protocol.json").write_bytes((args.collect / "protocol.json").read_bytes())
        (args.out / data_file).write_text(
            "".join(json.dumps(r, sort_keys=True, allow_nan=False) + "\n" for r in records)
        )
        (args.out / result_file).write_text(report)
    else:
        require(report == (args.out / result_file).read_text(), "Published report differs from replay")


if __name__ == "__main__":
    main()
