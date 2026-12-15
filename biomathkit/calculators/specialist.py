"""Opt-in calculations for controlled research. No clinical classification or treatment advice."""

from math import exp, expm1, fsum, log
from typing import Annotated, Literal

from pydantic import Field

from ..core import Adult, Contract, Data, Height, Positive, Sex, Weight, require
from ..registry import register
from .anthropometry import Body, surface
from .chemistry import Anion, anion
from .prevention import at_bmi


class Paired(Contract):
    serum_na_mmol_l: Positive
    urine_na_mmol_l: Positive
    serum_creatinine_mg_dl: Positive
    urine_creatinine_mg_dl: Positive
    paired_samples: Literal[True]


@register(
    "fena",
    "fractional-sodium",
    "fena",
    "100 × urine Na × serum creatinine / (serum Na × urine creatinine).",
    "Paired serum and urine samples only. Diuretics and chronic kidney disease can affect interpretation. No assessment of kidney injury.",
    specialist=True,
    aliases=("fractional excretion of sodium", "FENa"),
    units={"fena_percent": "%"},
    fena_percent=float,
)
def fena(x: Paired) -> Data:
    return dict(
        fena_percent=100
        * x.urine_na_mmol_l
        * x.serum_creatinine_mg_dl
        / (x.serum_na_mmol_l * x.urine_creatinine_mg_dl)
    )


class GapPanel(Anion):
    reference_gap_mmol_l: Positive
    reference_bicarbonate_mmol_l: Positive
    albumin_g_dl: Positive | None = None
    reference_albumin_g_dl: Positive | None = None


@register(
    "acid-base-gaps",
    "figge-delta",
    "figge delta-gap delta-ratio anion-limits merck-anion",
    "Gap = Na − Cl − bicarbonate. Corrected gap adds 2.5 × (reference albumin − albumin) in g/dL. Delta gap = gap excess − bicarbonate deficit. Delta ratio divides excess by deficit.",
    "Use one draw and explicit lab baselines. Potassium excluded. Corrected fields require both albumins. Ratio requires positive deficit and elevated gap. No acid-base diagnosis.",
    specialist=True,
    aliases=(
        "albumin corrected anion gap",
        "delta ratio",
        "delta gap",
        "albumin corrected delta ratio",
        "albumin corrected delta gap",
    ),
    units={
        **{
            k + "_mmol_l": "mmol/L"
            for k in (
                "gap",
                "delta_gap",
                "corrected_gap",
                "corrected_delta_gap",
                "bicarbonate_deficit",
                "gap_excess",
                "corrected_gap_excess",
            )
        },
        "delta_ratio": "1",
        "corrected_delta_ratio": "1",
    },
    gap_mmol_l=float,
    gap_excess_mmol_l=float,
    bicarbonate_deficit_mmol_l=float,
    delta_gap_mmol_l=float,
    delta_ratio=float | None,
    corrected_gap_mmol_l=float | None,
    corrected_gap_excess_mmol_l=float | None,
    corrected_delta_gap_mmol_l=float | None,
    corrected_delta_ratio=float | None,
)
def gaps(x: GapPanel) -> Data:
    require((x.albumin_g_dl is None) == (x.reference_albumin_g_dl is None), "Supply both albumin values")
    gap = anion(x)["gap_mmol_l"]
    deficit = x.reference_bicarbonate_mmol_l - x.bicarbonate_mmol_l
    corrected = (
        gap + 2.5 * (x.reference_albumin_g_dl - x.albumin_g_dl)
        if x.albumin_g_dl is not None and x.reference_albumin_g_dl is not None
        else None
    )

    def metrics(v: float | None, prefix: str) -> Data:
        diff = None if v is None else v - x.reference_gap_mmol_l
        return {
            prefix + "gap_mmol_l": v,
            prefix + "gap_excess_mmol_l": diff,
            prefix + "delta_gap_mmol_l": None if diff is None else diff - deficit,
            prefix + "delta_ratio": diff / deficit
            if diff is not None and diff > 0 and deficit > 0
            else None,
        }

    return dict(
        bicarbonate_deficit_mmol_l=deficit, **metrics(gap, ""), **metrics(corrected, "corrected_")
    )


class Sodium(Contract):
    sodium_mmol_l: Positive
    glucose_mg_dl: Annotated[float, Field(gt=100)]
    same_draw: Literal[True]


