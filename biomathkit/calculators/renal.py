"""Standardized creatinine and cystatin C equations. No disease staging."""

from math import inf, nextafter
from typing import Annotated

from pydantic import Field

from ..core import Adult, Contract, Data, Height, Nonnegative, Positive, Sex, require
from ..registry import register


class Kidney(Contract):
    age_years: Adult
    sex: Sex
    creatinine_mg_dl: Positive
    cystatin_c_mg_l: Positive | None = None


@register(
    "egfr",
    "ckd-epi-2021",
    "ckd-epi-2021",
    "2021 CKD-EPI creatinine, or combined creatinine and cystatin C when both are supplied. Indexed mL/min/1.73 m².",
    "Adults with stable kidney function. Use IDMS-traceable serum creatinine and standardized cystatin C. For ages 18–25 consider the separate U25 estimate. No staging or dosing.",
    egfr_ml_min_1_73m2=float,
    equation=str,
)
def adult(x: Kidney) -> Data:
    female = x.sex == "female"
    r = x.creatinine_mg_dl / (0.7 if female else 0.9)
    if x.cystatin_c_mg_l is None:
        a = -0.241 if female else -0.302
        g = 142 * min(r, 1) ** a * max(r, 1) ** -1.2 * 0.9938**x.age_years * (1.012 if female else 1)
        return dict(egfr_ml_min_1_73m2=g, equation="ckd-epi-2021-cr")
    s = x.cystatin_c_mg_l / 0.8
    a = -0.219 if female else -0.144
    g = (
        135
        * min(r, 1) ** a
        * max(r, 1) ** -0.544
        * min(s, 1) ** -0.323
        * max(s, 1) ** -0.778
        * 0.9961**x.age_years
        * (0.963 if female else 1)
    )
    return dict(egfr_ml_min_1_73m2=g, equation="ckd-epi-2021-cr-cys")


class YoungKidney(Contract):
    age_years: Annotated[float, Field(ge=1, le=25)]
    sex: Sex
    height_cm: Height | None = None
    creatinine_mg_dl: Positive | None = None
    cystatin_c_mg_l: Positive | None = None


@register(
    "egfr-u25",
    "ckid-u25",
    "ckid-u25",
    "CKiD U25 κ × height (m) / creatinine and κ / cystatin C. Average when both are available. Indexed mL/min/1.73 m².",
    "Ages 1 through 25 with mild to moderate CKD. Standardized assays. Cystatin C alone may underestimate GFR in healthy people. Compare adult CKD-EPI at 18–25.",
    ages=(1, nextafter(25, inf)),
    egfr_ml_min_1_73m2=float,
    creatinine_estimate=float | None,
    cystatin_estimate=float | None,
)
def u25(x: YoungKidney) -> Data:
    require(
        (x.creatinine_mg_dl is None) == (x.height_cm is None), "Supply creatinine and height together"
    )
    age = x.age_years
    if x.sex == "female":
        kc = 41.4 if age >= 18 else 36.1 * (1.008 if age < 12 else 1.023) ** (age - 12)
        ks = 68.3 if age >= 18 else 79.9 * (1.004 if age < 12 else 0.974) ** (age - 12)
    else:
        kc = 50.8 if age >= 18 else 39 * (1.008 if age < 12 else 1.045) ** (age - 12)
        ks = 77.1 if age >= 18 else 87.2 * (1.011 if age < 15 else 0.96) ** (age - 15)
    cr = kc * x.height_cm / 100 / x.creatinine_mg_dl if x.height_cm and x.creatinine_mg_dl else None
    cys = ks / x.cystatin_c_mg_l if x.cystatin_c_mg_l else None
    values = [v for v in (cr, cys) if v is not None]
    require(bool(values), "At least one marker required")
    return dict(
        egfr_ml_min_1_73m2=sum(values) / len(values), creatinine_estimate=cr, cystatin_estimate=cys
    )


class Urine(Contract):
    albumin_mg_l: Nonnegative
    creatinine_mg_dl: Positive


@register(
    "urine-acr",
    "spot-uacr",
    "urine-acr cdc-urine mayo-si",
    "Spot urine albumin (mg/L) × 100 / urine creatinine (mg/dL). Also report mg/mmol.",
    "Use the same spot urine sample for both measurements. No serum inputs or 24-hour excretion estimate.",
    ages=(0, 125),
    kind="arithmetic",
    mg_g=float,
    mg_mmol=float,
)
def uacr(x: Urine) -> Data:
    return dict(
        mg_g=x.albumin_mg_l * 100 / x.creatinine_mg_dl,
        mg_mmol=x.albumin_mg_l / (x.creatinine_mg_dl * 0.0884),
    )
