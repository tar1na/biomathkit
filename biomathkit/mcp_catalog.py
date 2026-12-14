"""MCP discovery vocabulary. Calculation schemas and numerical rules stay in REGISTRY."""

import re
from collections import Counter
from dataclasses import dataclass
from functools import cache
from math import log
from typing import Literal

from .core import Data
from .registry import REGISTRY, Method

Mode = Literal["grouped", "full", "compact", "search"]


@dataclass(frozen=True)
class Group:
    name: str
    description: str
    methods: dict[str, str]


GROUPS = (
    Group(
        "convert_lab_units",
        "Convert a single lab result between units. Preserve bounds and reference intervals. Use analyze_lab_panel for a draw.",
        {
            "lab-conversion": "Convert lab units for a single biomarker, including glucose, cholesterol, triglycerides, creatinine, vitamin D and HbA1c NGSP/IFCC. Supply analyte, value, unit, target and any comparator.",
            "concentration": "Simple two-way mg/dL and mmol/L conversion for exact glucose, cholesterol or triglyceride values when the opposite unit is implied.",
        },
    ),
    Group(
        "analyze_lab_panel",
        "Normalize a mixed-unit panel and flag inconsistencies, or import a de-identified FHIR observation.",
        {
            "lab-panel": "Normalize a blood test panel, check conflicts and prepare inputs for a specific calculator. Preserve the sample ID.",
            "fhir-observation": "Import one numeric FHIR R4 observation using a trusted LOINC and UCUM binding.",
        },
    ),
    Group(
        "calculate_lipids",
        "Estimate LDL or non-HDL cholesterol in mg/dL, select a divisor or calculate measured lipid ratios.",
        {
            "lipid-panel": "Estimate LDL cholesterol using an explicit equation (martin-hopkins, sampson or friedewald). Omit equation for non-HDL. Returns the Martin–Hopkins divisor.",
            "friedewald": "Standalone Friedewald LDL and VLDL estimate for a fasting adult with fasting triglycerides below 400 mg/dL.",
            "lipid-ratios": "Ratios using measured total cholesterol, LDL or triglycerides divided by HDL. No LDL estimation.",
            "apolipoprotein-ratio": "Apolipoprotein B to A1 ratio (ApoB/ApoA1).",
        },
    ),
    Group(
        "calculate_kidney_function",
        "Estimate indexed kidney filtration from blood markers or albumin-to-creatinine ratio from spot urine.",
        {
            "egfr": "Adult kidney function, glomerular filtration rate (eGFR) using CKD-EPI 2021 from serum creatinine, optionally with cystatin C. Ages 18 and up.",
            "egfr-u25": "Pediatric kidney function, glomerular filtration rate using CKiD U25 eGFR for ages 1 through 25 with CKD, using creatinine and height, cystatin C or both.",
            "urine-acr": "Spot urine albumin to creatinine ratio (UACR). Use the same urine sample.",
        },
    ),
    Group(
        "calculate_blood_markers",
        "Calculate iron, protein, blood count, liver fibrosis or electrolyte indices from a single draw.",
        {
            "iron-panel": "Calculate transferrin saturation and total iron binding capacity (TIBC) from serum iron and TIBC or UIBC.",
            "protein-panel": "Serum globulin and albumin to globulin ratio.",
            "red-cell-indices": "Red blood cell indices MCV, MCH and MCHC from hemoglobin, hematocrit and RBC count.",
            "white-cell-differential": "Absolute white cell counts and neutrophil to lymphocyte ratio (NLR) from WBC and differential percentages.",
            "anion-gap": "Serum anion gap excluding potassium.",
            "serum-osmolality": "Calculated serum osmolality and optional osmolal gap. Confirm ethanol explicitly.",
            "fib-4": "FIB-4 liver fibrosis score for stable adults with chronic HCV or MASLD.",
            "apri": "AST to platelet ratio index for chronic hepatitis C using the lab AST upper limit.",
        },
    ),
    Group(
        "calculate_glucose_metabolism",
        "Fasting insulin indices, glycated hemoglobin, glucose sensor summaries and diabetes risk scores.",
        {
            "homa1": "Homeostasis model assessment (HOMA-IR, HOMA1) for insulin resistance, sensitivity and beta cell function from fasting glucose and insulin.",
            "quicki": "Quantitative insulin sensitivity check index (QUICKI) from fasting glucose and insulin.",
            "estimated-average-glucose": "Estimate average glucose (eAG) from measured HbA1c percent using ADAG.",
            "glucose-management-indicator": "Glucose management indicator (GMI) from mean CGM sensor glucose and coverage.",
            "glucose-monitoring": "Time in range and glucose variability from a continuous glucose monitoring (CGM) series.",
            "ada-risk": "American Diabetes Association diabetes risk questionnaire score.",
            "findrisc": "Finnish diabetes risk score (FINDRISC).",
            "metabolic-criteria": "Metabolic syndrome components using harmonized criteria.",
        },
    ),
    Group(
        "calculate_body_composition",
        "Adult body measurements and body composition. Use calculate_child_growth for growth percentiles and pediatric BMI.",
        {
            "bmi": "Body mass index (BMI) for ages 20 and up from height and weight.",
            "body-surface-area": "Body surface area (BSA) using Mosteller.",
            "fat-free-mass-index": "Fat-free mass index (FFMI).",
            "body-shape": "Body shape indices ABSI, BRI and conicity.",
            "waist-ratios": "Waist to hip or waist to height ratio.",
            "body-adiposity-index": "Body adiposity index (BAI).",
            "lean-body-mass": "Lean body mass using Boer.",
            "body-fat": "Body fat percentage from circumference measurements.",
            "reference-weight": "Devine reference body weight.",
        },
    ),
    Group(
        "calculate_energy",
        "Estimate resting energy, daily expenditure or dietary energy needs.",
        {
            "resting-energy": "Resting metabolic rate (RMR) or basal energy estimate. Specify the equation.",
            "tdee": "Total daily energy expenditure (TDEE) using basal metabolic rate and physical activity level (BMR × PAL).",
            "energy-requirement": "Estimated energy requirement (EER) by age and life stage using DRI 2023.",
        },
    ),
    Group(
        "calculate_nutrition",
        "Diet quality, daily nutrient targets, intake summaries and caffeine exposure. Use calculate_sleep for caffeine near bedtime.",
        {
            "dietary-reference": "Dietary reference intake (DRI) lookup by nutrient, age and sex.",
            "nutrient-adequacy": "Compare daily nutrient intake with the dietary reference.",
            "macronutrients": "Convert calorie targets into carbohydrate, fat and protein grams from macro percentages.",
            "free-sugars": "Free sugar intake limits as a fraction of energy.",
            "protein-requirement": "EFSA daily protein requirement using reference weight and life stage.",
            "fiber-density": "Dietary fiber density per unit of energy.",
            "fruit-vegetable-intake": "Compare fruit and vegetable intake with the WHO age-specific minimum.",
            "healthy-eating-index": "Healthy Eating Index (HEI-2020) for ages 2 years and older (24 months and up).",
            "healthy-eating-index-toddler": "Healthy Eating Index for toddlers (HEI-Toddlers-2020) aged 12 to under 24 months.",
            "nordic-diet-adherence": "Nordic diet adherence using recorded food groups.",
            "who-diet-adherence": "WHO diet adherence across dietary components.",
            "dietary-intake-summary": "Summarize multiple days of recorded dietary intake.",
            "caffeine-exposure": "Daily caffeine exposure and single occasion intake compared with EFSA limits. Combine simultaneous doses.",
        },
    ),
    Group(
        "calculate_food_and_recipes",
        "Calculate meal totals, servings, recipes and cooking changes using supplied food data.",
        {
            "food-portion": "Scale nutrient values to one edible food portion.",
            "edible-portion": "Convert purchased weight into edible portion weight.",
            "portion-conversion": "Convert quantities to gram weight or servings using supplied density or serving size.",
            "meal-nutrients": "Sum nutrients across meal ingredients while preserving missing values.",
            "meal-energy": "Meal calories from carbohydrate, protein and fat using general Atwater factors.",
            "glycemic-load": "Glycemic load from food glycemic index and available carbohydrate.",
            "nutrient-coverage": "Fraction of meal weight with known nutrient values.",
            "nutrient-density": "Nutrient density per weight or energy.",
            "food-label-energy": "EU food label energy from nutrient amounts.",
            "cooking-yield": "Cooking yield from raw and cooked weights.",
            "nutrient-retention": "Nutrient amounts after cooking using retention factors.",
            "recipe-nutrients": "Recipe nutrients per serving after cooking.",
            "food-substitution": "Compare original and alternative foods for a substitution.",
        },
    ),
    Group(
        "calculate_supplements",
        "Convert nutrient forms and mineral compounds or combine daily doses. Use convert_lab_units for blood concentrations.",
        {
            "supplement-exposure": "Compare combined supplement, fortified food and dietary exposure with an applicable upper limit.",
            "daily-intake": "Total daily intake per kilogram of body weight across sources.",
            "mineral-equivalents": "Convert mineral compound mass to elemental mass, mmol or mEq with explicit hydration.",
            "nutrient-conversion": "Convert nutrition and supplement units including vitamin A, D and E IU, folate DFE, niacin, energy and EU label salt.",
            "salt-sodium": "Convert pure sodium chloride mass and elemental sodium by molecular weight.",
        },
    ),
    Group(
        "calculate_cardiovascular",
        "Blood pressure, electrocardiogram, heart rate, exercise and cardiovascular risk.",
        {
            "blood-pressure": "Blood pressure categories by age and pediatric reference where applicable.",
            "heart-rate-variability": "Heart rate variability (HRV) time-domain metrics from NN intervals.",
            "qtc": "Corrected QT interval (QTc) from ECG QT and RR intervals.",
            "ankle-brachial-index": "Ankle brachial index (ABI) from arm and ankle pressures.",
            "aortic-valve-area": "Aortic valve area from the continuity equation.",
            "target-heart-rate": "Target heart rate and exercise intensity zones.",
            "six-minute-walk": "Six minute walk test distance compared with a reference estimate.",
            "framingham-cvd": "Framingham ten-year cardiovascular disease risk.",
            "physical-activity-adherence": "Weekly physical activity and strength training compared with WHO recommendations.",
        },
    ),
    Group(
        "calculate_sleep",
        "Sleep regularity, variability and caffeine consumed before bedtime.",
        {
            "sleep-variability": "Variation in bedtime, wake time and sleep duration across nights using circular clock statistics.",
            "sleep-regularity-index": "Sleep regularity index (SRI) from epoch-level sleep and wake states.",
            "caffeine-timing": "Evening caffeine before bed, using dose timestamps and the pre-bedtime window. No daily limit comparison.",
        },
    ),
    Group(
        "calculate_child_growth",
        "Pediatric growth percentiles and z-scores from WHO or CDC references.",
        {
            "bmi-for-age": "Child and adolescent body mass index (BMI) for age and sex, under 20 years. Check reference eligibility.",
            "height-for-age": "Child length or height for age.",
            "weight-for-age": "Child weight for age.",
            "head-circumference-for-age": "Pediatric head circumference for age.",
            "weight-for-length-height": "Child weight for length or height.",
        },
    ),
    Group(
        "calculate_biomarker_trends",
        "Compare measurements over time or calculate aging and frailty indices.",
        {
            "measurement-trend": "Changes over time in comparable measurements, rolling statistics, relative change, slopes and variability.",
            "reference-change": "Reference change value (RCV) using analytical and biological variation coefficients.",
            "phenoage": "Phenotypic age (PhenoAge) from blood chemistry.",
            "kdm": "Klemera–Doubal method (KDM) biological age using externally fitted markers.",
            "frailty-index": "Frailty index from recorded deficits.",
        },
    ),
    Group(
        "optimize_diet",
        "Use the optimization extra to solve a constrained food allocation.",
        {
            "diet-optimization": "Optimize one daily diet for minimum cost or changes to food quantities.",
            "meal-plan-optimization": "Plan meals for a week or multiple days with meal slots and serving constraints.",
        },
    ),
)

