"""Conservation, boundary checks and worked examples independent of transport code."""

import pytest

from biomathkit import calculate


def run(name, **args):
    return calculate(name, **args)["result"]


def item(i, grams=100, **values):
    return dict(id=str(i), weight_g=grams, basis="per_100g", nutrients=values)


def test_portion_mass_balance():
    for grams, kcal in [(75, 222), (150, 444), (250, 740)]:
        assert (
            run("food-portion", basis="per_100g", weight_g=grams, nutrients={"energy_kcal": 296})[
                "amounts"
            ]["energy_kcal"]
            == kcal
        )
    parts = [item(i, 40, energy_kcal=304, protein_g=8.61) for i in range(5)]
    x = run("meal-nutrients", items=parts)
    assert x["amounts"]["energy_kcal"] == 608
    assert x["amounts"]["protein_g"] == pytest.approx(17.22)
    with pytest.raises(ValueError):
        run("meal-nutrients", items=parts * 2)


def test_unknown():
    a = item("first", 150, iron_mg=0, protein_g=4)
    b = item("second", 50, iron_mg=None, fiber_g=2) | dict(estimated=True)
    y = calculate("meal-nutrients", items=[a, b], keys=["iron_mg", "vitamin_d_mcg"])
    assert y["result"]["amounts"] == {"iron_mg": None, "vitamin_d_mcg": None}
    assert y["result"]["known"] == {"iron_mg": 0, "vitamin_d_mcg": None}
    assert y["quality"]["estimated_inputs"] == ["second"]
    assert run("nutrient-coverage", items=[a, b])["coverage"]["iron_mg"] == 0.75
    with pytest.raises(ValueError):
        run("meal-nutrients", items=[item(1, vitamin_d_mg=1)])


def test_recipe():
    a = item(1, 200, vitamin_c_mg=40, fiber_g=3) | dict(
        preparation="raw", retention={"vitamin_c_mg": 0.75}
    )
    b = item(2, 100, vitamin_c_mg=0, fiber_g=0) | dict(preparation="as_served")
    r = run("recipe-nutrients", items=[a, b], cooked_g=250, servings=4)
    assert r["per_100g"] == {"vitamin_c_mg": 24, "fiber_g": None}
    assert r["per_serving"]["vitamin_c_mg"] == 15
    with pytest.raises(ValueError):
        run("recipe-nutrients", items=[a | dict(preparation="as_served")], cooked_g=120, servings=2)
    with pytest.raises(ValueError):
        run("nutrient-retention", nutrients={"iron_mg": 1}, retention={"zinc_mg": 1})


def test_label():
    x = run(
        "food-label-energy",
        available_carbohydrate_g=10,
        fat_g=4,
        protein_g=12,
        polyols_g=5,
        erythritol_g=10,
        fiber_g=5,
        alcohol_g=1,
        organic_acids_g=2,
        salatrims_g=3,
    )
    assert x["kcal"] == 177
    assert x["kj"] == 742
    assert run("nutrient-conversion", conversion="salt_to_sodium", amount=1) == dict(
        value=400, unit="mg"
    )
    assert run("salt-sodium", unit="salt_g", value=1)["sodium_mg"] == pytest.approx(393.395, abs=0.01)


def test_swap():
    a = item(1, 200, energy_kcal=150, protein_g=5)
    b = item(2, 50, energy_kcal=100, protein_g=10, fiber_g=3)
    diff = run("food-substitution", original=a, alternative=b, comparison="equal_energy")
    assert diff["alternative_g"] == 300
    assert diff["changes"] == {"energy_kcal": 0, "protein_g": 20, "fiber_g": None}
    for mode, value in [("equal_weight", 200), ("as_supplied", 50)]:
        assert (
            run("food-substitution", original=a, alternative=b, comparison=mode)["alternative_g"]
            == value
        )


