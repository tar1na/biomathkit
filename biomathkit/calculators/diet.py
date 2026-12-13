"""Dietary indicators using measured totals and published food-pattern equivalents."""

from math import fsum
from typing import Annotated, Literal

from pydantic import Field

from ..core import Adult, Age, Contract, Data, Nonnegative, Positive, Sex, Weight, require
from ..registry import register

GUIDE = "guideline_comparison"


class Protein(Age):
    sex: Sex
    reference_weight_kg: Weight
    stage: Literal[
        "standard", "trimester_1", "trimester_2", "trimester_3", "lactating_0_6", "lactating_after_6"
    ] = "standard"


@register(
    "protein-requirement",
    "efsa-pri",
    "efsa-protein",
    "Population reference intake = reference kg × age and sex coefficient + stage increment in g/day.",
    "From six months. Select the most recent completed age knot. Use reference body weight, pre-pregnancy for pregnancy. Healthy populations only.",
    ages=(0.5, 125),
    kind=GUIDE,
    g_day=float,
    g_per_kg=float,
    increment_g=float,
)
def protein(x: Protein) -> Data:
    m = x.months
    require(m >= 6, "From six months")
    require(
        x.stage == "standard" or (x.sex == "female" and 18 <= m / 12 < 51), "Unsupported reference stage"
    )
    if m < 24:
        rate = (1.31, 1.14, 1.03)[int(m // 6) - 1]
    elif m < 132:
        rate = (0.97, 0.90, 0.86, 0.85, 0.89, 0.91, 0.92, 0.92, 0.91)[int(m // 12) - 2]
    elif m < 216:
        rate = {
            "male": (0.91, 0.90, 0.90, 0.89, 0.88, 0.87, 0.86),
            "female": (0.90, 0.89, 0.88, 0.87, 0.85, 0.84, 0.83),
        }[x.sex][int(m // 12) - 11]
    else:
        rate = 0.83
    extra = {
        "standard": 0,
        "trimester_1": 1,
        "trimester_2": 9,
        "trimester_3": 28,
        "lactating_0_6": 19,
        "lactating_after_6": 13,
    }[x.stage]
    return dict(g_day=x.reference_weight_kg * rate + extra, g_per_kg=rate, increment_g=extra)


class Fiber(Age):
    energy_kcal: Positive
    natural_fiber_g: Nonnegative


@register(
    "fiber-density",
    "nnr-2023",
    "nnr-fibre",
    "Natural fiber in g divided by MJ of dietary energy.",
    "NNR planning guidance from age two. The child range is not a safety ceiling.",
    ages=(2, 125),
    kind=GUIDE,
    g_per_mj=float,
    reference_min_g_mj=float,
    reference_high_g_mj=float | None,
)
def fiber(x: Fiber) -> Data:
    require(x.months >= 24, "From age two")
    child = x.months < 216
    return dict(
        g_per_mj=x.natural_fiber_g / (x.energy_kcal * 0.004184),
        reference_min_g_mj=2 if child else 3,
        reference_high_g_mj=3 if child else None,
    )


class Glycemic(Contract):
    gi: Annotated[float, Field(ge=0, le=250)]
    available_carbohydrate_g: Nonnegative


@register(
    "glycemic-load",
    "glucose-scale",
    "glycemic-load",
    "GL = GI × available carbohydrate grams in the portion / 100.",
    "Supply a measured GI on the glucose = 100 scale for the same preparation. No personalized glucose prediction.",
    ages=(0, 125),
    kind="arithmetic",
    glycemic_load=float,
)
def gl(x: Glycemic) -> Data:
    return dict(glycemic_load=x.gi * x.available_carbohydrate_g / 100)


class Produce(Age):
    produce_g: Nonnegative


def who_targets(months: float) -> tuple[int, int]:
    require(months >= 24, "From age two")
    return (250, 15) if months < 72 else (350, 21) if months < 120 else (400, 25)


@register(
    "fruit-vegetable-intake",
    "who-2023",
    "who-carb",
    "Compare daily fruit and vegetable grams to the WHO age-specific minimum.",
    "Exclude starchy roots and juice. Record edible amounts.",
    ages=(2, 125),
    kind=GUIDE,
    minimum_g=float,
    gap_g=float,
)
def produce(x: Produce) -> Data:
    target, _ = who_targets(x.months)
    return dict(minimum_g=target, gap_g=max(0, target - x.produce_g))


class Caffeine(Age):
    weight_kg: Weight
    doses_mg: Annotated[list[Nonnegative], Field(min_length=1, max_length=100)]
    stage: Literal["standard", "pregnant", "lactating"] = "standard"


@register(
    "caffeine-exposure",
    "efsa-2015",
    "efsa-caffeine",
    "Sum doses over one day. Compare total and largest single occasion to EFSA reference levels.",
    "Healthy populations. Pediatric reference from age three is weight based. Combine simultaneous sources. No intake recommendation.",
    ages=(3, 125),
    kind=GUIDE,
    total_mg=float,
    mg_per_kg=float,
    daily_reference_mg=float,
    largest_dose_mg=float,
    single_reference_mg=float,
    above_daily=bool,
    above_single=bool,
)
def caffeine(x: Caffeine) -> Data:
    require(x.months >= 36 and (x.stage == "standard" or 18 <= x.months / 12 < 51), "Unsupported stage")
    child = x.months < 216
    single = 3 * x.weight_kg if child else 200.0
    day = single if child or x.stage != "standard" else 400.0
    value = fsum(x.doses_mg)
    return dict(
        total_mg=value,
        mg_per_kg=value / x.weight_kg,
        daily_reference_mg=day,
        largest_dose_mg=max(x.doses_mg),
        single_reference_mg=single,
        above_daily=value > day,
        above_single=max(x.doses_mg) > single,
    )


class Nordic(Contract):
    age_years: Adult
    produce_g: Nonnegative
    whole_grain_g: Nonnegative
    fish_week_g: Nonnegative
    fatty_fish_week_g: Nonnegative
    red_meat_week_g: Nonnegative


@register(
    "nordic-diet-adherence",
    "nnr-2023",
    "nnr-2023",
    "Selected adult components. Daily produce ≥500 g and whole grain ≥90 g. Weekly fish 300–450 g, fatty fish ≥200 g, red meat ≤350 g.",
    "Produce excludes potatoes, pulses and juice. Whole grain is dry weight. Fish and red meat are ready-to-eat weights. No composite score.",
    kind=GUIDE,
    meets=dict[str, bool],
)
def nordic(x: Nordic) -> Data:
    require(x.fatty_fish_week_g <= x.fish_week_g, "Fatty fish is part of total fish")
    return dict(
        meets=dict(
            produce=x.produce_g >= 500,
            whole_grain=x.whole_grain_g >= 90,
            fish=300 <= x.fish_week_g <= 450,
            fatty_fish=x.fatty_fish_week_g >= 200,
            red_meat=x.red_meat_week_g <= 350,
        )
    )


class World(Fiber):
    produce_g: Nonnegative
    free_sugar_g: Nonnegative
    saturated_fat_g: Nonnegative
    trans_fat_g: Nonnegative


@register(
    "who-diet-adherence",
    "who-components",
    "who-carb who-diet who-sugars-2015 who-fats-2023",
    "Age-specific fruit, vegetable and fiber minimums. Compare free sugars below 10%, saturated fat at most 10% and trans fat at most 1% of energy.",
    "Complete daily intake from age two. Use naturally occurring fiber and free sugars. No composite score.",
    ages=(2, 125),
    kind=GUIDE,
    meets=dict[str, bool],
    energy_percent=dict[str, float],
)
def world(x: World) -> Data:
    p, f = who_targets(x.months)
    energies = dict(
        free_sugar=x.free_sugar_g * 4, saturated_fat=x.saturated_fat_g * 9, trans_fat=x.trans_fat_g * 9
    )
    require(fsum(energies.values()) <= x.energy_kcal, "Amounts exceed total energy")
    pct = {k: v * 100 / x.energy_kcal for k, v in energies.items()}
    return dict(
        energy_percent=pct,
        meets=dict(
            produce=x.produce_g >= p,
            fiber=x.natural_fiber_g >= f,
            free_sugar=pct["free_sugar"] < 10,
            saturated_fat=pct["saturated_fat"] <= 10,
            trans_fat=pct["trans_fat"] <= 1,
        ),
    )


class Pattern(Age):
    energy_kcal: Positive
    fruit_cups: Nonnegative
    whole_fruit_cups: Nonnegative
    vegetable_cups: Nonnegative
    greens_beans_cups: Nonnegative
    whole_grains_oz: Nonnegative
    dairy_cups: Nonnegative
    protein_foods_oz: Nonnegative
    seafood_plants_oz: Nonnegative
    unsaturated_fat_g: Nonnegative
    saturated_fat_g: Nonnegative
    refined_grains_oz: Nonnegative
    sodium_mg: Nonnegative
    added_sugar_g: Nonnegative


def index(x: Pattern, toddler: bool) -> Data:
    require(12 <= x.months < 24 if toddler else x.months >= 24, "Incorrect HEI age group")
    require(
        x.whole_fruit_cups <= x.fruit_cups
        and x.greens_beans_cups <= x.vegetable_cups
        and x.seafood_plants_oz <= x.protein_foods_oz,
        "Subset exceeds group total",
    )
    kcal = x.energy_kcal
    require(
        (x.unsaturated_fat_g + x.saturated_fat_g) * 9 + x.added_sugar_g * 4 <= kcal,
        "Fat and sugar exceed total energy",
    )
    targets = {
        "fruit": (x.fruit_cups, 0.7 if toddler else 0.8, 5),
        "whole_fruit": (x.whole_fruit_cups, 0.3 if toddler else 0.4, 5),
        "vegetables": (x.vegetable_cups, 0.9 if toddler else 1.1, 5),
        "greens_beans": (x.greens_beans_cups, 0.1 if toddler else 0.2, 5),
        "whole_grains": (x.whole_grains_oz, 1.5, 10),
        "dairy": (x.dairy_cups, 2.0 if toddler else 1.3, 10),
        "protein_foods": (x.protein_foods_oz, 2.0 if toddler else 2.5, 5),
        "seafood_plants": (x.seafood_plants_oz, 0.5 if toddler else 0.8, 5),
    }
    points = {
        name: weight * min(1.0, amount * 1000 / kcal / target)
        for name, (amount, target, weight) in targets.items()
    }

    def linear(value: float, zero: float, full: float) -> float:
        return 10 * max(0.0, min(1.0, (value - zero) / (full - zero)))

    points["refined_grains"] = linear(
        x.refined_grains_oz * 1000 / kcal, 3.4 if toddler else 4.3, 1.5 if toddler else 1.8
    )
    points["sodium"] = linear(x.sodium_mg / kcal, 1.7 if toddler else 2.0, 1.1)
    points["added_sugar"] = linear(
        400 * x.added_sugar_g / kcal, 13.8 if toddler else 26.0, 0.0 if toddler else 6.5
    )
    points["saturated_fat"] = linear(
        900 * x.saturated_fat_g / kcal, 18.2 if toddler else 16.0, 12.2 if toddler else 8.0
    )
    points["fatty_acids"] = (
        linear(x.unsaturated_fat_g / x.saturated_fat_g, 0.9 if toddler else 1.2, 1.5 if toddler else 2.5)
        if x.saturated_fat_g
        else (10.0 if x.unsaturated_fat_g else 0.0)
    )
    return dict(components=points, score=fsum(points.values()))


HEI = "Sum 13 clipped, proportional component scores. Use food-pattern equivalents per intake period and energy over the same period."
NOTE = "Supply FPED-compatible equivalents including legumes in both relevant food groups. Ounces and cups are equivalents, not raw measurements."


@register(
    "healthy-eating-index",
    "hei-2020",
    "hei-2020 hei-macro",
    HEI,
    NOTE,
    ages=(2, 125),
    kind="published_score",
    components=dict[str, float],
    score=float,
)
def healthy(x: Pattern) -> Data:
    return index(x, False)


@register(
    "healthy-eating-index-toddler",
    "hei-toddlers-2020",
    "hei-2020",
    HEI,
    NOTE,
    ages=(1, 2),
    kind="published_score",
    components=dict[str, float],
    score=float,
)
def toddler(x: Pattern) -> Data:
    return index(x, True)
