from math import isclose
from typing import Literal

from ..core import Age, Contract, Data, Nonnegative, Percent, Positive, Sex, require, table
from ..registry import register


class LifeStage(Age):
    sex: Sex
    stage: Literal["standard", "pregnant", "lactating"] = "standard"

    def group(self) -> str:
        age = self.months / 12
        if self.stage != "standard":
            require(14 <= age < 51 and self.sex == "female", "Unsupported life stage")
            key = self.stage + str(14 if age < 19 else 19 if age < 31 else 31)
        elif age < 1:
            key = "infant0" if self.months < 7 else "infant7"
        elif age < 9:
            key = "child1" if age < 4 else "child4"
        else:
            key = self.sex + str(max(i for i in (9, 14, 19, 31, 51, 71) if i <= age))
        return key


class Dietary(LifeStage):
    energy_kcal: Positive | None = None


@register(
    "dietary-reference",
    "dri-tables",
    "dri-tables atwater who-fats-2023",
    "Select by completed age, sex and life stage. AMDR in percent of energy.",
    "Requires a local dri.json for US/Canada reference values. Optional energy_kcal yields gram ranges from age one and separate WHO fat limits from age two. ND omitted. Check nutrient forms and UL exceptions.",
    ages=(0, 125),
    group=str,
    values=dict[str, dict[str, float]],
    version="1.1.0",
    amdr_percent=dict[str, list[float]],
    amdr_grams_day=dict[str, list[float]] | None,
    who_fat_limits_grams_day=dict[str, float] | None,
)
def dietary(x: Dietary) -> Data:
    age = x.months / 12
    key = x.group()
    amdr: dict[str, list[float]] = {}
    if age >= 1:
        amdr = dict(
            carbohydrate=[45, 65],
            fat=[30, 40] if age < 4 else [25, 35] if age < 19 else [20, 35],
            protein=[5, 20] if age < 4 else [10, 30] if age < 19 else [10, 35],
            linoleic_acid=[5, 10],
            alpha_linolenic_acid=[0.6, 1.2],
        )
    grams = None
    limits = None
    if x.energy_kcal is not None:
        require(age >= 1, "AMDRs start at one year")
        grams = {
            nutrient: [_grams(x.energy_kcal, bound, nutrient) for bound in bounds]
            for nutrient, bounds in amdr.items()
        }
        if age >= 2:
            limits = {
                "saturated_fat": _grams(x.energy_kcal, 10, "fat"),
                "trans_fat": _grams(x.energy_kcal, 1, "fat"),
            }
    return dict(
        group=key,
        values=table("dri")[key],
        amdr_percent=amdr,
        amdr_grams_day=grams,
        who_fat_limits_grams_day=limits,
    )


def _grams(energy: float, percentage: float, nutrient: str) -> float:
    kcal_per_gram = 4 if nutrient in ("carbohydrate", "protein") else 9
    return energy * percentage / (100 * kcal_per_gram)


class Macros(Contract):
    energy_kcal: Positive
    carbohydrate_percent: Percent
    protein_percent: Percent
    fat_percent: Percent


@register(
    "macronutrients",
    "general-atwater",
    "atwater",
    "Grams = kcal × fraction / energy per gram (4, 4, 9).",
    "Caller-selected split. Excludes alcohol, polyols and special fiber factors.",
    ages=(0, 125),
    carbohydrate_g=float,
    protein_g=float,
    fat_g=float,
)
def macros(x: Macros) -> Data:
    require(
        isclose(x.carbohydrate_percent + x.protein_percent + x.fat_percent, 100, abs_tol=1e-8),
        "Percentages must total 100",
    )
    return dict(
        carbohydrate_g=_grams(x.energy_kcal, x.carbohydrate_percent, "carbohydrate"),
        protein_g=_grams(x.energy_kcal, x.protein_percent, "protein"),
        fat_g=_grams(x.energy_kcal, x.fat_percent, "fat"),
    )


class Meal(Contract):
    available_carbohydrate_g: Nonnegative
    protein_g: Nonnegative
    fat_g: Nonnegative


@register(
    "meal-energy",
    "general-atwater",
    "atwater",
    "4 × available carbohydrate + 4 × protein + 9 × fat",
    "Excludes alcohol, polyols and special fiber factors.",
    ages=(0, 125),
    energy_kcal=float,
)
def meal(x: Meal) -> Data:
    return dict(energy_kcal=4 * (x.available_carbohydrate_g + x.protein_g) + 9 * x.fat_g)


class Sugar(Contract):
    energy_kcal: Positive


@register(
    "free-sugars",
    "who-free-sugars",
    "who-sugars-2015 atwater",
    "Daily energy × 0.10 or 0.05 divided by 4 kcal/g.",
    "Thresholds for free sugars. The lower threshold is conditional.",
    ages=(0, 125),
    ten_percent_g=float,
    five_percent_g=float,
)
def sugars(x: Sugar) -> Data:
    return dict(ten_percent_g=x.energy_kcal / 40, five_percent_g=x.energy_kcal / 80)


class WaterReference(Age):
    sex: Sex
    stage: Literal["standard", "pregnant", "lactating"]


@register(
    "efsa-water",
    "efsa-total-water-2010",
    "efsa-water-2010 nnr-water-2023 zhou-water",
    "Select the EFSA adequate intake of total water by age, sex and life stage.",
    "Population reference for moderate temperature and activity (PAL 1.6). Includes food moisture and all beverages. This lookup cannot estimate individual fluid needs, sweat replacement or fluid restrictions.",
    ages=(2, 125),
    kind="reference_lookup",
    aliases=("EFSA total water", "daily water intake", "water adequate intake"),
    units={"total_water_ml_day": "mL/day"},
    total_water_ml_day=int,
)
def water_reference(x: WaterReference) -> Data:
    months = x.months
    require(months >= 24, "Single-value references start at age two")
    notes = ["Total water includes food moisture and all drinks. This is a population reference."]
    if x.stage != "standard":
        require(x.sex == "female" and 18 * 12 <= months < 51 * 12, "Unsupported life stage")
        amount = 2300 if x.stage == "pregnant" else 2700
        notes.append("The life-stage increment is a theoretical allowance.")
    elif months < 48:
        amount = 1300
    elif months < 108:
        amount = 1600
    elif months < 168:
        amount = 2100 if x.sex == "male" else 1900
    else:
        amount = 2500 if x.sex == "male" else 2000
    return dict(total_water_ml_day=amount, _notes=notes)
