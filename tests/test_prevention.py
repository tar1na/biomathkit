"""Public and opt-in contracts, arithmetic controls and adversarial inputs."""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from fastmcp import Client

from biomathkit import REGISTRY, calculate, catalog
from biomathkit.api import create_app
from biomathkit.config import Settings
from biomathkit.mcp import build_mcp
from biomathkit.mcp_catalog import describe, discover
from examples.cases import CASES, SPECIALIST_CASES


def run(slug, **overrides):
    args = (CASES | SPECIALIST_CASES)[slug][0] | overrides
    return calculate(slug, include_specialist=True, **args)["result"]


def test_composition_and_weight():
    r = run("body-composition-change", final_kg=80)
    assert r["fat_share_percent"] is None and r["fat_free_change_kg"] == 4
    r = run(
        "weight-trend",
        observations=[
            dict(day="2025-01-01", value=60),
            dict(day="2025-01-02", value=None),
            dict(day="2025-01-15", value=62),
        ],
    )
    assert r["rolling_means_kg"] == [None, None] and r["kg_per_week"] == 1
    bad = CASES["home-blood-pressure"][0]["days"].copy()
    pair = [dict(systolic_mmhg=190, diastolic_mmhg=95)] * 2
    bad[0] = dict(day="2026-03-01", morning=pair, evening=pair)
    assert run("home-blood-pressure", days=bad)["mean_systolic_mmhg"] == 120
    with pytest.raises(ValueError):
        run("home-blood-pressure", days=bad[::-1])


def test_date_and_duration():
    x = dict(as_of="2024-03-01", clinical_due_date="2024-10-07")
    r = calculate("pregnancy-dates", **x)["result"]
    assert (r["weeks"], r["days_remainder"], r["estimated_conception"]) == (8, 4, "2024-01-15")
    assert run("pregnancy-dates", cycle_days=30)["due_date"] == "2024-10-09"

    def check(field, value, **extra):
        return calculate(
            "verify-answer",
            calculator="pregnancy-dates",
            inputs=x,
            field=field,
            reported_value=value,
            **extra,
        )["result"]

    assert check("due_date", "2024-10-07")["matches"]
    assert check("estimated_conception", "2024-01-14")["reason"] == "date_mismatch"
    assert check("gestational_days", dict(weeks=8, days=4), reported_unit="days")["matches"]
    assert check("gestational_days", 59, reported_unit="days")["reason"] == "numeric_mismatch"
    for field, v in [
        ("weeks", dict(weeks=8, days=4)),
        ("weeks", "2024-10-07"),
        ("due_date", 45),
        ("due_date", "2024-02-31"),
    ]:
        with pytest.raises(ValueError):
            check(field, v)
    with pytest.raises(ValueError):
        calculate("pregnancy-dates", as_of="2024-01-01", last_period="2024-01-03", cycle_days=28)


def test_midnight_and_dst():
    eps = [
        dict(start="2025-01-01T22:00Z", end="2025-01-02T00:00Z", day_type="work"),
        dict(start="2025-01-03T00:00Z", end="2025-01-03T02:00Z", day_type="free"),
    ]
    assert run("sleep-midpoints", episodes=eps)["social_jetlag_hours"] == pytest.approx(2)
    single = calculate(
        "sleep-midpoints",
        timezone="Europe/Tallinn",
        episodes=[dict(start="2025-03-30T01:00+02:00", end="2025-03-30T06:00+03:00", day_type="free")],
    )
    assert single["result"]["midpoints"] == ["2025-03-30T04:00:00+03:00"]
    assert single["result"]["social_jetlag_hours"] is None and not single["quality"]["complete"]
    for zone, intervals in [("Nowhere/Unknown", eps), ("UTC", eps[::-1]), ("UTC", eps * 2)]:
        with pytest.raises(ValueError):
            run("sleep-midpoints", episodes=intervals, timezone=zone)
    assert run("sleep-duration", daily_hours=[None])["mean_hours"] is None
    for years, lo in [(0, 14), (0.5, 12), (1, 11), (3, 10), (6, 9), (13, 8), (18, 7), (61, 7), (65, 7)]:
        assert run("sleep-duration", age_years=years)["minimum_hours"] == lo


