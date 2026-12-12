import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from biomathkit import calculate
from biomathkit.core import Age, table, verify_data
from examples.cases import CASES


def run(name, **changes):
    return calculate(name, **(CASES[name][0] | changes))["result"]


def test_no_intermediate_rounding():
    assert run("bmi", weight_kg=76.55, height_cm=175)["category"] == "normal"
    assert run("homa1", fasting_insulin_uiu_ml=7, fasting_glucose_mg_dl=95)[
        "sensitivity_percent"
    ] == pytest.approx(40500 / 665)
    assert run("homa1", fasting_glucose_mg_dl=63)["beta_percent"] is None
    assert run("heart-rate-variability", nn_ms=[1000, 1050])["pnn50_percent"] == 0


@pytest.mark.parametrize(
    "slug,changes",
    [
        ("bmi", {"age_years": 19}),
        ("bmi", {"weight_kg": float("inf")}),
        ("bmi", {"weight_kg": "75"}),
        ("bmi", {"weight_kg": False}),
        ("bmi", {"weight": 70}),
        ("body-fat", {"abdomen_cm": 30}),
        ("body-fat", {"sex": "female"}),
        ("body-fat", {"hip_cm": 100}),
        ("blood-pressure", {"age_years": 13}),
        ("blood-pressure", {"height_percentile": None}),
        ("body-shape", {"waist_cm": 260, "height_cm": 50}),
        ("target-heart-rate", {"resting_bpm": 210}),
        ("six-minute-walk", {"age_years": 39}),
        ("framingham-cvd", {"age_years": 29}),
        ("framingham-cvd", {"age_years": 75}),
        ("framingham-cvd", {"prior_cvd": True}),
        ("friedewald", {"fasting_triglycerides_mg_dl": 400}),
        ("quicki", {"fasting_insulin_uiu_ml": 0.001}),
        ("phenoage", {"crp_mg_dl": 0}),
        ("kdm", {"age_variance_years2": 0}),
        ("kdm", {"markers": []}),
        ("macronutrients", {"fat_percent": 10}),
        ("energy-requirement", {"activity": "active"}),
        ("bmi-for-age", {"age_months": 229}),
        ("bmi-for-age", {"reference": "who-2006"}),
        ("bmi-for-age", {"reference": "cdc-2022", "age_months": 240}),
        ("dietary-reference", {"stage": "pregnant", "sex": "male"}),
        ("height-for-age", {"length_cm": None}),
        ("head-circumference-for-age", {"age_days": 1827}),
        ("weight-for-length-height", {"age_days": 2000}),
        ("weight-for-age", {"age_days": 4000}),
        ("weight-for-age", {"age_months": 4}),
        ("waist-ratios", {"hip_cm": None, "height_cm": None}),
        ("lipid-ratios", {"total_cholesterol_mg_dl": None}),
    ],
)
def test_domain(slug, changes):
    with pytest.raises(ValueError):
        run(slug, **changes)


def test_calendar():
    assert Age(birth_date="2020-02-29", measurement_date="2021-02-28").months == 12
    assert Age(birth_date="2020-02-29", measurement_date="2020-03-01").days == 1
    assert Age(birth_date="2020-02-29", measurement_date="2020-03-01").months == pytest.approx(1 / 29)
    for params in [
        {},
        dict(age_days=1, birth_date="2020-01-01"),
        dict(birth_date="2022-05-01", measurement_date="2022-01-01"),
    ]:
        with pytest.raises(ValueError):
            Age(**params)


def test_reference_points():
    assert run("bmi-for-age", age_months=50.5, reference="cdc-2022", weight_kg=22.6, height_cm=100)[
        "z_score"
    ] == pytest.approx(2.83, abs=0.01)
    assert run(
        "bmi-for-age",
        age_months=114.5,
        sex="female",
        reference="cdc-2022",
        weight_kg=21.2,
        height_cm=100,
    )["percentile"] == pytest.approx(92.24, abs=0.02)
    assert run("height-for-age", age_days=1826, length_cm=None, height_cm=110)["reference"] == "who-2006"
    assert run("height-for-age", age_days=1827, length_cm=None, height_cm=110)["reference"] == "who-2007"
    assert (
        run("weight-for-length-height", age_days=800, length_cm=None, height_cm=85)["indicator"] == "wfh"
    )
    assert run("weight-for-age", weight_kg=10)["z_score"] > 3
    assert run("weight-for-age", weight_kg=1)["z_score"] < -3
    assert (
        run("bmi-for-age", age_months=36, weight_kg=14, height_cm=96, reference="who-2006")["category"]
        == "within_reference"
    )
    assert run("height-for-age", age_days=730, length_cm=83)["reference"] == "who-2006"


