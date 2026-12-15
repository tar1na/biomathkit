"""Public feedback distinguishes result issues, context and method documentation."""

import asyncio
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient
from fastmcp import Client

from biomathkit import REGISTRY, calculate, catalog
from biomathkit.api import create_app
from biomathkit.config import Settings
from biomathkit.mcp import build_mcp
from examples.cases import CASES, SPECIALIST_CASES, meal_example


def example(name, **changes):
    inputs = deepcopy((CASES | SPECIALIST_CASES)[name][0])
    return calculate(name, include_specialist=True, **(inputs | changes))


def test_metadata_is_not_a_warning():
    for slug, spec in catalog(include_specialist=True).items():
        result = example(slug)
        assert spec.info()["limitations"] == spec.limitation
        assert spec.limitation not in result["warnings"] + result["notes"], slug
        assert result["quality"]["complete"] or result["warnings"], slug
        for key in ("warnings", "notes"):
            assert result[key] == list(dict.fromkeys(result[key]))
            assert all(s.strip() for s in result[key])


def test_clean_conversion():
    answer = example("lab-conversion")
    assert answer["result"]["observation"]["value"] == 97.24
    assert answer["warnings"] == answer["notes"] == []
    assert "limitations" not in answer and "Lp(a)" in REGISTRY["lab-conversion"].info()["limitations"]
    assert example("bmi")["warnings"] == []
    assert example("sleep-efficiency")["warnings"] == []
    assert example("lipid-panel", equation=None)["warnings"] == []


@pytest.mark.parametrize(
    "changes,fragment",
    [
        ({"analyte": "lpa", "target": "nmol/L"}, "Lp(a)"),
        ({"analyte": "lipoprotein_a", "target": "nmol/L"}, "Lp(a)"),
        ({"analyte": "not_a_real_lab"}, "analyte"),
        ({"unit": None}, "unit"),
        ({"target": "kg"}, "unit"),
        ({"specimen": "urine"}, "specimen"),
        ({"analyte": "hba1c", "value": 1, "unit": "%", "target": "si"}, "scale"),
        ({"comparator": "<"}, "inequality"),
        ({"comparator": "missing", "value": None}, "zero"),
        ({"comparator": "not_detected", "value": None}, "zero"),
    ],
)
def test_lab_feedback(changes, fragment):
    response = example("lab-conversion", **changes)
    assert len(response["warnings"]) == 1
    assert fragment in response["warnings"][0]
    assert response["notes"] == []


def test_panel_deduplicates_and_preserves_flags():
    a = dict(analyte="creatinine", value=1.1, unit="mg/dL", sample_id="a", comparator="<")
    b = dict(analyte="glucose", value=90, unit="mg/dL", sample_id="a", comparator=">")
    r = calculate("lab-panel", measurements=[a, b])
    assert len(r["warnings"]) == 1 and "inequality" in r["warnings"][0]
    assert r["result"]["issue_count"] == 0
    r = calculate("lab-panel", measurements=[a, b | {"sample_id": "b"}])
    assert "conflicting_sample_id" in r["result"]["issues"] and len(r["warnings"]) == 2
    assert calculate("lab-panel", measurements=[a], target="homa1")["warnings"]
    r = example("lab-conversion", analyte="vitamin_d_25oh", unit="ng/mL", target="si")
    assert r["notes"] == [r["result"]["observation"]["note"]] and not r["warnings"]
    fhir = deepcopy(CASES["fhir-observation"][0])
    fhir["observation"]["valueQuantity"]["comparator"] = "<"
    assert (
        calculate("fhir-observation", **fhir)["warnings"]
        == example("lab-conversion", comparator="<")["warnings"]
    )