def test_incomplete_diaries():
    g = run("nutrient-gaps", records=[{"magnesium_mg": 0, "vitamin_d_mcg": 12}, None])
    assert g["comparisons"][0]["gap"] is None
    a = run("dietary-change", before=[{"fiber_g": 0}])["differences"]["fiber_g"]
    assert a["relative_percent"] is None and a["change"] == 25
    assert run("dietary-change", before=[None])["differences"]["fiber_g"]["change"] is None
    assert run("energy-balance", days=[None])["total_kcal"] is None
    p = run("protein-distribution", weight_kg=50)
    assert p["g_per_kg"] == 0.8 and p["meal_percent"]["lunch"] == 70
    for value in [0, None]:
        r = run(
            "protein-distribution", items=[dict(id="food", source="unknown", meal="a", protein_g=value)]
        )
        assert r["source_percent"] is None and r["total_g"] == value


def test_irregular_schedules():
    s = run("supplement-schedule")
    assert s["days_above_ul"] == s["overlap_days"] == [1] and s["peak_daily"] == 500
    assert run("supplement-schedule", exclude_ids=["B"])["days_above_ul"] == []
    assert run("supplement-schedule", food=[None, 0])["days_above_ul"] == [1]
    s = run("supplement-schedule", products=[dict(id="A", amounts=[None, 0])], nutrient="vitamin_d_mcg")
    assert s["scope"] == "all_sources" and s["mean_daily"] is None
    assert s["daily"][0]["above_ul"] is None and s["daily"][0]["overlap"] is None
    assert run("supplement-schedule", profile="us_canada")["scope"] == "supplements"
    for update in (dict(exclude_ids=["missing"]), dict(food=[42])):
        with pytest.raises(ValueError):
            run("supplement-schedule", **update)


@pytest.mark.parametrize(
    "slug,overrides",
    [
        ("weight-at-bmi", dict(age_years=19)),
        ("pressure-summary", dict(diastolic_mmhg=125)),
        ("sleep-efficiency", dict(asleep_minutes=481)),
        ("rockport-vo2max", dict(mile_seconds=4000)),
        ("rockport-vo2max", dict(age_years=70)),
        ("one-rep-max", dict(repetitions=11)),
        ("sweat-rate", dict(after_kg=85)),
        ("energy-availability", dict(fat_free_mass_kg=0)),
        ("absolute-egfr", dict(indexed_egfr=0)),
        ("adjusted-nutrition-weight", dict(weight_kg=80)),
        ("fena", dict(paired_samples=False)),
        ("acid-base-gaps", dict(albumin_g_dl=None)),
        ("hillier-sodium", dict(glucose_mg_dl=90)),
        ("framingham-hard-chd", dict(diabetes=True)),
        ("framingham-hard-chd", dict(age_years=80)),
        ("framingham-hard-chd", dict(hdl_mg_dl=240)),
        ("cha2ds2-va", dict(confirmed_af=False)),
        ("has-bled", dict(age_years=17)),
        ("pregnancy-dates", dict(cycle_days=None)),
        ("pregnancy-dates", dict(cycle_days=20)),
        ("pregnancy-dates", dict(cycle_days=36)),
        ("pregnancy-dates", dict(clinical_due_date="2024-10-07")),
    ],
)
def test_limits(slug, overrides):
    with pytest.raises(ValueError):
        run(slug, **overrides)


def test_specialist_boundaries():
    r = run("acid-base-gaps", albumin_g_dl=None, reference_albumin_g_dl=None, bicarbonate_mmol_l=24)
    assert r["delta_ratio"] is None and r["corrected_gap_mmol_l"] is None
    assert run("acid-base-gaps", chloride_mmol_l=116)["delta_ratio"] is None
    assert run("framingham-hard-chd", age_years=79, sex="female")["risk_percent"] == pytest.approx(
        13.798374854098024
    )
    assert run("framingham-hard-chd", age_years=74)["risk_percent"] == pytest.approx(22.50964124105938)
    assert run("framingham-hard-chd", systolic_mmhg=120) == run(
        "framingham-hard-chd", systolic_mmhg=120, bp_treatment=False
    )
    assert [run("cha2ds2-va", age_years=v)["score"] for v in [64, 65, 74, 75]] == [3, 4, 4, 5]
    assert run("cha2ds2-vasc", sex="male") == run("cha2ds2-va")
    assert run("has-bled", age_years=64)["score"] == 1