@register(
    "hillier-sodium",
    "hillier-1999",
    "hillier",
    "Measured sodium + 2.4 × (glucose mg/dL − 100) / 100.",
    "Experimental mean correction for elevated glucose. The relationship is nonlinear at high glucose, especially above 400 mg/dL. No treatment inference.",
    specialist=True,
    aliases=("corrected sodium", "sodium correction for hyperglycemia", "Hillier"),
    units={"estimated_sodium_mmol_l": "mmol/L"},
    estimated_sodium_mmol_l=float,
)
def hillier(x: Sodium) -> Data:
    return dict(
        estimated_sodium_mmol_l=x.sodium_mmol_l + 2.4 * (x.glucose_mg_dl - 100) / 100,
        _estimated=["estimated_sodium_mmol_l"],
        _warnings=[
            "Above 400 mg/dL glucose the relationship can be nonlinear. The fixed correction may be less reliable."
        ]
        if x.glucose_mg_dl > 400
        else [],
        _notes=["The sodium estimate uses the average Hillier correction."],
    )


class HeartRate(Contract):
    qt_ms: Positive
    heart_rate_bpm: Annotated[float, Field(gt=0, le=300)]


@register(
    "qtc-rautaharju",
    "rautaharju-2014",
    "rautaharju",
    "QTc = QT × (120 + heart rate in beats per minute) / 180.",
    "Adult rate correction only. No risk category or medication guidance.",
    specialist=True,
    aliases=("Rautaharju", "QTcRTH"),
    units={"rautaharju_ms": "ms"},
    rautaharju_ms=float,
)
def qtc_rate(x: HeartRate) -> Data:
    return dict(rautaharju_ms=x.qt_ms * (120 + x.heart_rate_bpm) / 180)


class KidneySize(Body):
    age_years: Adult
    indexed_egfr: Positive


@register(
    "absolute-egfr",
    "deindex-mosteller",
    "nkf-bsa mosteller-1987",
    "Absolute eGFR in mL/min = indexed eGFR × Mosteller BSA / 1.73.",
    "Input must be indexed per 1.73 m². This is a unit transformation, not measured clearance. No dosing advice.",
    kind="arithmetic",
    specialist=True,
    aliases=("deindexed eGFR", "absolute kidney filtration"),
    units={"absolute_ml_min": "mL/min", "area_m2": "m²"},
    absolute_ml_min=float,
    area_m2=float,
)
def absolute(x: KidneySize) -> Data:
    area = surface(x)["area_m2"]
    return dict(area_m2=area, absolute_ml_min=x.indexed_egfr * area / 1.73)


class Adjusted(Contract):
    age_years: Adult
    weight_kg: Weight
    height_cm: Height
    protocol: Literal["espen_omm_nutrition"]


@register(
    "adjusted-nutrition-weight",
    "espen-omm-2026",
    "espen-adjusted cdc-adult",
    "Reference mass at BMI 25 plus 25% of actual weight above that reference.",
    "ESPEN adult obesity management nutrition convention only. Not a personal target, medication weight or dose.",
    specialist=True,
    aliases=("adjusted body weight", "ESPEN nutrition weight"),
    units={"reference_kg": "kg", "adjusted_kg": "kg"},
    reference_kg=float,
    adjusted_kg=float,
)
def adjusted(x: Adjusted) -> Data:
    ref = at_bmi(x.height_cm, 25)
    require(x.weight_kg > ref, "Requires mass above reference")
    return dict(reference_kg=ref, adjusted_kg=ref + 0.25 * (x.weight_kg - ref))


class HardCHD(Contract):
    age_years: Annotated[int, Field(ge=30, le=79)]
    sex: Sex
    total_cholesterol_mg_dl: Positive
    hdl_mg_dl: Positive
    systolic_mmhg: Annotated[float, Field(gt=0, le=350)]
    bp_treatment: bool
    smoker: bool
    prior_chd: Literal[False]
    intermittent_claudication: Literal[False]
    diabetes: Literal[False]


