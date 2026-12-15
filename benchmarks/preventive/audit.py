"""Recompute both editions from the visible prompts without BioMathKit or cases.py."""

import csv
import hashlib
import json
import re
from copy import deepcopy
from datetime import date
from decimal import Decimal as D
from decimal import localcontext
from itertools import combinations
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).parent
ORIGINAL = ROOT / "wellness.json"
AUDITED = ROOT / "wellness-v2.json"
V1_SHA = "8cad7e06ee91013909029e1aac16ad51b5354b9cbed78066a7193123bf27d86c"


def read_rules():
    with (ROOT / "rules.tsv").open(encoding="utf-8") as f:
        return {int(r["template"]): r for r in csv.DictReader(f, delimiter="\t")}


def template(row):
    return 1 + (row - 1) % 35 if row <= 350 else 36 + (row - 351) % 10


def recompute(k, question):
    """Use only the template identity and literal quantities in the question."""
    x = [D(v) for v in re.findall(r"[0-9]+(?:\.[0-9]+)?", question)]
    if k == 1:
        return x[0] * x[1] / 100 / 4
    if k == 2:
        return x[1] * x[0] / 100
    if k == 3:
        return x[2] * 1000 / (D("4.184") * x[1])
    if k == 4:
        return x[2] / x[1] * x[3]
    if k == 5:
        return x[2] / x[0] * x[3]
    if k == 6:
        return (mean(x[2:]) / mean(x[:2]) - 1) * 100
    if k in (7, 8):
        return x[k - 7] * 100 / sum(x)
    if k == 9:
        return mean(x[::2]) - mean(x[1::2])
    if k == 10:
        return 300 - mean(x[1:])
    if k == 11:
        return x[2] / (x[1] / 100) ** 2
    if k == 12:
        return x[0] * (x[1] / 100) ** 2
    if k == 13:
        return (x[0] * x[1] / 3600).sqrt()
    if k == 14:
        return x[2] / x[1]
    if k in (15, 16):
        _, a, b, c, d = x
        fat = c * d / 100 - a * b / 100
        return fat if k == 15 else c - a - fat
    if k == 17:
        _, minutes, start, end, drink, urine = x
        return ((start - end) * 1000 + drink - urine) / (minutes / 60) / 1000
    if k == 18:
        return x[1] * 36 / (37 - x[2])
    if k == 19:
        return (x[2] - 1) * x[1] * x[3] * x[4] / 60
    if k == 20:
        return (x[1] - x[2]) / x[3]
    if k == 21:
        age, lb, minutes, bpm, _ = x
        return (
            D("132.853")
            + D("6.315")
            - sum(
                a * b
                for a, b in zip(
                    [lb, age, minutes, bpm],
                    map(D, ["0.0769", "0.3877", "3.2649", "0.1565"]),
                    strict=True,
                )
            )
        )
    if k == 22:
        return 100 * x[0] / x[1]
    if k == 23:
        return sum(max(8 - v, D(0)) for v in x[1:])
    if k == 24:
        return mean(x[1:])
    if k in (25, 26):
        clocks = [D(h) * 60 + D(m) for h, m in re.findall(r"(\d\d):(\d\d)", question)]
        start, end, late, wake = clocks
        work = mean([start, end + 1440]) % 1440
        free = mean([late, wake])
        return (free if k == 25 else abs(free - work)) / 60
    if k == 27:
        return (x[2] / x[0] - 1) * 100
    if k == 28:
        return x[2] - x[0]
    if k == 29:
        days = x[1:4]
        values = x[5:]
        if len(x) == 10:
            days = x[1:5]
            values = x[6:]
        return median(
            (values[j] - values[i]) * 7 / (days[j] - days[i])
            for i, j in combinations(range(len(days)), 2)
        )
    if k == 30:
        return mean(x[-2:])
    if k == 31:
        return 350 - x[1]
    if k == 32:
        return (12 if x[0] < 12 else 11) - x[1]
    if k == 33:
        start, finish = map(date.fromisoformat, re.findall(r"\d{4}-\d\d-\d\d", question))
        return D(finish.toordinal() - start.toordinal())
    if k == 34:
        return "missing"
    if k == 35:
        return "unsupported"
    if k == 36:
        return x[0] / 40
    if k == 37:
        return x[0] * x[1] / (x[1] + x[2])
    if k == 38:
        return x[2] * 1000 * x[0] / x[1]
    if k == 39:
        return x[1] / x[0] + x[2]
    if k == 40:
        _, food, fortified, a, b1, b2 = x
        return food + fortified + a + mean([b1, b2])
    if k in (41, 42, 43):
        return x[0] * D({41: "0.0555", 42: "0.02586", 43: "88.4"}[k])
    if k == 44:
        return x[1] - (x[2] + x[3] / 5)
    if k == 45:
        return (x[1] + 2 * x[2]) / 3
    raise ValueError(k)