def test_profiles_and_indirect_routes():
    assert set(catalog(include_specialist=True)) - REGISTRY.keys() == SPECIALIST_CASES.keys()
    off = create_app(Settings({}))
    on = create_app(Settings({"BIOMATHKIT_ENABLE_SPECIALIST": "true"}))
    for app, enabled in [(on, True), (off, False)]:
        with TestClient(app, base_url="http://localhost") as http:
            visible = {m["id"] for m in http.get("/v2/calculators").json()}
            assert visible == catalog(include_specialist=enabled).keys()
            for slug, (inputs, key, target, tol) in SPECIALIST_CASES.items():
                url = "/v2/calculate/" + slug
                assert (url in app.openapi()["paths"]) == enabled
                assert http.get("/v2/calculators/" + slug).status_code == (200 if enabled else 404)
                res = http.post(url, json=inputs)
                assert res.status_code == (200 if enabled else 404)
                claim = dict(
                    calculator=slug, inputs=inputs, field=key, reported_value=target, decimals=8
                )
                replay = http.post("/v2/calculate/verify-answer", json=claim)
                assert replay.status_code == (200 if enabled else 422)
                if enabled:
                    assert res.json()["result"][key] == pytest.approx(target, abs=max(tol, 1e-10))
                else:
                    with pytest.raises(ValueError):
                        calculate(slug, **inputs)
            inputs = SPECIALIST_CASES["fena"][0]
            batch = http.post(
                "/v2/batch",
                json=[
                    dict(calculator="fena", inputs=inputs),
                    dict(calculator="fena", inputs=inputs | dict(include_specialist=True)),
                ],
            ).json()
            assert ("result" in batch[0]) == enabled and "error" in batch[1]
            assert (
                http.post(
                    "/v2/calculate/verify-answer",
                    json=dict(
                        calculator="fena",
                        inputs=inputs | dict(include_specialist=True),
                        field="fena_percent",
                        reported_value=1,
                    ),
                ).status_code
                == 422
            )


def test_specialist_mcp():
    async def verify():
        for mode in ("grouped", "compact", "full", "search"):
            async with Client(build_mcp(mode, include_specialist=True)) as c:
                tools = {t.name: t for t in await c.list_tools()}
                for slug, (args, *_) in SPECIALIST_CASES.items():
                    route = describe(catalog(include_specialist=True)[slug], mode, include_schema=False)
                    assert route["tool"] in tools
                    r = await c.call_tool(route["tool"], dict(**route["selectors"], inputs=args))
                    assert r.structured_content == calculate(slug, include_specialist=True, **args)
        async with Client(build_mcp("compact")) as c:
            for query, expected in [
                ("FENa", "specialist_disabled"),
                ("unknown xyz", "unsupported"),
                ("Framingham", "ambiguous"),
                ("BMI", "matched"),
                ("albumin corrected anion gap", "specialist_disabled"),
            ]:
                r = await c.call_tool("find_calculator", dict(query=query))
                assert r.structured_content["status"] == expected
            missing_cycle = await c.call_tool(
                "find_calculator",
                dict(query="pregnancy-dates", provided_fields=["as_of", "last_period"]),
            )
            assert missing_cycle.structured_content["missing_fields"] == ["cycle_days"]
            m = await c.call_tool("find_calculator", dict(query="bmi", provided_fields=["weight_kg"]))
            assert (
                m.structured_content["status"] == "missing_information"
                and "height_cm" in m.structured_content["missing_fields"]
            )
            r = await c.call_tool(
                "calculate",
                dict(calculator="fena", inputs=SPECIALIST_CASES["fena"][0]),
                raise_on_error=False,
            )
            assert r.is_error
            r = await c.call_tool(
                "verify_answer",
                dict(
                    inputs=dict(
                        calculator="fena",
                        inputs=SPECIALIST_CASES["fena"][0],
                        reported_value=1,
                        field="fena_percent",
                    )
                ),
                raise_on_error=False,
            )
            assert r.is_error

    asyncio.run(verify())


def test_specialist_cli():
    cli = str(Path(sys.executable).with_name("biomathkit"))
    for slug, (inputs, *_) in SPECIALIST_CASES.items():
        cmd = [cli, "calculate", "--include-specialist", slug, "--stdin"]
        payload = subprocess.check_output(cmd, input=json.dumps(inputs).encode())
        assert json.loads(payload) == calculate(slug, include_specialist=True, **inputs)


def test_exact_discovery():
    for enabled in (False, True):
        for slug in catalog(include_specialist=enabled):
            state, matches = discover(slug, None, 1, include_specialist=enabled)
            assert state == "matched" and matches[0].slug == slug, slug
    assert discover("healthy eating index", None, 2)[0] == "ambiguous"
    assert discover("adjusted body weight", None, 2, include_specialist=True)[0] == "ambiguous"