@register(
    "framingham-hard-chd",
    "fhs-hard-chd",
    "hard-chd",
    "10-year hard CHD risk = 100 × (1 − S₀ ^ exp(sum of centered predictor products)). Use the sex-specific continuous FHS model.",
    "MI or coronary death only. Original cohort ages 30–79 without CHD, intermittent claudication or diabetes. Population calibration limits apply. No treatment thresholds.",
    specialist=True,
    ages=(30, 80),
    aliases=("hard coronary heart disease", "hard CHD", "framingham hard CHD"),
    units={"risk_percent": "%"},
    risk_percent=float,
)
def coronary(x: HardCHD) -> Data:
    require(x.total_cholesterol_mg_dl >= x.hdl_mg_dl, "HDL exceeds total cholesterol")
    if x.sex == "male":
        beta = (
            52.009610,
            20.014077,
            -0.905964,
            1.305784,
            0.241549,
            12.096316,
            -4.605038,
            -2.843670,
            -2.933230,
        )
        means = (
            3.8926095,
            5.3441475,
            3.7731132,
            4.8618212,
            0.1180474,
            0.3356020,
            20.8111562,
            1.2890301,
            15.2144965,
        )
        survival, cap = 0.940200, 70
    else:
        beta = (
            31.764001,
            22.465206,
            -1.187731,
            2.552905,
            0.420251,
            13.075430,
            -5.060998,
            -2.996945,
            0.0,
        )
        means = (
            3.9213204,
            5.3628984,
            4.0146369,
            4.8376494,
            0.1428020,
            0.3236202,
            21.0557746,
            1.2519882,
            0.0,
        )
        survival, cap = 0.987670, 78
    a, t = log(x.age_years), log(x.total_cholesterol_mg_dl)
    values = (
        a,
        t,
        log(x.hdl_mg_dl),
        log(x.systolic_mmhg),
        int(x.bp_treatment and x.systolic_mmhg > 120),
        int(x.smoker),
        a * t,
        log(min(x.age_years, cap)) * x.smoker,
        a * a,
    )
    z = fsum(b * (v - m) for v, b, m in zip(values, beta, means, strict=True))
    return dict(risk_percent=-100 * expm1(log(survival) * exp(z)))


class AF(Contract):
    confirmed_af: Literal[True]
    age_years: Annotated[int, Field(ge=18, lt=125)]


class Stroke(AF):
    heart_failure: bool
    hypertension: bool
    diabetes: bool
    stroke_tia_embolism: bool
    vascular_disease: bool


class Vasc(Stroke):
    sex: Sex


def stroke_points(x: Stroke) -> int:
    return sum(
        [
            x.heart_failure,
            x.hypertension,
            x.diabetes,
            2 * x.stroke_tia_embolism,
            x.vascular_disease,
            int(x.age_years >= 65) + int(x.age_years >= 75),
        ]
    )


AF_LIMIT = "Confirmed adult AF only. Supply clinician-assessed criteria for the specified edition. A point total alone cannot determine treatment."


@register(
    "cha2ds2-va",
    "esc-af-2024",
    "esc-af-2024",
    "One point each for C, H, D and V, two for S, age 65–74 adds one and 75+ adds two.",
    AF_LIMIT,
    specialist=True,
    kind="published_score",
    aliases=("CHA2DS2 VA",),
    units={"score": "1"},
    score=int,
)
def va(x: Stroke) -> Data:
    return dict(score=stroke_points(x))


@register(
    "cha2ds2-vasc",
    "cha2ds2-vasc",
    "cha2ds2-vasc acc-af-2023",
    "Add the female sex category point to the CHA₂DS₂-VA components.",
    AF_LIMIT,
    specialist=True,
    kind="published_score",
    aliases=("CHA2DS2 VASc",),
    units={"score": "1"},
    score=int,
)
def vasc(x: Vasc) -> Data:
    return dict(score=stroke_points(x) + (x.sex == "female"))


class Bleeding(AF):
    uncontrolled_hypertension: bool
    abnormal_renal: bool
    abnormal_liver: bool
    stroke_history: bool
    bleeding_history_or_predisposition: bool
    labile_inr: bool
    bleeding_risk_drugs: bool
    excess_alcohol: bool


@register(
    "has-bled",
    "acc-af-2023",
    "af-criteria has-bled",
    "One point for each reported risk factor plus one for age ≥65 under the ACC/AHA AF convention.",
    "Confirmed adult AF. Renal and liver criteria score separately, as do drugs and alcohol. Do not use alone to determine anticoagulation.",
    specialist=True,
    kind="published_score",
    aliases=("HAS BLED",),
    units={"score": "1"},
    score=int,
)
def bleed(x: Bleeding) -> Data:
    return dict(
        score=int(x.age_years >= 65) + sum(x.model_dump(exclude={"age_years", "confirmed_af"}).values())
    )