# A changed prompt always gets a new protocol digest, even if its key is unchanged.
EDITS = {
    3: ("kcal", "thermochemical kcal"),
    5: ("I consumed", "Assume uniform composition. I consumed"),
    7: ("What percentage", "What percentage of the total protein mass"),
    8: ("What percentage", "What percentage of the total protein mass"),
    9: ("Signed average", "Taking intake minus expenditure, what is the signed average"),
    10: ("the AI", "the adequate intake"),
    17: ("Sweat rate", "Assume no other mass transfers. Estimated sweat rate"),
    18: ("Brzycki estimated", "Using the integer-coefficient Brzycki equation, find the estimated"),
    21: (
        "Rockport one-mile walk:",
        "Rockport one-mile walk on a flat course at fastest walking pace, University of New Mexico relative equation for a",
    ),
    23: ("summing only deficits", "summing deficits on observed days only"),
    31: ("fruit and vegetables.", "eligible fruit and vegetables in one day, excluding starchy roots."),
    33: ("Gestational age", "Using the last period start as day zero, estimated gestational age"),
    38: ("g of salt", "g of pure sodium chloride"),
    40: ("EFSA, female age 30.", "Female age 30."),
    41: ("CDC chemistry factor", "CDC NHANES BIOPRO_L factor before rounding"),
    42: ("CDC chemistry factor", "CDC NHANES TCHOL_E factor before rounding"),
    43: ("CDC chemistry factor", "CDC NHANES BIOPRO_L factor before rounding"),
    45: (
        "Estimate mean arterial pressure",
        "Assume normal heart rate. Use the one-third pulse pressure approximation to estimate mean arterial pressure",
    ),
}


def revise(original, k):
    row = deepcopy(original)
    q = row["question"]
    args = row["inputs"]
    if k in EDITS:
        old, new = EDITS[k]
        if q.count(old) != 1:
            raise ValueError((k, q))
        q = q.replace(old, new)
    if k == 4:
        del args["serving_g"]
    if k == 18:
        q = q.removesuffix("?") + "."
    if k in (27, 28) and args["observations"][1]["value"] == 40:
        args["observations"][1]["value"] = 38
        q = q.replace("then 40%", "then 38%")
    if k == 29:
        # A three-point equally spaced slope is always the endpoint slope.
        # Add an irregular follow-up so endpoint-only and least squares shortcuts fail.
        obs = args["observations"]
        followup = round(68.5 + (obs[-1]["value"] - 65) * 0.7, 1)
        obs.append(dict(day="2026-01-26", value=followup))
        args["window"] = 4
        q = (
            q.replace("8 and 15", "8, 15 and 26")
            .replace(" kg.", f", {followup} kg.")
            .replace("using a two-reading rolling window", "over the entire series, using elapsed days")
        )
    if k == 32 and args["age_months"] == 12:
        args["age_months"] = 16
        q = q.replace("Age 12 months", "Age 16 months")
    if k == 42:
        args["analyte"] = "total_cholesterol"
        q = q.replace("Convert cholesterol", "Convert serum total cholesterol")
    if k == 44:
        q = q.replace("fasting total", "morning sample after an overnight fast, total")
    row["question"] = q
    return row


def issue(k, row):
    if k == 32 and row["inputs"]["age_months"] == 12:
        return "overlap at first birthday"
    if k in (27, 28) and row["expected"] == 0:
        return "zero masks the unit distinction"
    return {
        29: "rolling window conflicts with full-series key",
        42: "CDC factor depends on cycle",
        18: "rounded coefficient variants",
        45: "MAP approximation unspecified",
        21: "Rockport equation variant unspecified",
        3: "calorie convention unspecified",
    }.get(k, "")


def validate():
    if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != V1_SHA:
        raise ValueError("Unexpected original")
    rules = read_rules()
    sources = json.loads((ROOT / "sources.json").read_text())
    if (
        set(rules) != set(range(1, 46))
        or {s for r in rules.values() for s in r["sources"].split()} != sources.keys()
    ):
        raise ValueError("Evidence coverage")
    originals = json.loads(ORIGINAL.read_text())
    if len(originals) != 500:
        raise ValueError("Row count")
    rows = []
    records = []
    with localcontext() as ctx:
        ctx.prec = 45
        for i, old in enumerate(originals, 1):
            k = template(i)
            rule = rules[k]
            if old["row"] != i or any(old[f] != rule[f] for f in ("calculator", "field")):
                raise ValueError((i, "routing"))
            check = recompute(k, old["question"])
            if isinstance(check, str):
                if old["expected"] != check:
                    raise ValueError((i, "status"))
            elif abs(D(str(old["expected"])) - check) > D("1e-12"):
                raise ValueError((i, old["expected"], check))
            row = revise(old, k)
            answer = recompute(k, row["question"])
            row["expected"] = answer if isinstance(answer, str) else float(answer)
            row.update(template=k, unit=rule["unit"], sources=rule["sources"].split())
            rows.append(row)
            records.append(
                dict(
                    row=i,
                    template=k,
                    legacy_key=old["expected"],
                    recalculated=str(check),
                    audited_key=row["expected"],
                    issue=issue(k, old),
                    prompt_changed=row["question"] != old["question"],
                    key_changed=answer != check,
                    **{f: rule[f] for f in ("calculator", "field", "unit", "sources")},
                )
            )
    return rows, records


if __name__ == "__main__":
    rows, records = validate()
    AUDITED.write_text(json.dumps(rows, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    with (ROOT / "audit.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    print(
        "Verified",
        len(records),
        "rows.",
        sum(r["prompt_changed"] for r in records),
        "prompts revised.",
        sum(r["key_changed"] for r in records),
        "answers changed.",
    )
    print("SHA256", hashlib.sha256(AUDITED.read_bytes()).hexdigest())
