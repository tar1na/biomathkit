"""RC2 reference calculations and boundary conditions."""

from decimal import Decimal
from math import nextafter

import pytest
from fastapi.testclient import TestClient

from biomathkit import calculate
from biomathkit.api import create_app
from biomathkit.config import Settings


def panel(tg=None, method=None, **changes):
    default = {
        "total_cholesterol_mg_dl": 200,
        "hdl_mg_dl": 50,
        "triglycerides_mg_dl": tg,
        "equation": method,
    }
    return calculate("lipid-panel", **(default | changes))["result"]


def test_independent_non_hdl():
    assert panel() == dict(
        non_hdl_mg_dl=150,
        ldl_mg_dl=None,
        vldl_mg_dl=None,
        equation=None,
        martin_factor=None,
        ratios={"tc_hdl": 4},
    )
    assert panel(1200)["non_hdl_mg_dl"] == 150
    assert panel(1200)["ldl_mg_dl"] is None
    assert (
        calculate("lipid-ratios", total_cholesterol_mg_dl=200, hdl_mg_dl=50)["result"]["non_hdl_mg_dl"]
        == 150
    )
    with pytest.raises(ValueError):
        panel(total_cholesterol_mg_dl=49)


@pytest.mark.parametrize(
    "tc,hdl,tg", [(200, 50, 150), (250, 40, 300), (300, 40, 800), (200, 50, 400), (115, 40, 50)]
)
def test_sampson(tc, hdl, tg):
    # Independent high-precision implementation of the NIH equation in NCHS Report 220.
    t, h, g = map(Decimal, (tc, hdl, tg))
    vldl = g * (1 / Decimal("8.56") + (t - h) / 2140 - g / 16100)
    expected = 1000 * t / 948 - 1000 * h / 971 - vldl - Decimal("9.44")
    result = panel(tg, "sampson", total_cholesterol_mg_dl=tc, hdl_mg_dl=hdl, fasting=tg >= 400)
    assert result["ldl_mg_dl"] == pytest.approx(float(expected), abs=1e-10)
    assert result["vldl_mg_dl"] == pytest.approx(float(vldl), abs=1e-10)
    assert result["martin_factor"] is None


def test_friedewald_shared_service():
    panel_result = panel(150, "friedewald", fasting=True)
    ref = calculate(
        "friedewald",
        age_years=36,
        hdl_mg_dl=50,
        total_cholesterol_mg_dl=200,
        fasting_triglycerides_mg_dl=150,
    )["result"]
    assert {k: panel_result[k] for k in ref} == ref
    assert panel_result["ratios"] == {"tc_hdl": 4, "tg_hdl": 3, "ldl_hdl": 2.4}


@pytest.mark.parametrize(
    "equation,tg,fasting",
    [
        ("sampson", 800.01, True),
        ("sampson", 400, False),
        ("martin-hopkins", 400, True),
        ("martin-hopkins", 6.99, True),
        ("sampson", None, True),
        ("friedewald", 400, True),
        ("friedewald", 150, False),
        ("unknown", 200, True),
    ],
)
def test_ldl_limits(equation, tg, fasting):
    with pytest.raises(ValueError):
        panel(tg, equation, fasting=fasting)


@pytest.mark.parametrize("equation", ["martin-hopkins", "sampson", "friedewald"])
def test_negative_estimates(equation):
    with pytest.raises(ValueError):
        panel(300, equation, total_cholesterol_mg_dl=60, fasting=True)