def test_daily_limits():
    person = dict(age_years=25, sex="female", nutrient="magnesium_mg")
    y = run("nutrient-adequacy", **person, daily=[200, 400])
    assert y["mean"] == 300 and y["targets"] == {"EAR": 255, "RDA": 310}
    assert run("nutrient-adequacy", **person, profile="efsa", daily=[200])["targets"] == {"AI": 300}
    y = run("supplement-exposure", **person, food=300, fortified=40, supplements=[150, 200])
    assert y["total"] == 690 and y["compared"] == 350 and not y["above_ul"]
    y = run("supplement-exposure", **person, profile="efsa", food=300, fortified=40, supplements=[250])
    assert y["compared"] == 290 and y["above_ul"]
    assert (
        run(
            "supplement-exposure",
            age_years=35,
            sex="male",
            nutrient="vitamin_b12_mcg",
            food=1,
            fortified=0,
            supplements=[],
        )["above_ul"]
        is None
    )
    assert run(
        "supplement-exposure",
        age_years=35,
        sex="male",
        nutrient="folic_acid_mcg",
        food=0,
        fortified=200,
        supplements=[880],
    )["above_ul"]
    with pytest.raises(ValueError):
        run(
            "supplement-exposure",
            **(person | dict(nutrient="folate_dfe_mcg")),
            food=200,
            fortified=200,
            supplements=[500],
        )
    with pytest.raises(ValueError):
        run("nutrient-adequacy", **(person | dict(age_years=12)), profile="efsa", daily=[300])


def test_units_and_equivalents():
    assert run("portion-conversion", quantity=200, unit="ml", density_g_ml=1.1, serving_g=110)[
        "servings"
    ] == pytest.approx(2)
    with pytest.raises(ValueError):
        run("portion-conversion", quantity=50, unit="ml")
    with pytest.raises(ValueError):
        run(
            "food-substitution",
            original=item(1, protein_g=30),
            alternative=item(2, energy_kcal=5),
            comparison="equal_energy",
        )
    assert run(
        "nutrient-adequacy",
        sex="female",
        age_years=25,
        nutrient="vitamin_d_mcg",
        profile="efsa",
        daily=[15],
    )["percent_of_reference"] == {"AI": 100}
    with pytest.raises(ValueError):
        run("nutrient-adequacy", sex="female", age_months=3, nutrient="fiber_g", daily=[0])
    assert run("meal-nutrients", items=[item(1, epa_mg=20, dha_mg=30)])["combined"] == {"epa_dha_mg": 50}
    assert run("meal-nutrients", items=[item(1, epa_mg=20)])["combined"] == {"epa_dha_mg": None}
    for c, amount, value in [
        ("sodium_to_salt", 1000, 2.5),
        ("folic_acid_with_food_to_dfe", 60, 100),
        ("folic_acid_fasting_to_dfe", 60, 120),
        ("tryptophan_to_ne", 120, 2),
        ("food_beta_carotene_to_rae", 120, 10),
        ("vitamin_d_mcg_to_iu", 20, 800),
    ]:
        assert run("nutrient-conversion", conversion=c, amount=amount)["value"] == pytest.approx(value)


def test_retention_reference():
    from biomathkit.core import table
    from biomathkit.quantities import NUTRIENTS

    records = table("retention")
    assert len(records) == 270 and sum(len(r["factors"]) for r in records.values()) == 6994
    for row in records.values():
        assert row["factors"].keys() <= NUTRIENTS.keys()
        assert all(0 <= v <= 1 for v in row["factors"].values())
    args = dict(nutrients={"vitamin_c_mg": 20, "protein_g": 7}, retention_code="0001")
    out = calculate("nutrient-retention", **args)
    assert out["result"]["amounts"] == {"vitamin_c_mg": 13, "protein_g": None}
    assert list(out["evidence"]["datasets"]) == ["retention.json"]
    for change in (
        {"retention_code": "9999"},
        {"retention": {"vitamin_c_mg": 0.2}},
        {"retention_code": None},
    ):
        with pytest.raises(ValueError):
            calculate("nutrient-retention", **(args | change))


def test_copper_units_and_references():
    from biomathkit import NUTRIENTS, REGISTRY
    from biomathkit.calculators.assessment import ROWS
    from biomathkit.core import dataset_info

    assert ROWS.keys() <= NUTRIENTS.keys()
    for entry in dataset_info().values():
        assert entry["edition"] and set(entry["calculators"]) <= REGISTRY.keys()
    sample = dict(nutrient="copper_mcg", age_years=25, sex="female", daily=[900])
    r = calculate("nutrient-adequacy", **sample)
    assert r["result"]["targets"]["RDA"] == 900
    assert list(r["evidence"]["datasets"]) == ["dri.json"]
    assert (
        calculate("meal-energy", fat_g=1, available_carbohydrate_g=2, protein_g=3)["evidence"][
            "datasets"
        ]
        == {}
    )
