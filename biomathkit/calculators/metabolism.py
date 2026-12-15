from bisect import bisect_right
from math import log10
from typing import Annotated, Literal

from pydantic import Field

from ..core import Adult, Contract, Data, Positive, Sex, require
from ..registry import register
from .anthropometry import SexBody


class Fasting(Contract):
    age_years: Adult
    fasting_glucose_mg_dl: Positive
    fasting_insulin_uiu_ml: Positive


@register(
    "homa1",
    "matthews-homa1",
    "matthews-1985",
    "IR = GI/405, %S = 100/IR, %B = 360I/(G−63).",
    "Fasting steady state only. HOMA1 approximation. Beta unavailable at glucose ≤63 mg/dL.",
    ir=float,
    sensitivity_percent=float,
    beta_percent=float | None,
)
def homa(x: Fasting) -> Data:
    g, i = x.fasting_glucose_mg_dl, x.fasting_insulin_uiu_ml
    ir = g * i / 405
    return dict(
        ir=ir,
        sensitivity_percent=100 / ir,
        beta_percent=360 * i / (g - 63) if g > 63 else None,
        _warnings=["HOMA1 beta cannot be estimated at this glucose concentration."] if g <= 63 else [],
    )


@register(
    "quicki",
    "katz",
    "katz-2000",
    "1 / (log10 fasting insulin + log10 fasting glucose)",
    "Use µIU/mL and mg/dL.",
    quicki=float,
)
def quicki(x: Fasting) -> Data:
    d = log10(x.fasting_glucose_mg_dl) + log10(x.fasting_insulin_uiu_ml)
    require(d > 0, "Invalid QUICKI denominator")
    return dict(quicki=1 / d)


class A1C(Contract):
    age_years: Adult
    hba1c_percent: Annotated[float, Field(ge=4, le=12)]


@register(
    "estimated-average-glucose",
    "adag",
    "adag-2008",
    "28.7 × HbA1c − 46.7 mg/dL. SI regression 1.59 × HbA1c − 2.59.",
    "Adult ADAG estimate. Altered erythrocyte turnover may invalidate it.",
    mg_dl=float,
    mmol_l=float,
)
def eag(x: A1C) -> Data:
    return dict(mg_dl=28.7 * x.hba1c_percent - 46.7, mmol_l=1.59 * x.hba1c_percent - 2.59)


# Numeric coefficients from Martin et al. (2013), Figure 2.
# Each row starts at the given triglyceride concentration. The final row of
# the published table (TG >= 400) is outside the standard method's domain.
_NON_HDL_STARTS = (100, 130, 160, 190, 220)
_MARTIN = (
    (7, (3.5, 3.4, 3.3, 3.3, 3.2, 3.1)),
    (50, (4.0, 3.9, 3.7, 3.6, 3.6, 3.4)),
    (57, (4.3, 4.1, 4.0, 3.9, 3.8, 3.6)),
    (62, (4.5, 4.3, 4.1, 4.0, 3.9, 3.9)),
    (67, (4.7, 4.4, 4.3, 4.2, 4.1, 3.9)),
    (72, (4.8, 4.6, 4.4, 4.2, 4.2, 4.1)),
    (76, (4.9, 4.6, 4.5, 4.3, 4.3, 4.2)),
    (80, (5.0, 4.8, 4.6, 4.4, 4.3, 4.2)),
    (84, (5.1, 4.8, 4.6, 4.5, 4.4, 4.3)),
    (88, (5.2, 4.9, 4.7, 4.6, 4.4, 4.3)),
    (93, (5.3, 5.0, 4.8, 4.7, 4.5, 4.4)),
    (97, (5.4, 5.1, 4.8, 4.7, 4.5, 4.3)),
    (101, (5.5, 5.2, 5.0, 4.7, 4.6, 4.5)),
    (106, (5.6, 5.3, 5.0, 4.8, 4.6, 4.5)),
    (111, (5.7, 5.4, 5.1, 4.9, 4.7, 4.5)),
    (116, (5.8, 5.5, 5.2, 5.0, 4.8, 4.6)),
    (121, (6.0, 5.5, 5.3, 5.0, 4.8, 4.6)),
    (127, (6.1, 5.7, 5.3, 5.1, 4.9, 4.7)),
    (133, (6.2, 5.8, 5.4, 5.2, 5.0, 4.7)),
    (139, (6.3, 5.9, 5.6, 5.3, 5.0, 4.8)),
    (147, (6.5, 6.0, 5.7, 5.4, 5.1, 4.8)),
    (155, (6.7, 6.2, 5.8, 5.4, 5.2, 4.9)),
    (164, (6.8, 6.3, 5.9, 5.5, 5.3, 5.0)),
    (174, (7.0, 6.5, 6.0, 5.7, 5.4, 5.1)),
    (186, (7.3, 6.7, 6.2, 5.8, 5.5, 5.2)),
    (202, (7.6, 6.9, 6.4, 6.0, 5.6, 5.3)),
    (221, (8.0, 7.2, 6.6, 6.2, 5.9, 5.4)),
    (248, (8.5, 7.6, 7.0, 6.5, 6.1, 5.6)),
    (293, (9.5, 8.3, 7.5, 7.0, 6.5, 5.9)),
)


