import copy

import pytest

from biomathkit import calculate
from examples.cases import CASES


def replay(**updates):
    return calculate("verify-answer", **(CASES["verify-answer"][0] | updates))["result"]


def test_replay():
    r = replay()
    assert r["expected"] == 7 and r["absolute_difference"] == 0.1 and r["reason"] == "numeric_mismatch"
    assert (
        r["original_version"]
        and r["original_warnings"] == []
        and r["original_notes"] == []
        and "martin-2013" in r["original_evidence"]["references"]
    )
    assert replay(reported_unit="1", reported_value=7)["matches"]
    assert replay(reported_unit="mg/dL", reported_value=7)["reason"] == "unit_mismatch"
    assert replay(reported_value=None)["reason"] == "missing_value_mismatch"
    assert (
        replay(
            calculator="measurement-trend",
            field="rolling.0.mean",
            inputs=CASES["measurement-trend"][0],
            reported_unit="%",
            reported_value=41,
        )["reason"]
        == "unverified_unit"
    )
    args = dict(
        calculator="lab-conversion",
        inputs=dict(analyte="glucose", unit="mg/dL", target="mmol/L", value=10, comparator="<"),
        field="observation.value",
        decimals=2,
        reported_unit="mmol/L",
        reported_value=0.56,
    )
    assert replay(**args)["reason"] == "comparator_mismatch"
    assert replay(**args, reported_comparator="<")["matches"]
    for fields in [
        dict(calculator="verify-answer"),
        dict(calculator="diet-optimization"),
        dict(field="unknown"),
        dict(field="ratios"),
        dict(field="equation"),
    ]:
        with pytest.raises(ValueError):
            replay(**fields)


def test_import():
    x = copy.deepcopy(CASES["fhir-observation"][0])
    obs = x["observation"]
    q = obs["valueQuantity"]
    obs["referenceRange"] = [dict(low=q | dict(value=0.5), high=q | dict(value=1.5))]
    q.update(comparator="<", unit="mg/dL")
    r = calculate("fhir-observation", **x)["result"]["normalized"]
    assert (r["value"], r["lower"], r["upper"], r["comparator"]) == (97.24, 44.2, 132.6, "<")
    for section, field, bad in [
        (x["binding"], "code", "2345-7"),
        (obs, "status", "preliminary"),
        (q, "unit", "g/L"),
        (obs["referenceRange"][0]["low"], "code", "mg/L"),
    ]:
        old = section[field]
        section[field] = bad
        with pytest.raises(ValueError):
            calculate("fhir-observation", **x)
        section[field] = old
    obs["subject"] = {"reference": "Patient/example"}
    with pytest.raises(ValueError):
        calculate("fhir-observation", **x)


def test_result_scales():
    assert replay(
        calculator="measurement-trend",
        inputs=CASES["measurement-trend"][0],
        field="per_day",
        reported_unit="pp/day",
        reported_value=2 / 31,
    )["matches"]
    assert replay(
        calculator="apri", inputs=CASES["apri"][0], field="score", reported_unit="1", reported_value=0.5
    )["matches"]
    assert calculate("fhir-observation", **CASES["fhir-observation"][0])["result"]["convertible"]


def test_unsupported_is_distinct_from_unknown_or_exact():
    args = dict(
        calculator="lab-conversion",
        inputs=dict(analyte="lpa", value=42, unit="mg/dL", target="nmol/L"),
        field="observation.value",
        reported_value=None,
    )
    assert not replay(**args)["matches"]
    assert replay(**args, reported_comparator="unsupported")["matches"]


def test_shortcuts_only_resolve_single_observations():
    for field in [None, "value", "result", "result.value", "result.observation.value"]:
        r = replay(
            calculator="lab-conversion",
            inputs=dict(analyte="HbA1c", unit="mmol/mol", target="%", value=48),
            field=field,
            reported_unit="%",
            reported_value=6.54304,
        )
        assert r["matches"] and r["resolved_field"] == "observation.value"
    r = calculate(
        "verify-answer",
        calculator="fhir-observation",
        inputs=CASES["fhir-observation"][0],
        reported_value=97.24,
        reported_unit="µmol/L",
    )["result"]
    assert r["matches"] and r["resolved_field"] == "normalized.value"
    with pytest.raises(ValueError):
        replay(field=None)
    with pytest.raises(ValueError):
        replay(field="value")
    assert replay(field="result.martin_factor", reported_value=7)["matches"]


def test_case_preservation():
    args = dict(analyte="HbA1c", unit="mmol/mol", target="%", value=48)
    obs = calculate("lab-conversion", **args)["result"]["observation"]
    assert obs["original"]["analyte"] == "HbA1c"
    assert obs["value"] == 6.54304
    assert (
        calculate("lab-conversion", **(args | dict(unit="MMOL/MOL")))["result"]["observation"]["issue"]
        == "incompatible_unit"
    )
