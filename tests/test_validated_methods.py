"""External numerical comparisons and eligibility for the reviewed legacy requests."""

import asyncio

import pytest
from fastmcp import Client

from biomathkit import REGISTRY, calculate
from biomathkit.mcp import build_mcp
from biomathkit.mcp_catalog import discover, search
from examples.cases import CASES


def test_cunningham_1991_ace_example():
    # American Council on Exercise, Certified News 2882, worked example.
    direct = calculate("resting-energy-ffm", age_years=48, fat_free_mass_kg=72)
    paired = calculate("resting-energy-ffm", age_years=48, weight_kg=80, body_fat_percent=10)
    assert direct == paired
    assert direct["method"] == "cunningham-1991"
    assert direct["result"]["fat_free_mass_kg"] == 72
    assert round(direct["result"]["kcal_day"]) == 1925
    assert direct["result"]["kcal_day"] == pytest.approx(1925.2)
    assert "iraki-ree" in direct["evidence"]["references"]
    # Preserve the continuous mass through to the final prediction.
    value = calculate("resting-energy-ffm", age_years=18, weight_kg=73.5, body_fat_percent=19.5)
    assert value["result"]["fat_free_mass_kg"] == pytest.approx(59.1675)
    assert value["result"]["kcal_day"] == pytest.approx(1648.018)


@pytest.mark.parametrize(
    "inputs",
    [
        {},
        dict(weight_kg=80),
        dict(body_fat_percent=10),
        dict(fat_free_mass_kg=72, weight_kg=80),
        dict(fat_free_mass_kg=72, body_fat_percent=10),
        dict(fat_free_mass_kg=0),
        dict(lean_mass_kg=72),
        dict(weight_kg=80, body_fat_percent=100),
        dict(weight_kg=80, body_fat_percent=0),
        dict(weight_kg=80, body_fat_percent=10, age_years=17.99),
        dict(fat_free_mass_kg=72, age_years=125),
    ],
)
def test_resting_mass_source_required(inputs):
    with pytest.raises(ValueError):
        calculate("resting-energy-ffm", **(dict(age_years=48) | inputs))


# Nordic Nutrition Recommendations 2023, Fluid and water balance, Recommendations.
@pytest.mark.parametrize(
    "first,stop,male,female",
    [(24, 48, 1300, 1300), (48, 108, 1600, 1600), (108, 168, 2100, 1900), (168, 1500, 2500, 2000)],
)
def test_water_reference_bands(first, stop, male, female):
    for sex, expected in (("male", male), ("female", female)):
        for month in range(first, stop):
            r = calculate("efsa-water", age_months=month, sex=sex, stage="standard")
            assert r["result"]["total_water_ml_day"] == expected
            assert r["evidence"]["type"] == "reference_lookup"
            assert "food" in r["notes"][0] and not r["evidence"]["datasets"]


def test_water_life_stages_and_calendar_age():
    # Zhou et al. 2019, introduction, EFSA reference totals (not cohort means).
    for stage, ml in [("pregnant", 2300), ("lactating", 2700)]:
        for age in (18, 30, 50):
            r = calculate("efsa-water", age_years=age, sex="female", stage=stage)
            assert r["result"]["total_water_ml_day"] == ml
            assert "theoretical" in r["notes"][1]
    result = calculate(
        "efsa-water",
        birth_date="2012-02-29",
        measurement_date="2026-02-28",
        sex="male",
        stage="standard",
    )
    assert result["result"]["total_water_ml_day"] == 2500


@pytest.mark.parametrize(
    "changes",
    [
        {"age_years": 1.99},
        {"age_years": 125},
        {"age_years": 17, "stage": "lactating"},
        {"age_years": 51, "stage": "pregnant"},
        {"sex": "male", "stage": "pregnant"},
        {"weight_kg": 70},
        {"exercise_hours": 3},
        {"climate": "hot"},
    ],
)
def test_reject_unsupported_water_inputs(changes):
    with pytest.raises(ValueError):
        calculate("efsa-water", **(CASES["efsa-water"][0] | changes))