def _martin_factor(tg: float, non_hdl: float) -> float:
    require(7 <= tg < 400, "Standard Martin-Hopkins requires 7 ≤ TG < 400 mg/dL")
    row = bisect_right(_MARTIN, tg, key=lambda pair: pair[0]) - 1
    return _MARTIN[row][1][bisect_right(_NON_HDL_STARTS, non_hdl)]


def _non_hdl(total: float, hdl: float) -> float:
    require(total >= hdl, "Total cholesterol must cover HDL")
    return total - hdl


def _friedewald(non_hdl: float, tg: float) -> tuple[float, float]:
    require(tg < 400, "Friedewald requires TG below 400 mg/dL")
    vldl = tg / 5
    require(non_hdl >= vldl, "Negative estimate")
    return non_hdl - vldl, vldl


def _friedewald_warnings(ldl: float, tg: float) -> list[str]:
    # Martin et al., JACC 2013 (PMID 23524048). No diagnostic classification.
    if ldl < 70 and tg >= 150:
        return [
            "Friedewald may underestimate LDL-C when estimated LDL-C is below 70 mg/dL and triglycerides are at least 150 mg/dL."
        ]
    return []


def _ratios(hdl: float, total: float | None, ldl: float | None, tg: float | None) -> dict[str, float]:
    return {
        name: v / hdl
        for name, v in {"ldl_hdl": ldl, "tc_hdl": total, "tg_hdl": tg}.items()
        if v is not None
    }


class LipidPanel(Contract):
    """Supply TC and HDL alone for non-HDL. Explicitly select an equation for estimated LDL."""

    total_cholesterol_mg_dl: Positive
    hdl_mg_dl: Positive
    triglycerides_mg_dl: Positive | None = None
    equation: Literal["sampson", "martin-hopkins", "friedewald"] | None = None
    fasting: bool | None = None