def test_martin_table():
    # Cross-check column-wise transcription of the published 2013 strata.
    # Last TG stratum (>=400) intentionally excluded from the standard method.
    starts = [
        7,
        50,
        57,
        62,
        67,
        72,
        76,
        80,
        84,
        88,
        93,
        97,
        101,
        106,
        111,
        116,
        121,
        127,
        133,
        139,
        147,
        155,
        164,
        174,
        186,
        202,
        221,
        248,
        293,
    ]
    columns = {
        99: "35 40 43 45 47 48 49 50 51 52 53 54 55 56 57 58 60 61 62 63 65 67 68 70 73 76 80 85 95",
        100: "34 39 41 43 44 46 46 48 48 49 50 51 52 53 54 55 55 57 58 59 60 62 63 65 67 69 72 76 83",
        130: "33 37 40 41 43 44 45 46 46 47 48 48 50 50 51 52 53 53 54 56 57 58 59 60 62 64 66 70 75",
        160: "33 36 39 40 42 42 43 44 45 46 47 47 47 48 49 50 50 51 52 53 54 54 55 57 58 60 62 65 70",
        190: "32 36 38 39 41 42 43 43 44 44 45 45 46 46 47 48 48 49 50 50 51 52 53 54 55 56 59 61 65",
        220: "31 34 36 39 39 41 42 42 43 43 44 43 45 45 45 46 46 47 47 48 48 49 50 51 52 53 54 56 59",
    }
    for n, raw in columns.items():
        for lo, hi, expected in zip(starts, [*starts[1:], 400], raw.split(), strict=True):
            for tg in (lo, nextafter(hi, 0)):
                result = panel(tg, "martin-hopkins", total_cholesterol_mg_dl=n + 50)
                assert result["martin_factor"] == int(expected) / 10
                assert result["ldl_mg_dl"] == pytest.approx(n - tg * 10 / int(expected))
    assert (
        panel(300, "martin-hopkins", total_cholesterol_mg_dl=250, hdl_mg_dl=40)["martin_factor"] == 6.5
    )


@pytest.mark.parametrize(
    "age,waist,weight,category,why",
    [
        (4, 50, None, None, "under_five"),
        (5, 39.999, None, None, "below_reference_range"),
        (5, 40, None, "healthy", None),
        (11, 49.999, None, "healthy", None),
        (16, 50, None, "increased", None),
        (17, 59.999, None, "increased", None),
        (17, 60, None, "high", None),
        (18, 60, None, None, "adult_weight_required"),
        (18, 60, 35, None, "outside_adult_bmi_range"),
        (40, 50, 34.99, "increased", None),
        (None, 50, None, None, "age_required"),
    ],
)
def test_nice(age, waist, weight, category, why):
    r = calculate("waist-ratios", age_years=age, waist_cm=waist, height_cm=100, weight_kg=weight)[
        "result"
    ]
    assert r["central_adiposity"] == category and r["unclassified_reason"] == why
    assert r["waist_height"] == waist / 100


def test_hip_only():
    assert (
        calculate("waist-ratios", waist_cm=85, hip_cm=100)["result"]["unclassified_reason"]
        == "height_required"
    )


@pytest.mark.parametrize(
    "pal,label",
    [
        (1.4, "sedentary_or_light"),
        (1.6999, "sedentary_or_light"),
        (1.7, "active_or_moderate"),
        (2, "vigorous"),
        (2.4, "vigorous"),
    ],
)
def test_fao(pal, label):
    r = calculate("tdee", age_years=32, bmr_kcal_day=1500, pal=pal)["result"]
    assert r["activity"] == label and r["tdee_kcal_day"] == 1500 * pal


def test_dri_discovery():
    with TestClient(
        create_app(Settings({"BIOMATHKIT_API_KEYS": "a" * 64})), base_url="http://localhost"
    ) as api:
        res = api.get("/v2/activity-levels")
        assert res.status_code == 200
        d = res.json()
        assert d["fao"]["bands"][-1]["upper_inclusive"]
        assert d["fao"]["bands"][-1]["upper"] == 2.4
        assert api.post("/v2/calculate/tdee", json={}).status_code == 401
    for group, (lo, hi, limits) in zip(
        d["dri"]["age_groups"],
        [
            (3, 9, [1, 1.31, 1.44, 1.59, 2.50]),
            (9, 14, [1, 1.44, 1.59, 1.77, 2.50]),
            (14, 19, [1, 1.56, 1.73, 1.92, 2.50]),
            (19, 125, [1, 1.53, 1.68, 1.85, 2.50]),
        ],
        strict=True,
    ):
        assert group["min_age_years"] == lo and group["max_age_years_exclusive"] == hi
        for i, b in enumerate(group["bands"]):
            assert (b["lower_inclusive"], b["upper"]) == (limits[i], limits[i + 1])
            assert not b["upper_inclusive"]
            args = dict(age_years=lo, height_cm=150, weight_kg=50, sex="female")
            for pal in (limits[i], nextafter(limits[i + 1], 0)):
                assert calculate("energy-requirement", **args, pal=pal) == calculate(
                    "energy-requirement", **args, activity=b["category"]
                )


