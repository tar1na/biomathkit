"""Calculations on measurements from one specimen or one CGM reporting window."""

from math import fsum, sqrt
from typing import Annotated, Literal

from pydantic import Field

from ..core import Adult, Contract, Data, Nonnegative, Percent, Positive, require
from ..registry import register

ALL = (0, 125)
MATH = "arithmetic"


class Iron(Contract):
    iron_ug_dl: Nonnegative
    uibc_ug_dl: Nonnegative | None = None
    tibc_ug_dl: Positive | None = None


@register(
    "iron-panel",
    "transferrin-saturation",
    "cdc-iron",
    "TIBC = serum iron + UIBC. Transferrin saturation (%) = 100 × iron / TIBC.",
    "Supply serum iron and exactly one binding capacity from the same draw in µg/dL. Do not substitute ferritin.",
    ages=ALL,
    kind=MATH,
    tibc_ug_dl=float,
    saturation_percent=float,
)
def iron(x: Iron) -> Data:
    require((x.uibc_ug_dl is None) != (x.tibc_ug_dl is None), "Supply TIBC or UIBC")
    capacity = x.tibc_ug_dl if x.tibc_ug_dl is not None else x.iron_ug_dl + (x.uibc_ug_dl or 0)
    require(capacity > 0 and capacity >= x.iron_ug_dl, "Check binding capacity")
    return dict(tibc_ug_dl=capacity, saturation_percent=100 * x.iron_ug_dl / capacity)


class Proteins(Contract):
    albumin_g_l: Positive
    total_protein_g_l: Positive


@register(
    "protein-panel",
    "albumin-globulin",
    "proteins",
    "Calculated globulin = total protein − albumin. A/G = albumin / globulin.",
    "Same serum specimen. Calculated globulin includes multiple protein fractions.",
    ages=ALL,
    kind=MATH,
    globulin_g_l=float,
    albumin_globulin_ratio=float,
)
def protein(x: Proteins) -> Data:
    g = x.total_protein_g_l - x.albumin_g_l
    require(g > 0, "Nonpositive globulin")
    return dict(globulin_g_l=g, albumin_globulin_ratio=x.albumin_g_l / g)


class RedCells(Contract):
    rbc_10e12_l: Positive
    hemoglobin_g_dl: Positive
    hematocrit_percent: Annotated[float, Field(gt=0, le=100)]


@register(
    "red-cell-indices",
    "wintrobe-indices",
    "cbc-indices",
    "MCV = 10 Hct / RBC, MCH = 10 Hb / RBC, MCHC = 100 Hb / Hct.",
    "Use hematocrit in percent, hemoglobin in g/dL and RBC in trillions per liter. Computed and instrument values can differ.",
    ages=ALL,
    kind=MATH,
    mcv_fl=float,
    mch_pg=float,
    mchc_g_dl=float,
)
def red(x: RedCells) -> Data:
    return dict(
        mcv_fl=10 * x.hematocrit_percent / x.rbc_10e12_l,
        mch_pg=10 * x.hemoglobin_g_dl / x.rbc_10e12_l,
        mchc_g_dl=100 * x.hemoglobin_g_dl / x.hematocrit_percent,
    )


Cell = Literal[
    "neutrophils",
    "lymphocytes",
    "monocytes",
    "eosinophils",
    "basophils",
    "bands",
    "immature_granulocytes",
    "other",
]


class Differential(Contract):
    wbc_10e9_l: Positive
    percentages: Annotated[dict[Cell, Percent], Field(min_length=1)]


@register(
    "white-cell-differential",
    "absolute-differential",
    "differential nlr",
    "Absolute count = WBC × percent / 100. NLR = neutrophils / lymphocytes where available.",
    "Use disjoint cell classes. No added bands in NLR. Absent percentages stay absent. No disease cutoffs.",
    ages=ALL,
    kind=MATH,
    absolute_10e9_l=dict[str, float],
    nlr=float | None,
    reported_percent=float,
)
def differential(x: Differential) -> Data:
    total = fsum(x.percentages.values())
    require(total <= 100, "Overlapping differential")
    counts = {k: x.wbc_10e9_l * v / 100 for k, v in x.percentages.items()}
    ratio = (
        counts["neutrophils"] / counts["lymphocytes"]
        if "neutrophils" in counts and counts.get("lymphocytes")
        else None
    )
    return dict(absolute_10e9_l=counts, nlr=ratio, reported_percent=total)


class Anion(Contract):
    sodium_mmol_l: Positive
    chloride_mmol_l: Positive
    bicarbonate_mmol_l: Nonnegative


