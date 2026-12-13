"""Offline replay of independent reference cases. No model or network required."""

import json
import math

from biomathkit import calculate
from biomathkit.calculators.agents import lookup

from .cases import CASES, validate


def replay(c):
    slug, inputs, path = c["calculator"], c["inputs"], c["path"]
    result = calculate(slug, **inputs)["result"]
    val, _, _ = lookup(result, path)
    if c["second"]:
        step = c["second"]
        slug, inputs, path = step["slug"], step["inputs"] | {step["key"]: val}, step["path"]
        result = calculate(slug, **inputs)["result"]
    value, unit, cmp = lookup(result, path)
    if slug == "lab-conversion" and result["observation"]["issue"]:
        assert result["observation"]["issue"] in {
            "assay_dependent",
            "incompatible_unit",
            "unknown_analyte",
        }
        return dict(answer=None, unit=None, comparator="unsupported")
    checked = calculate(
        "verify-answer",
        calculator=slug,
        inputs=inputs,
        field=path,
        reported_value=value,
        reported_comparator=cmp,
        reported_unit=c["expected"]["unit"],
    )["result"]
    assert checked["matches"] and checked["unit_checked"], (c["id"], checked)
    return dict(answer=value, unit=checked["expected_unit"], comparator=cmp)


def score(expected, answer):
    good = isinstance(answer, dict) and set(answer) == {"answer", "unit", "comparator"}
    num = answer.get("answer") if good else None
    ref = expected["answer"]
    numeric = good and (
        (ref is None and num is None)
        or (
            ref is not None
            and type(num) in (float, int)
            and math.isfinite(num)
            and math.isclose(num, ref, abs_tol=1e-8, rel_tol=1e-5)
        )
    )
    units = good and answer["unit"] == expected["unit"]
    qualifier = good and answer["comparator"] == expected["comparator"]
    return dict(
        correct=numeric and units and qualifier, numeric=numeric, unit=units, qualifier=qualifier
    )


def check():
    validate()
    for c in CASES:
        actual = replay(c)
        assert score(c["expected"], actual)["correct"], (c, actual)
        if c["expected"]["answer"] is not None:
            assert math.isclose(c["expected"]["answer"], actual["answer"], abs_tol=1e-10, rel_tol=1e-12)
    return len(CASES)


if __name__ == "__main__":
    print(json.dumps({"reference_cases_passed": check()}))
