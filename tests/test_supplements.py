import pytest

from biomathkit import calculate
from examples.cases import CASES


@pytest.mark.parametrize(
    "form,mass,metal,charge",
    [
        ("sodium_chloride", 58.44, 22.99, 1),
        ("potassium_chloride", 74.548, 39.098, 1),
        ("magnesium_oxide", 40.304, 24.305, 2),
        ("calcium_carbonate", 100.086, 40.078, 2),
        ("ferrous_sulfate_anhydrous", 151.901, 55.845, 2),
        ("ferrous_sulfate_heptahydrate", 278.006, 55.845, 2),
    ],
)
def test_minerals(form, mass, metal, charge):
    for key, amount in dict(
        compound_mg=mass, elemental_mg=metal, elemental_mmol=1, elemental_meq=charge
    ).items():
        r = calculate("mineral-equivalents", form=form, basis=key, amount=amount)["result"]
        assert r["elemental_mg"] == pytest.approx(metal)
        assert r["compound_mg"] == pytest.approx(mass)


def test_intake():
    args = CASES["daily-intake"][0]
    assert calculate("daily-intake", **args)["result"]["mg_day"] == 320
    a, b = args["sources"]
    r = calculate("daily-intake", **(args | dict(sources=[a, b | dict(amount=None)])))
    assert (
        not r["quality"]["complete"]
        and r["result"]["known_mg_day"] == 200
        and r["result"]["mg_kg_day"] is None
    )
    with pytest.raises(ValueError):
        calculate("daily-intake", **(args | dict(sources=[a, a])))


def test_forms():
    for k, v, expected in [
        ("natural_vitamin_e_iu_to_mg", 100, 67),
        ("synthetic_vitamin_e_iu_to_mg", 100, 45),
        ("retinol_iu_to_rae", 100, 30),
        ("food_beta_carotene_iu_to_rae", 100, 5),
        ("food_alpha_carotene_iu_to_rae", 100, 2.5),
        ("beta_carotene_to_re", 600, 100),
        ("other_provitamin_a_carotenoids_to_re", 120, 10),
        ("kcal_to_mj", 1000, 4.184),
        ("kj_to_kcal", 4184, 1000),
    ]:
        assert calculate("nutrient-conversion", conversion=k, amount=v)["result"][
            "value"
        ] == pytest.approx(expected)