HINTS = {
    "verify-answer": "Recompute an original calculation and verify a proposed number, unit and qualifier."
}
ROUTES = {"verify-answer": "verify_answer"}
for group in GROUPS:
    for slug, hint in group.methods.items():
        if slug in ROUTES:
            raise RuntimeError(f"Duplicate MCP route for {slug}")
        ROUTES[slug] = group.name
        HINTS[slug] = hint


def method_name(spec: Method) -> str:
    return spec.slug.replace("-", "_")


# Convenient panel selectors all use the same validated lipid-panel implementation.
PANEL_CHOICES: dict[str, str | None] = {
    "martin_hopkins": "martin-hopkins",
    "sampson": "sampson",
    "non_hdl": None,
}


def signature(spec: Method) -> str:
    """A plain text signature keeps even clients with limited schema support usable."""
    fields = spec.request.model_fields
    args = []
    age = (
        {"age_years", "age_months", "age_days", "birth_date", "measurement_date"}
        if "age_days" in fields
        else set()
    )
    if age:
        args.append("one age: age_years|age_months|age_days|birth_date+measurement_date")
    for name, field in fields.items():
        if name in age:
            continue
        args.append(name + ("" if field.is_required() else "?"))
    return method_name(spec) + "(" + ", ".join(args) + ")"


