from bisect import bisect_right
from collections.abc import Sequence
from typing import Annotated, Literal

from pydantic import Field

from ..core import Adult, Age, Contract, Data, Height, Positive, Sex, Weight, require
from ..registry import register
from .anthropometry import SexBody


class Resting(SexBody):
    equation: Literal["mifflin", "roza"]


@register(
    "resting-energy",
    "resting-energy-regression",
    "mifflin-1990 roza-1984",
    "Sex-specific linear equations of weight (kg), height (cm) and age (years).",
    "Resting energy only. Mifflin derivation cohort ages 19–78.",
    equation=str,
    kcal_day=float,
)
def resting(x: Resting) -> Data:
    w, h, a = x.weight_kg, x.height_cm, x.age_years
    if x.equation == "mifflin":
        require(19 <= a < 79, "Mifflin cohort ages 19–78")
        v = 10 * w + 6.25 * h - 5 * a + (5 if x.sex == "male" else -161)
    elif x.sex == "male":
        v = 88.362 + 13.397 * w + 4.799 * h - 5.677 * a
    else:
        v = 447.593 + 9.247 * w + 3.098 * h - 4.33 * a
    require(v > 0, "Outside regression domain")
    return dict(kcal_day=v, equation=x.equation)


# Health Canada 2023 DRI. Rows are intercept, age, height, weight.
YOUTH = {
    "male": [
        (-447.51, 3.68, 13.01, 13.15),
        (19.12, 3.68, 8.62, 20.28),
        (-388.19, 3.68, 12.66, 20.46),
        (-671.75, 3.68, 15.38, 23.25),
    ],
    "female": [
        (55.59, -22.25, 8.43, 17.07),
        (-297.54, -22.25, 12.77, 14.73),
        (-189.55, -22.25, 11.74, 18.34),
        (-709.59, -22.25, 18.22, 14.25),
    ],
}
ADULT = {
    "male": [
        (753.07, -10.83, 6.50, 14.10),
        (581.47, -10.83, 8.30, 14.94),
        (1004.82, -10.83, 6.52, 15.91),
        (-517.88, -10.83, 15.61, 19.11),
    ],
    "female": [
        (584.90, -7.01, 5.72, 11.71),
        (575.77, -7.01, 6.60, 12.14),
        (710.25, -7.01, 6.54, 12.34),
        (511.83, -7.01, 9.07, 12.56),
    ],
}
PREGNANCY = [
    (1131.20, -2.04, 0.34, 12.15),
    (693.35, -2.04, 5.73, 10.20),
    (-223.84, -2.04, 13.23, 8.15),
    (-779.72, -2.04, 18.45, 8.73),
]
ACTIVITY = ["inactive", "low_active", "active", "very_active"]


# The two PAL scales use different cutoffs. Never use a DRI activity
# category to synthesize a PAL for an FAO basal-energy calculation.
FAO = ("sedentary_or_light", "active_or_moderate", "vigorous")
FAO_CUTS = (1.70, 2.00)
DRI_BANDS = (
    (3, 9, (1.31, 1.44, 1.59)),
    (9, 14, (1.44, 1.59, 1.77)),
    (14, 19, (1.56, 1.73, 1.92)),
    (19, 125, (1.53, 1.68, 1.85)),
)


def _bands(names: Sequence[str], limits: tuple[float, ...], include_last: bool = False) -> list[Data]:
    return [
        dict(
            category=name,
            lower_inclusive=limits[i],
            upper=limits[i + 1],
            upper_inclusive=include_last and i == len(names) - 1,
        )
        for i, name in enumerate(names)
    ]


def activity_levels() -> Data:
    """Expose the exact ranges used by both calculation methods."""
    return dict(
        fao=dict(
            calculator="tdee",
            reference="fao-pal",
            min_age_years=18,
            bands=_bands(FAO, (1.4, *FAO_CUTS, 2.4), True),
        ),
        dri=dict(
            calculator="energy-requirement",
            reference="dri-energy-2023",
            age_groups=[
                dict(
                    min_age_years=low,
                    max_age_years_exclusive=high,
                    bands=_bands(ACTIVITY, (1.0, *cuts, 2.50)),
                )
                for low, high, cuts in DRI_BANDS
            ],
        ),
    )


class Expenditure(Contract):
    age_years: Adult
    bmr_kcal_day: Positive
    pal: Annotated[float, Field(ge=1.40, le=2.40)]


@register(
    "tdee",
    "fao-pal",
    "fao-pal",
    "TEE (kcal/day) = basal energy (kcal/day) × physical activity level.",
    "Habitual adult activity at energy balance. Supply a basal estimate or measurement and an explicit PAL. No growth, pregnancy or lactation costs.",
    tdee_kcal_day=float,
    activity=str,
    pal=float,
)
def tdee(x: Expenditure) -> Data:
    return dict(
        tdee_kcal_day=x.bmr_kcal_day * x.pal, pal=x.pal, activity=FAO[bisect_right(FAO_CUTS, x.pal)]
    )


