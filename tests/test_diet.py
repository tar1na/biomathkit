import pytest

from biomathkit import calculate
from examples.cases import HEI, HEI_CHILD


@pytest.mark.parametrize(
    "age,g,f",
    [(2, 250, 15), (5.99, 250, 15), (6, 350, 21), (9.99, 350, 21), (10, 400, 25), (40, 400, 25)],
)
def test_age_groups(age, g, f):
    r = calculate(
        "who-diet-adherence",
        age_years=age,
        energy_kcal=2000,
        produce_g=g,
        natural_fiber_g=f,
        free_sugar_g=50,
        saturated_fat_g=20,
        trans_fat_g=0,
    )["result"]
    assert r["meets"] == dict(
        produce=True, fiber=True, free_sugar=False, saturated_fat=True, trans_fat=True
    )
    assert calculate("fruit-vegetable-intake", age_years=age, produce_g=g - 1)["result"]["gap_g"] == 1


@pytest.mark.parametrize(
    "age,sex,pri",
    [
        (0.5, "male", 1.31),
        (1, "female", 1.14),
        (1.5, "male", 1.03),
        (4, "male", 0.86),
        (11, "female", 0.90),
        (11, "male", 0.91),
        (17, "female", 0.83),
        (17, "male", 0.86),
        (18, "male", 0.83),
    ],
)
def test_pri(age, sex, pri):
    assert (
        calculate("protein-requirement", age_years=age, sex=sex, reference_weight_kg=30)["result"][
            "g_per_kg"
        ]
        == pri
    )


def test_caffeine():
    assert calculate("caffeine-exposure", age_years=16, weight_kg=50, doses_mg=[80, 80])["result"][
        "above_daily"
    ]
    assert (
        calculate("caffeine-exposure", age_years=31, weight_kg=70, stage="pregnant", doses_mg=[200])[
            "result"
        ]["daily_reference_mg"]
        == 200
    )
    with pytest.raises(ValueError):
        calculate("caffeine-exposure", age_years=11, weight_kg=40, stage="pregnant", doses_mg=[1])


@pytest.mark.parametrize(
    "name,record", [("healthy-eating-index", HEI), ("healthy-eating-index-toddler", HEI_CHILD)]
)
def test_hei(name, record):
    r = calculate(name, **record)["result"]
    assert len(r["components"]) == 13 and r["score"] == pytest.approx(100)
    low = record | dict(
        saturated_fat_g=25, unsaturated_fat_g=0, added_sugar_g=70, sodium_mg=2200, refined_grains_oz=5
    )
    assert calculate(name, **low)["result"]["score"] == pytest.approx(50)
    for fat, score in [(0, 0), (1, 10)]:
        zero = record | dict(saturated_fat_g=0, unsaturated_fat_g=fat)
        assert calculate(name, **zero)["result"]["components"]["fatty_acids"] == score
    with pytest.raises(ValueError):
        calculate(name, **(record | dict(age_months=11)))
    with pytest.raises(ValueError):
        calculate(name, **(record | dict(fruit_cups=0)))