def test_incomplete_or_estimated_meals():
    unknown = example("meal-nutrients")
    assert "subtotals" in unknown["warnings"][0] and unknown["result"]["amounts"]["fiber_g"] is None
    known = meal_example(fiber_g=0)
    assert calculate("meal-nutrients", **known)["warnings"] == []
    known["items"][0]["estimated"] = True
    approx = calculate("meal-nutrients", **known)
    assert approx["notes"] and not approx["warnings"]
    assert example("food-portion", estimated=True)["notes"]
    assert example("sweat-rate")["notes"] and not example("sweat-rate")["warnings"]
    assert example("sleep-duration")["warnings"]


def test_verification_keeps_issues_distinct():
    correct = example("verify-answer", reported_value=7)
    assert correct["warnings"] == correct["result"]["original_warnings"] == []
    wrong = example("verify-answer")
    assert len(wrong["warnings"]) == 1 and wrong["result"]["original_warnings"] == []
    inputs = CASES["lab-conversion"][0] | dict(comparator="<")
    replay = calculate("verify-answer", calculator="lab-conversion", inputs=inputs, reported_value=97.24)
    assert len(replay["warnings"]) == 2
    assert replay["result"]["original_warnings"] == replay["warnings"][:1]
    inputs = CASES["food-portion"][0] | dict(estimated=True)
    quantity = calculate("food-portion", **inputs)
    check = calculate(
        "verify-answer",
        calculator="food-portion",
        inputs=inputs,
        field="amounts.energy_kcal",
        reported_value=quantity["result"]["amounts"]["energy_kcal"],
    )
    assert check["notes"] == check["result"]["original_notes"] == quantity["notes"]
    assert check["quality"] == quantity["quality"]


def test_reliability_thresholds_are_conditional():
    for tg, ldl, flag in [(149, 69, False), (150, 70, False), (150, 69, True)]:
        lipids = dict(hdl_mg_dl=50, total_cholesterol_mg_dl=50 + ldl + tg / 5)
        direct = calculate("friedewald", age_years=45, fasting_triglycerides_mg_dl=tg, **lipids)
        panel = calculate(
            "lipid-panel", equation="friedewald", fasting=True, triglycerides_mg_dl=tg, **lipids
        )
        assert direct["warnings"] == panel["warnings"]
        assert bool(direct["warnings"]) == flag
    assert not example("lipid-panel", equation="martin-hopkins")["warnings"]
    for age in [34, 35, 65, 66]:
        r = example("fib-4", age_years=age)
        assert bool(r["warnings"]) == r["result"]["age_caution"]
    assert example("homa1", fasting_glucose_mg_dl=63)["warnings"]
    assert not example("homa1", fasting_glucose_mg_dl=64)["warnings"]
    assert example("hillier-sodium", glucose_mg_dl=401)["warnings"]
    assert not example("hillier-sodium", glucose_mg_dl=400)["warnings"]
    assert not example("supplement-exposure", supplements=[210])["warnings"]
    assert example("supplement-exposure", supplements=[211])["warnings"]
    assert example(
        "supplement-exposure",
        profile="us_canada",
        nutrient="vitamin_b12_mcg",
        food=1,
        fortified=0,
        supplements=[],
    )["warnings"]
    assert len(example("supplement-schedule", food=[None, 0])["warnings"]) == 2


def test_messages_across_batch_and_mcp():
    args = [
        CASES["lab-conversion"][0] | extra
        for extra in ({}, {"target": "kg"}, {"analyte": "bun", "target": "si"})
    ]
    expected = [calculate("lab-conversion", **x) for x in args]
    with TestClient(create_app(Settings({})), base_url="http://localhost") as http:
        assert (
            http.post(
                "/v2/batch", json=[dict(calculator="lab-conversion", inputs=x) for x in args]
            ).json()
            == expected
        )

    async def verify():
        async with Client(build_mcp()) as client:
            for x, answer in zip(args, expected, strict=True):
                out = await client.call_tool(
                    "convert_lab_units", dict(method="lab_conversion", inputs=x)
                )
                assert out.structured_content == answer

    asyncio.run(verify())