class Energy(Age):
    sex: Sex
    weight_kg: Weight
    height_cm: Height
    activity: Literal["inactive", "low_active", "active", "very_active"] | None = None
    pal: Annotated[float, Field(ge=1, lt=2.50)] | None = None
    gestation_weeks: Annotated[int, Field(ge=1, le=42)] | None = None
    pre_pregnancy_bmi: Annotated[float, Field(gt=0, le=100)] | None = None
    breastfeeding: Literal["months_0_6", "months_7_12"] | None = None


@register(
    "energy-requirement",
    "dri-2023",
    "dri-energy-2023",
    "EER = intercept + a × years + b × cm + c × kg + growth or life-stage cost.",
    "Supply activity or PAL from age three and neither before three. Under two use recumbent length in height_cm. Term infants only.",
    ages=(0, 125),
    kcal_day=float,
    version="1.1.0",
    activity=str | None,
    adjustment_kcal_day=float,
)
def eer(x: Energy) -> Data:
    m = x.months
    a = m / 12
    male = x.sex == "male"
    preg = x.gestation_weeks
    require(not (preg and x.breastfeeding), "Concurrent lactation and pregnancy unsupported")
    require(not (preg or x.breastfeeding) or (not male and 14 <= a < 51), "Unsupported life stage")
    require(
        (x.pre_pregnancy_bmi is not None) == bool(preg and preg >= 14),
        "Pre-pregnancy BMI required only after first trimester",
    )
    activity: str | None = x.activity
    if x.pal is not None:
        require(activity is None and a >= 3, "Supply one activity measure from age three")
        cuts = next(c for lo, hi, c in DRI_BANDS if lo <= a < hi)
        activity = ACTIVITY[bisect_right(cuts, x.pal)]
    if a < 3:
        require(x.activity is None, "No activity categories before 3")
        row = (-716.45, -1.0, 17.82, 15.06) if male else (-69.15, 80.0, 2.65, 54.15)
        addition = float(
            ((200, 180) if m < 3 else (50, 60) if m < 6 else (20, 20) if m < 12 else (20, 15))[
                int(not male)
            ]
        )
    else:
        if activity is None:
            raise ValueError("Activity category required")
        i = ACTIVITY.index(activity)
        row = (YOUTH if a < 19 else ADULT)[x.sex][i]
        addition = float(
            (
                (20, 15)
                if a < 4
                else (15, 15)
                if a < 9
                else (25, 30)
                if a < 14
                else (20, 20)
                if a < 19
                else (0, 0)
            )[int(not male)]
        )
        if preg and x.pre_pregnancy_bmi:
            row = PREGNANCY[i]
            b = x.pre_pregnancy_bmi
            addition = 9.16 * preg + (300 if b < 18.5 else 200 if b < 25 else 150 if b < 30 else -50)
        if x.breastfeeding:
            addition = 400 if x.breastfeeding == "months_0_6" else 380
    c, y, h, w = row
    result = c + y * a + h * x.height_cm + w * x.weight_kg + addition
    require(result > 0, "Outside equation domain")
    return dict(activity=activity, kcal_day=result, adjustment_kcal_day=addition)


class FatFreeResting(Contract):
    age_years: Adult
    fat_free_mass_kg: Weight | None = None
    weight_kg: Weight | None = None
    body_fat_percent: Annotated[float, Field(gt=0, lt=100)] | None = None


@register(
    "resting-energy-ffm",
    "cunningham-1991",
    "cunningham-1991 iraki-ree athlete-ree-review ace-ree-example",
    "Resting energy in kcal/day = 370 + 21.6 × fat-free mass in kg. When supplied as a pair, FFM = weight × (1 − body fat % / 100).",
    "Adult estimate. Use independently assessed fat-free mass or matching weight and body fat measurements. Individual error can be substantial. Excludes activity and life-stage adjustments.",
    aliases=("Cunningham 1991", "Katch-McArdle", "resting energy from fat free mass"),
    units={"fat_free_mass_kg": "kg", "kcal_day": "kcal/day"},
    fat_free_mass_kg=float,
    kcal_day=float,
)
def resting_ffm(x: FatFreeResting) -> Data:
    mass = x.fat_free_mass_kg
    if mass is None:
        if x.weight_kg is None or x.body_fat_percent is None:
            raise ValueError("Supply fat-free mass or both weight and body fat percentage")
        mass = x.weight_kg * (1 - x.body_fat_percent / 100)
    elif x.weight_kg is not None or x.body_fat_percent is not None:
        raise ValueError("Use only one source of fat-free mass")
    return dict(
        fat_free_mass_kg=mass,
        kcal_day=370 + 21.6 * mass,
        _notes=[
            "This estimates resting energy expenditure. Daily energy needs also depend on activity."
        ],
    )
