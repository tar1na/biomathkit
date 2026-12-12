from math import fsum, log
from typing import Annotated

from pydantic import Field

from ..core import Adult, Contract, Data, Percent, Positive, require
from ..registry import register


class Pheno(Contract):
    age_years: Annotated[float, Field(ge=20, lt=85)]
    albumin_g_l: Positive
    creatinine_umol_l: Positive
    glucose_mmol_l: Positive
    crp_mg_dl: Positive
    lymphocytes_percent: Percent
    mcv_fl: Positive
    rdw_percent: Percent
    alkaline_phosphatase_u_l: Positive
    wbc_10e9_l: Positive


@register(
    "phenoage",
    "phenoage-090165",
    "liu-2018 phenoage-coefficients",
    "141.50225 + (xb + ln(0.00553 × 1.51714 / 0.0076927)) / 0.090165",
    "Blood chemistry estimate, distinct from DNA methylation. CRP in mg/dL. The difference is arithmetic, not a residual.",
    ages=(20, 85),
    phenoage_years=float,
    difference_years=float,
)
def phenoage(x: Pheno) -> Data:
    # Algebraically cancel exp/log to avoid mortality saturating to one.
    xb = fsum(
        [
            -19.907,
            -0.0336 * x.albumin_g_l,
            0.0095 * x.creatinine_umol_l,
            0.1953 * x.glucose_mmol_l,
            0.0954 * log(x.crp_mg_dl),
            -0.012 * x.lymphocytes_percent,
            0.0268 * x.mcv_fl,
            0.3306 * x.rdw_percent,
            0.00188 * x.alkaline_phosphatase_u_l,
            0.0554 * x.wbc_10e9_l,
            0.0804 * x.age_years,
        ]
    )
    age = 141.50225 + (xb + log(0.00553 * 1.51714 / 0.0076927)) / 0.090165
    return dict(phenoage_years=age, difference_years=age - x.age_years)


class Marker(Contract):
    observation: float
    intercept: float
    slope: float
    residual_sd: Positive


class KDM(Contract):
    age_years: Adult
    age_variance_years2: Positive
    markers: Annotated[list[Marker], Field(min_length=1, max_length=128)]


@register(
    "kdm",
    "klemera-doubal",
    "klemera-2006",
    "[Σ((x−q)k/s²)+age/variance] / [Σ(k/s)²+1/variance]",
    "Requires externally fitted cohort parameters in matching units. No default calibration.",
    kdm_years=float,
    difference_years=float,
)
def kdm(x: KDM) -> Data:
    require(any(m.slope for m in x.markers), "At least one informative marker required")
    top = fsum((m.observation - m.intercept) * m.slope / m.residual_sd**2 for m in x.markers)
    bottom = fsum((m.slope / m.residual_sd) ** 2 for m in x.markers)
    age = (top + x.age_years / x.age_variance_years2) / (bottom + 1 / x.age_variance_years2)
    return dict(kdm_years=age, difference_years=age - x.age_years)


class Frailty(Contract):
    age_years: Adult
    deficits: Annotated[list[Annotated[float, Field(ge=0, le=1)]], Field(min_length=30, max_length=200)]


@register(
    "frailty-index",
    "deficit-accumulation",
    "searle-2008",
    "Mean of observed deficit scores in [0,1].",
    "Use a validated multidomain deficit set with at least 30 observed items. No universal categories.",
    index=float,
)
def frailty(x: Frailty) -> Data:
    return dict(index=fsum(x.deficits) / len(x.deficits))