@register(
    "lipid-panel",
    "lipid-panel",
    "acc-lipids-2026 sampson-2020 martin-2013 friedewald-1972 friedewald-accuracy lipid-ratios",
    "Non-HDL = TC − HDL. Martin–Hopkins uses TG / stratum factor. Sampson uses the NIH quadratic regression. All concentrations in mg/dL.",
    "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories.",
    ages=(0, 125),
    non_hdl_mg_dl=float,
    ldl_mg_dl=float | None,
    vldl_mg_dl=float | None,
    equation=str | None,
    martin_factor=float | None,
    ratios=dict[str, float],
)
def lipid_panel(x: LipidPanel) -> Data:
    total, hdl, tg = x.total_cholesterol_mg_dl, x.hdl_mg_dl, x.triglycerides_mg_dl
    n = _non_hdl(total, hdl)
    ldl = vldl = factor = None
    warnings = []
    if x.equation is not None:
        if tg is None:
            raise ValueError("An LDL estimate requires triglycerides")
        if x.equation == "friedewald":
            require(x.fasting is True, "Friedewald requires a fasting sample")
            ldl, vldl = _friedewald(n, tg)
            warnings = _friedewald_warnings(ldl, tg)
        elif x.equation == "martin-hopkins":
            factor = _martin_factor(tg, n)
            vldl = tg / factor
            ldl = n - vldl
        else:
            require(
                tg <= 800 and (tg < 400 or x.fasting is True), "Check fasting status and Sampson domain"
            )
            vldl = tg / 8.56 + tg * n / 2140 - tg**2 / 16100
            ldl = total / 0.948 - hdl / 0.971 - vldl - 9.44
        require(0 <= ldl <= n and vldl >= 0, "Estimate outside lipid balance")
    return dict(
        non_hdl_mg_dl=n,
        ldl_mg_dl=ldl,
        vldl_mg_dl=vldl,
        equation=x.equation,
        martin_factor=factor,
        _warnings=warnings,
        ratios=_ratios(hdl, total, ldl, tg),
    )


class Lipids(Contract):
    age_years: Adult
    hdl_mg_dl: Positive
    total_cholesterol_mg_dl: Positive
    fasting_triglycerides_mg_dl: Annotated[float, Field(gt=0, lt=400)]


@register(
    "friedewald",
    "friedewald-1972",
    "friedewald-1972 friedewald-accuracy",
    "VLDL-C = TG/5. LDL-C = TC − HDL-C − VLDL-C.",
    "Fasting sample, TG below 400 mg/dL. Unreliable at low LDL and high TG. Exclude dysbetalipoproteinemia.",
    ldl_mg_dl=float,
    vldl_mg_dl=float,
    non_hdl_mg_dl=float,
)
def friedewald(x: Lipids) -> Data:
    n = _non_hdl(x.total_cholesterol_mg_dl, x.hdl_mg_dl)
    ldl, vldl = _friedewald(n, x.fasting_triglycerides_mg_dl)
    return dict(
        ldl_mg_dl=ldl,
        vldl_mg_dl=vldl,
        non_hdl_mg_dl=n,
        _warnings=_friedewald_warnings(ldl, x.fasting_triglycerides_mg_dl),
    )


class Ratio(Contract):
    hdl_mg_dl: Positive
    ldl_mg_dl: Positive | None = None
    total_cholesterol_mg_dl: Positive | None = None
    triglycerides_mg_dl: Positive | None = None


@register(
    "lipid-ratios",
    "lipid-ratios",
    "lipid-ratios acc-lipids-2026",
    "Divide each supplied lipid concentration by HDL-C.",
    "TG/HDL depends on concentration units. Use mg/dL.",
    ages=(0, 125),
    version="1.1.0",
    non_hdl_mg_dl=float | None,
    ratios=dict[str, float],
)
def ratios(x: Ratio) -> Data:
    result = _ratios(x.hdl_mg_dl, x.total_cholesterol_mg_dl, x.ldl_mg_dl, x.triglycerides_mg_dl)
    require(bool(result), "Provide a numerator")
    n = None
    if x.total_cholesterol_mg_dl:
        n = _non_hdl(x.total_cholesterol_mg_dl, x.hdl_mg_dl)
        require(n >= (x.ldl_mg_dl or 0), "Invalid lipid balance")
    return dict(ratios=result, non_hdl_mg_dl=n)


class Ada(Contract):
    age_years: Adult
    sex: Sex
    gestational_diabetes: bool
    parent_or_sibling_history: bool
    hypertension: bool
    physically_active: bool
    weight_chart_points: Literal[0, 1, 2, 3]