def tool_name(spec: Method, mode: Mode) -> str:
    if mode == "full":
        return method_name(spec)
    if mode == "grouped" or (mode == "compact" and spec.slug in {"lab-conversion", "verify-answer"}):
        return ROUTES[spec.slug]
    return "calculate"


def describe(spec: Method, mode: Mode, *, include_schema: bool) -> Data:
    tool = tool_name(spec, mode)
    selectors = {}
    if tool == "calculate":
        selectors["calculator"] = spec.slug
    elif mode == "grouped" and spec.slug != "verify-answer":
        selectors["method"] = method_name(spec)
    result: Data = dict(
        calculator=spec.slug,
        tool=tool,
        selectors=selectors,
        purpose=HINTS[spec.slug],
        signature=signature(spec),
        method=spec.method,
        method_version=spec.version,
        min_years=spec.lower,
        max_years_exclusive=spec.upper,
        limitations=spec.limitation,
        references=spec.references,
    )
    if include_schema:
        result["input_schema"] = spec.request.model_json_schema()
    return result


_STOP = frozenset(
    "a an and are as at by calculate calculation calculator check for from how i in is my of on or the to using what with years year age old month months function index estimate".split()
)


def explicit_age(query: str) -> set[float]:
    """Only explicit age phrases can narrow discovery. Never fill calculation inputs."""
    phrases = re.findall(r"(?<![.\d-])(\d{1,4}(?:\.\d+)?)[ -]+(year|month)s?[ -]+old\b", query, re.I)
    return {float(n) / (12 if unit.lower() == "month" else 1) for n, unit in phrases}


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - _STOP