@register(
    "anion-gap",
    "sodium-only",
    "merck-anion",
    "Na − (Cl + HCO₃), in mmol/L.",
    "Same serum draw, excludes potassium. No albumin correction or interpretation.",
    ages=ALL,
    kind=MATH,
    gap_mmol_l=float,
)
def anion(x: Anion) -> Data:
    return dict(gap_mmol_l=x.sodium_mmol_l - (x.chloride_mmol_l + x.bicarbonate_mmol_l))


class Osmolality(Contract):
    sodium_mmol_l: Positive
    glucose_mg_dl: Nonnegative
    bun_mg_dl: Nonnegative
    ethanol_mg_dl: Nonnegative
    measured_mosm_kg: Positive | None = None


@register(
    "serum-osmolality",
    "ucsf-osmolality",
    "ucsf-osm",
    "2 Na + glucose/18 + BUN/2.8 + ethanol/4.6. Gap = measured − calculated.",
    "Explicit ethanol required. Zero denotes confirmed absence. Same draw. Formula-specific estimate in mOsm/kg.",
    ages=ALL,
    calculated_mosm_kg=float,
    gap_mosm_kg=float | None,
)
def osm(x: Osmolality) -> Data:
    v = 2 * x.sodium_mmol_l + x.glucose_mg_dl / 18 + x.bun_mg_dl / 2.8 + x.ethanol_mg_dl / 4.6
    return dict(
        calculated_mosm_kg=v, gap_mosm_kg=None if x.measured_mosm_kg is None else x.measured_mosm_kg - v
    )


class Fibrosis(Contract):
    age_years: Adult
    ast_u_l: Positive
    platelets_10e9_l: Positive
    population: Literal["chronic_hcv", "masld"]
    acute_illness: Literal[False]
    alt_u_l: Positive


@register(
    "fib-4",
    "fibrosis-4",
    "uw-fibrosis aasld-fib4",
    "Age × AST / (platelets × √ALT).",
    "Stable adults with chronic HCV or MASLD. Less reliable below 35 and above 65. No fibrosis stage or clinical cutoffs.",
    kind="published_score",
    score=float,
    age_caution=bool,
)
def fib(x: Fibrosis) -> Data:
    caution = not 35 <= x.age_years <= 65
    return dict(
        score=x.age_years * x.ast_u_l / (x.platelets_10e9_l * sqrt(x.alt_u_l)),
        age_caution=caution,
        _warnings=[
            "Age affects FIB-4 interpretation for this result. Review the age-specific limitations."
        ]
        if caution
        else [],
    )


class Apri(Contract):
    age_years: Adult
    population: Literal["chronic_hcv"]
    ast_u_l: Positive
    ast_uln_u_l: Positive
    platelets_10e9_l: Positive


@register(
    "apri",
    "ast-platelet-ratio",
    "uw-fibrosis",
    "100 × (AST / local AST upper limit) / platelets.",
    "Adults with chronic HCV. Use the reporting laboratory's AST upper limit. No fibrosis classification.",
    kind="published_score",
    score=float,
)
def apri(x: Apri) -> Data:
    return dict(score=100 * x.ast_u_l / x.ast_uln_u_l / x.platelets_10e9_l)


class Gmi(Contract):
    age_years: Adult
    mean_sensor_mg_dl: Positive
    coverage_percent: Annotated[float, Field(ge=70, le=100)]
    window_days: Annotated[int, Field(ge=14, le=90)]


@register(
    "glucose-management-indicator",
    "bergenstal-2018",
    "gmi-2018 gmi-consensus cgm-consensus",
    "GMI (%) = 3.31 + 0.02392 × mean sensor glucose (mg/dL).",
    "Adults using CGM. Require at least 70% coverage and a 14–90 day reporting window. GMI can differ substantially from laboratory HbA1c.",
    gmi_percent=float,
)
def gmi(x: Gmi) -> Data:
    return dict(gmi_percent=3.31 + 0.02392 * x.mean_sensor_mg_dl)


class Apo(Contract):
    apob_g_l: Nonnegative
    apoa1_g_l: Positive


@register(
    "apolipoprotein-ratio",
    "apo-b-a1",
    "interheart",
    "Apolipoprotein B divided by apolipoprotein A1 in the same mass units.",
    "Descriptive ratio only. No risk threshold or probability.",
    ages=ALL,
    kind=MATH,
    ratio=float,
)
def apo(x: Apo) -> Data:
    return dict(ratio=x.apob_g_l / x.apoa1_g_l)