@register(
    "ada-risk",
    "ada-seven-item",
    "ada-risk",
    "Add age, sex, history, activity and weight points. Flag scores of five or more.",
    "Adults without diagnosed diabetes. Supply weight points from the ADA chart. Screening only. The original Bang model excluded gestational diabetes.",
    version="1.1.0",
    points=int,
    increased_risk=bool,
)
def ada(x: Ada) -> Data:
    require(x.sex == "female" or not x.gestational_diabetes, "Check questionnaire")
    points = (
        sum(x.age_years >= i for i in [40, 50, 60])
        + sum(
            [
                x.sex == "male",
                x.gestational_diabetes,
                x.parent_or_sibling_history,
                x.hypertension,
                not x.physically_active,
            ]
        )
        + x.weight_chart_points
    )
    return dict(points=points, increased_risk=points >= 5)


class Find(SexBody):
    waist_cm: Positive
    daily_activity_30_min: bool
    daily_fruit_or_vegetables: bool
    bp_medication: bool
    high_glucose_history: bool
    family: Literal["none", "extended", "first_degree"]


@register(
    "findrisc",
    "finnish-eight-item",
    "findrisc-form findrisc-guidance findrisc-2003",
    "Sum eight questionnaire items, bands at 7, 12, 15, 21.",
    "Eight-item screening score for adults without diagnosed diabetes. The original 2003 study evaluated a different version. No individual probability is inferred.",
    version="1.1.0",
    points=int,
    band=str,
)
def findrisc(x: Find) -> Data:
    low, high = (94, 102) if x.sex == "male" else (80, 88)
    a = x.age_years
    total = (0 if a < 45 else 2 if a < 55 else 3 if a < 65 else 4) + (
        0 if x.index < 25 else 1 if x.index <= 30 else 3
    )
    total += 0 if x.waist_cm < low else 3 if x.waist_cm <= high else 4
    total += (
        2 * (not x.daily_activity_30_min)
        + (not x.daily_fruit_or_vegetables)
        + 2 * x.bp_medication
        + 5 * x.high_glucose_history
    )
    total += {"none": 0, "extended": 3, "first_degree": 5}[x.family]
    return dict(
        points=total,
        band=["low", "slightly_elevated", "moderate", "high", "very_high"][
            sum(total >= v for v in (7, 12, 15, 21))
        ],
    )


class Syndrome(Contract):
    age_years: Adult
    sex: Sex
    waist_cm: Positive
    waist_cutoff_cm: Positive
    triglycerides_mg_dl: Positive
    hdl_mg_dl: Positive
    systolic_mmhg: Positive
    diastolic_mmhg: Positive
    fasting_glucose_mg_dl: Positive
    treated_high_tg: bool
    treated_low_hdl: bool
    treated_hypertension: bool
    treated_hyperglycemia: bool


@register(
    "metabolic-criteria",
    "harmonized-2009",
    "metabolic-2009",
    "Count waist, TG ≥150, low HDL, BP ≥130 or ≥85, glucose ≥100 including applicable treatment.",
    "Provide the population- and sex-specific waist threshold from your guideline. Criteria count only.",
    criteria_met=int,
    criteria=dict[str, bool],
)
def metabolic(x: Syndrome) -> Data:
    require(x.systolic_mmhg > x.diastolic_mmhg, "Check pressure order")
    c = dict(
        waist=x.waist_cm >= x.waist_cutoff_cm,
        triglycerides=x.treated_high_tg or x.triglycerides_mg_dl >= 150,
        hdl=x.treated_low_hdl or x.hdl_mg_dl < (40 if x.sex == "male" else 50),
        pressure=x.treated_hypertension or x.systolic_mmhg >= 130 or x.diastolic_mmhg >= 85,
        glucose=x.treated_hyperglycemia or x.fasting_glucose_mg_dl >= 100,
    )
    return dict(criteria_met=sum(c.values()), criteria=c)