@cache
def index() -> tuple[dict[str, tuple[set[str], set[str], set[str]]], dict[str, float]]:
    from .lab_units import LABS

    docs = {}
    counts: Counter[str] = Counter()
    for slug, spec in REGISTRY.items():
        name = tokens(slug)
        hints = tokens(HINTS[slug] + " " + spec.method)
        fields = tokens(" ".join(spec.request.model_fields))
        if slug == "lab-conversion":
            fields.update(tokens(" ".join(LABS)))
        docs[slug] = (name, hints, fields)
        counts.update(name | hints | fields)
    return docs, {word: log(1 + len(docs) / n) for word, n in counts.items()}


def search(
    query: str, age_years: float | None, limit: int, population: str | None = None
) -> list[Method]:
    """Deterministic local retrieval. Only explicit ages restrict eligibility."""
    normalized = query.lower().strip().replace("_", "-")
    terms = tokens(query)
    docs, weights = index()
    matches = []
    for slug, spec in REGISTRY.items():
        if not spec.supports(population):
            continue
        if age_years is not None and not spec.lower <= age_years < spec.upper:
            continue
        if slug == normalized:
            return [spec]
        name, hints, fields = docs[slug]
        score = sum(
            weights.get(t, 0) * (3 if t in name else 2 if t in hints else 1 if t in fields else 0)
            for t in sorted(terms)
        )
        if spec.method == normalized:
            score += 20
        if name and name <= terms:
            score += 6
        if score > 0:
            matches.append((-score, slug))
    # Avoid padding the results with incidental single-word matches.
    ranked = sorted(matches)
    return [REGISTRY[slug] for negative, slug in ranked[:limit] if negative <= ranked[0][0] / 3]