@pytest.mark.parametrize(
    "age,sex,hdl,high,risk,years,band",
    [
        # Marma and Lloyd-Jones 2009, pp. 384, 387–388. Use continuous general CVD.
        (45, "male", 58, False, 3.1, 37, "30_to_80"),
        (55, "female", 68, False, 2.4, 39, "30_to_80"),
        (45, "male", 38, True, 46.8, None, "above_80"),
        (55, "female", 48, True, 42.7, None, "above_80"),
        # Further controls for the extrapolation warning and reporting bounds.
        (35, "male", 38, True, 25.3, 76, "30_to_80"),
        (30, "female", 48, True, 12.7, None, "above_80"),
        (30, "male", 58, False, 0.9, None, "below_30"),
    ],
)
def test_heart_age(age, sex, hdl, high, risk, years, band):
    inputs = dict(
        age_years=age,
        sex=sex,
        total_cholesterol_mg_dl=240 if high else 160,
        hdl_mg_dl=hdl,
        systolic_mmhg=150 if high else 110,
        bp_treatment=high,
        diabetes=high,
        smoker=high,
        prior_cvd=False,
    )
    answer = calculate("framingham-heart-age", **inputs)
    result = answer["result"]
    assert (
        result["ten_year_percent"] == calculate("framingham-cvd", **inputs)["result"]["ten_year_percent"]
    )
    assert round(result["ten_year_percent"], 1) == risk
    assert result["heart_age_years"] == years
    assert result["age_band"] == band
    assert bool(answer["warnings"]) == (years is None or years > 74)


def test_heart_age_rounding_discrepancy():
    # The paper reports 60 at age 74. Recheck the 60.5-year boundary using
    # published male log-risk ratios (no rounding of the absolute CVD risk).
    from math import log

    delta = 1.12370 * log(160 / 180) - 0.93263 * log(58 / 45) + 1.93303 * log(110 / 125)
    assert 3.06117 * log(60.5 / 74) < delta < 3.06117 * log(61.5 / 74)
    args = CASES["framingham-heart-age"][0] | dict(age_years=74)
    assert calculate("framingham-heart-age", **args)["result"]["heart_age_years"] == 61


def test_reference_profile_and_age_coefficient():
    # Matching the reference factors must reproduce chronological age exactly.
    for sex in ("male", "female"):
        for age in range(30, 75):
            args = CASES["framingham-heart-age"][0] | dict(
                sex=sex, age_years=age, total_cholesterol_mg_dl=180, hdl_mg_dl=45, systolic_mmhg=125
            )
            result = calculate("framingham-heart-age", **args)["result"]
            assert result["heart_age_years"] == age
            assert result["age_band"] == "30_to_80"


@pytest.mark.parametrize(
    "changes", [dict(age_years=29), dict(age_years=75), dict(prior_cvd=True), dict(hdl_mg_dl=190)]
)
def test_heart_age_eligibility(changes):
    with pytest.raises(ValueError):
        calculate("framingham-heart-age", **(CASES["framingham-heart-age"][0] | changes))


def test_no_implicit_screening_defaults():
    for k in ("diabetes", "smoker", "prior_cvd", "bp_treatment", "sex"):
        inputs = CASES["framingham-heart-age"][0].copy()
        del inputs[k]
        with pytest.raises(ValueError):
            calculate("framingham-heart-age", **inputs)
    with pytest.raises(ValueError):
        calculate("efsa-water", age_years=35, sex="female")


def test_discovery_separates_endpoints_and_reference_systems():
    assert search("Framingham heart age", 45, 3)[0].slug == "framingham-heart-age"
    assert search("Katch-McArdle", 35, 3)[0].slug == "resting-energy-ffm"
    assert search("EFSA total water", 13, 3)[0].slug == "efsa-water"
    assert search("US daily water intake", 35, 3)[0].slug == "dietary-reference"
    assert discover("Canada and EFSA water", 40, 3) == ("ambiguous", [])
    for term in ("hard CHD heart age", "body frame size", "fitness age", "Cunningham 1980"):
        assert discover(term, 40, 3) == ("unsupported", [])
    for term, age in [("Katch-McArdle", 17), ("vascular age", 75), ("EFSA water", 1)]:
        assert not search(term, age, 3)
    for name in ("body-frame", "hale", "life-gain", "fitness-age", "insulin-sensitivity-index"):
        assert name not in REGISTRY


def test_mcp_identifies_missing_measurements():
    async def verify():
        async with Client(build_mcp("compact")) as client:
            for supplied, expected in [
                ([], ["fat_free_mass_kg or both weight_kg and body_fat_percent"]),
                (["weight_kg"], ["body_fat_percent"]),
                (["body_fat_percent"], ["weight_kg"]),
                (["weight_kg", "body_fat_percent"], []),
                (["fat_free_mass_kg"], []),
            ]:
                response = await client.call_tool(
                    "find_calculator",
                    dict(query="Katch-McArdle", provided_fields=["age_years", *supplied]),
                )
                assert response.structured_content["missing_fields"] == expected
                assert response.structured_content["status"] == (
                    "missing_information" if expected else "matched"
                )

    asyncio.run(verify())
