"""The same natural-language prompts and check values feed both public guides."""

import json
import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from biomathkit import calculate

ROOT = Path(__file__).parents[1]


def result(name, **inputs):
    return calculate(name, **inputs)["result"]


def test_agent_prompts():
    examples = json.loads((ROOT / "examples/agent-prompts.json").read_bytes())
    readme = (ROOT / "docs/mcp.md").read_text(encoding="utf-8").split("### MCP examples\n", 1)[1]
    assert len(examples) == len({r["prompt"] for r in examples}) == 10
    for r in examples:
        assert r["prompt"] in readme and r["answer"] in readme and r["note"] in readme
        assert not re.search(r"\w+_\w+", r["prompt"])
    lab = result("lab-conversion", analyte="creatinine", value=1.1, unit="mg/dL", target="µmol/L")[
        "observation"
    ]
    portion = result(
        "food-portion", basis="per_100g", weight_g=65, nutrients=dict(energy_kcal=380, fiber_g=10)
    )["amounts"]
    sleep = result("sleep-efficiency", in_bed_minutes=480, asleep_minutes=432)
    caffeine = result("caffeine-exposure", age_years=35, weight_kg=75, doses_mg=[90, 80, 55])
    vitamin = result("nutrient-conversion", conversion="vitamin_d_iu_to_mcg", amount=1000)
    sweat = result(
        "sweat-rate",
        age_years=35,
        before_kg=72.4,
        after_kg=71.8,
        fluid_l=0.6,
        urine_l=0,
        duration_minutes=90,
    )
    change = result(
        "measurement-trend",
        analyte="hematocrit",
        unit="%",
        comparable=True,
        observations=[dict(day="2026-05-01", value=40), dict(day="2026-06-01", value=42)],
    )
    ldl = result(
        "friedewald",
        age_years=45,
        total_cholesterol_mg_dl=200,
        hdl_mg_dl=50,
        fasting_triglycerides_mg_dl=150,
    )
    waist = result("waist-ratios", age_years=35, height_cm=180, weight_kg=78, waist_cm=81)
    with pytest.raises(ValidationError) as error:
        result("bmi", age_years=35, weight_kg=70)
    assert error.value.errors()[0]["loc"] == ("height_cm",)
    assert lab["issue"] is None
    assert [r["answer"] for r in examples] == [
        f"{lab['value']:g} {lab['unit']}",
        f"{portion['energy_kcal']:g} kcal and {portion['fiber_g']:g} g of fiber",
        f"{sleep['efficiency_percent']:g}%",
        f"{caffeine['total_mg']:g} mg, or {caffeine['mg_per_kg']:g} mg/kg",
        f"{vitamin['value']:g} µg",
        f"{sweat['sweat_l_h']:.1f} L/hour",
        f"{change['percentage_points']:+g} percentage points and {change['relative_percent']:+g}% relative",
        f"{ldl['ldl_mg_dl']:g} mg/dL",
        f"{waist['waist_height']:g}",
        "The assistant should ask for height.",
    ]