@pytest.mark.parametrize(
    "months,extra",
    [(0, 180), (3, 60), (6, 20), (12, 15), (36, 15), (48, 15), (108, 30), (168, 20), (228, 0)],
)
def test_eer_stages(months, extra):
    result = calculate(
        "energy-requirement",
        age_months=months,
        sex="female",
        weight_kg=4 if months < 12 else 45,
        height_cm=55 if months < 12 else 150,
        activity="active" if months >= 36 else None,
    )
    assert result["result"]["adjustment_kcal_day"] == extra


def test_adult_equations():
    for sex in ["male", "female"]:
        assert run("resting-energy", sex=sex, equation="roza")["kcal_day"] > 1000
        assert run("framingham-cvd", sex=sex, bp_treatment=True)["ten_year_percent"] > 0
        assert run("lean-body-mass", sex=sex)["lean_mass_kg"] > 0
    assert (
        run("body-fat", sex="female", abdomen_cm=None, waist_cm=80, hip_cm=100)["body_fat_percent"] > 0
    )
    assert (
        run("blood-pressure", age_years=13, height_percentile=None, sex=None, systolic_mmhg=140)[
            "category"
        ]
        == "stage_2"
    )
    assert (
        run("blood-pressure", age_years=55, height_percentile=None, sex=None, systolic_mmhg=190)[
            "category"
        ]
        == "severe"
    )


def test_life_stages():
    assert run("dietary-reference", age_years=2)["values"]["Calcium mg/day"]["RDA"] == 700
    assert run("dietary-reference", stage="pregnant")["values"]["Iron mg/day"]["RDA"] == 27
    assert (
        run("dietary-reference", age_years=0, energy_kcal=None)["values"]["Total Water"]["AI Litres/day"]
        == 0.7
    )
    data = dict(age_years=18, sex="female", weight_kg=65, height_cm=160, activity="inactive")
    for bmi, adj in [(17, 300), (23, 200), (26, 150), (32, -50)]:
        assert calculate("energy-requirement", **data, gestation_weeks=20, pre_pregnancy_bmi=bmi)[
            "result"
        ]["adjustment_kcal_day"] == pytest.approx(adj + 183.2)
    assert (
        calculate("energy-requirement", **data, breastfeeding="months_7_12")["result"][
            "adjustment_kcal_day"
        ]
        == 380
    )
    with pytest.raises(ValueError):
        calculate("energy-requirement", **(data | {"activity": None}))


@given(st.floats(0, 10000), st.sampled_from(["glucose", "cholesterol", "triglycerides"]))
def test_conversion_inverse(v, analyte):
    first = run("concentration", value=v, analyte=analyte)
    assert math.isclose(run("concentration", **first, analyte=analyte)["value"], v, abs_tol=1e-10)
    assert math.isclose(
        run("salt-sodium", value=run("salt-sodium", value=v)["sodium_mg"], unit="sodium_mg")["salt_g"],
        v,
        abs_tol=1e-10,
    )


def test_integrity():
    verify_data()
    assert len(table("aap")) == 336


def test_remaining_branches(monkeypatch):
    from biomathkit.core import MANIFEST
    from biomathkit.registry import register

    with pytest.raises(ValueError):
        run("height-for-age", age_days=900)
    assert run("lipid-ratios", total_cholesterol_mg_dl=None, triglycerides_mg_dl=125)["ratios"] == {
        "tg_hdl": 2.5
    }
    with pytest.raises(ValueError):
        calculate("unknown")
    with pytest.raises(ValueError):
        run("kdm", markers=[dict(observation=1, intercept=0, slope=1, residual_sd=1e-250)])
    with pytest.raises(RuntimeError):
        register("bmi", "duplicate", "cdc-adult", "test", "test")(lambda value: {})
    with monkeypatch.context() as patch:
        patch.setitem(MANIFEST["dri.json"], "sha256", "corrupt")
        with pytest.raises(RuntimeError):
            verify_data()
    verify_data()


@pytest.mark.parametrize(
    "slug,last,inputs",
    [
        ("height-for-age", 228, dict(height_cm=165)),
        ("weight-for-age", 120, dict(weight_kg=30)),
        ("bmi-for-age", 228, dict(height_cm=165, weight_kg=60, reference="who-2007")),
    ],
)
def test_who_completed_months(slug, last, inputs):
    result = calculate(slug, sex="female", age_months=last + 0.75, **inputs)
    assert math.isfinite(result["result"]["z_score"])
    with pytest.raises(ValueError):
        calculate(slug, sex="female", age_months=last + 1, **inputs)