def test_invalid_activity_inputs():
    for pal in (1.39, 2.41):
        with pytest.raises(ValueError):
            calculate("tdee", age_years=25, bmr_kcal_day=1650, pal=pal)
    with pytest.raises(ValueError):
        calculate("tdee", age_years=15, bmr_kcal_day=1650, pal=1.5)
    for args in [
        dict(age_years=2, pal=1.2),
        dict(age_years=25, pal=1.6, activity="active"),
        dict(age_years=20, pal=2.5),
    ]:
        with pytest.raises(ValueError):
            calculate("energy-requirement", height_cm=120, weight_kg=35, sex="male", **args)


@pytest.mark.parametrize(
    "age,fat,protein",
    [
        (1, [30, 40], [5, 20]),
        (2, [30, 40], [5, 20]),
        (4, [25, 35], [10, 30]),
        (18, [25, 35], [10, 30]),
        (19, [20, 35], [10, 35]),
    ],
)
def test_nutrition(age, fat, protein):
    r = calculate("dietary-reference", age_years=age, sex="male", energy_kcal=2000)["result"]
    assert r["amdr_grams_day"]["carbohydrate"] == [225, 325]
    assert r["amdr_grams_day"]["fat"] == pytest.approx([20 * x / 9 for x in fat])
    assert r["amdr_grams_day"]["protein"] == [5 * x for x in protein]
    assert r["amdr_grams_day"]["alpha_linolenic_acid"] == pytest.approx([12 / 9, 24 / 9])
    if age < 2:
        assert r["who_fat_limits_grams_day"] is None
    else:
        assert r["who_fat_limits_grams_day"] == pytest.approx(
            dict(saturated_fat=200 / 9, trans_fat=20 / 9)
        )
    with pytest.raises(ValueError):
        calculate("dietary-reference", age_months=11, sex="female", energy_kcal=800)


def test_intensity_methods():
    zones = [dict(lower_percent=50, upper_percent=70), dict(lower_percent=70, upper_percent=85)]
    args = dict(age_years=40, measured_max_bpm=190, zones=zones)
    result = calculate("target-heart-rate", **args, resting_bpm=60)["result"]
    assert result["target_bpm"] is None and result["reserve_bpm"] == 130
    assert result["maximum_source"] == "measured" and result["predicted_max_bpm"] == 180
    assert result["zones"][0]["lower_bpm"] == 125 and result["zones"][1]["lower_bpm"] == 151
    absolute = calculate("target-heart-rate", **args, basis="maximum", intensity_percent=50)["result"]
    assert absolute["target_bpm"] == 95 and absolute["reserve_bpm"] is None
    assert absolute["zones"][1]["upper_bpm"] == 161.5
    assert (
        calculate("target-heart-rate", age_years=40, basis="maximum", intensity_percent=50)["result"][
            "target_bpm"
        ]
        == 90
    )


@pytest.mark.parametrize(
    "args",
    [
        dict(resting_bpm=65),
        dict(intensity_percent=80),
        dict(intensity_percent=10, resting_bpm=100, measured_max_bpm=98),
        dict(resting_bpm=50, zones=[dict(lower_percent=70, upper_percent=69)]),
        dict(
            resting_bpm=55,
            zones=[dict(lower_percent=50, upper_percent=80), dict(lower_percent=79, upper_percent=90)],
        ),
    ],
)
def test_invalid_zone(args):
    with pytest.raises(ValueError):
        calculate("target-heart-rate", age_years=34, **args)
