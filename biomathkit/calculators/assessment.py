"""Descriptive comparisons for one nutrient at a time, keeping source scopes separate."""

from math import fsum
from statistics import fmean
from typing import Annotated, Literal

from pydantic import Field

from ..core import Data, Nonnegative, require, table
from ..registry import register
from .nutrition import LifeStage

# Reference row names, including the chemical basis used in the published tables.
ROWS = {
    "calcium_mg": "Calcium mg/day",
    "magnesium_mg": "Magnesium mg/day",
    "zinc_mg": "Zinc mg/day",
    "iron_mg": "Iron mg/day",
    "copper_mcg": "Copper μg/day",
    "selenium_mcg": "Selenium μg/day",
    "iodine_mcg": "Iodine μg/day",
    "manganese_mg": "Manganese mg/day",
    "phosphorus_mg": "Phosphorus mg/day",
    "potassium_mg": "Potassium mg/day",
    "sodium_mg": "Sodium mg/day",
    "chloride_mg": "Chloride mg/day",
    "fluoride_mg": "Fluoride mg/day",
    "folate_dfe_mcg": "Folate μg/day (DFE)",
    "folic_acid_mcg": "Folate μg/day (DFE)",
    "vitamin_a_rae_mcg": "Vitamin A",
    "retinol_mcg": "Vitamin A",
    "vitamin_d_mcg": "Vitamin D",
    "vitamin_e_mg": "Vitamin E",
    "vitamin_k_mcg": "Vitamin K",
    "vitamin_b6_mg": "Vitamin B6 mg/day",
    "vitamin_b12_mcg": "Vitamin B12 μg/day",
    "vitamin_c_mg": "Vitamin C mg/day",
    "niacin_ne_mg": "Niacin mg/day (NE)",
    "niacin_mg": "Niacin mg/day (NE)",
    "thiamin_mg": "Thiamin mg/day",
    "riboflavin_mg": "Riboflavin mg/day",
    "choline_mg": "Choline mg/day",
    "biotin_mcg": "Biotin μg/day",
    "pantothenic_acid_mg": "Pantothenic Acid mg/day",
    "fiber_g": "Total Fibre",
    "protein_g": "Total Protein",
    "available_carbohydrate_g": "Carbohydrate (Digestible)",
    "ala_g": "α-linolenic Acid (n-3)",
    "linoleic_acid_g": "Linoleic Acid (n-6)",
}
REFS = "dri-tables dri-assessment efsa-d efsa-mg efsa-ul"


class Intake(LifeStage):
    nutrient: str
    profile: Literal["us_canada", "efsa"] = "us_canada"

    def reference(self) -> dict[str, float]:
        group = self.group()
        if self.profile == "efsa":
            require(self.months >= 216, "Adult reference only")
            require(self.nutrient in {"vitamin_d_mcg", "magnesium_mg"}, "Unsupported EFSA reference")
            if self.nutrient == "vitamin_d_mcg":
                return {"AI": 15.0, "UL": 100.0}
            return {"AI": 350.0 if self.sex == "male" else 300.0, "UL": 250.0}
        require(self.nutrient in ROWS, "Unsupported dietary reference")
        row = table("dri")[group].get(ROWS[self.nutrient], {})
        return {
            key.split()[0]: float(value)
            for key, value in row.items()
            if "IU" not in key and "/kg" not in key and key.split()[0] in {"EAR", "AI", "RDA", "UL"}
        }


def intake_targets(x: Intake) -> dict[str, float]:
    require(
        x.nutrient not in {"folic_acid_mcg", "retinol_mcg", "niacin_mg"},
        "Use DFE, RAE or NE for intake comparisons",
    )
    limits = x.reference()
    targets = {k: v for k, v in limits.items() if k != "UL"}
    require(bool(targets), "No intake reference for this stage")
    return targets


class Observed(Intake):
    daily: Annotated[list[Nonnegative], Field(min_length=1, max_length=366)]


@register(
    "nutrient-adequacy",
    "recorded-intake",
    REFS,
    "Mean of complete daily totals and ratio to each applicable EAR, AI or RDA in the same unit.",
    "Observed intake only. A value below an AI cannot establish inadequacy. EFSA supports adults for magnesium and vitamin D.",
    ages=(0, 125),
    kind="guideline_comparison",
    nutrient=str,
    profile=str,
    days=int,
    mean=float,
    targets=dict[str, float],
    percent_of_reference=dict[str, float],
)
def adequacy(x: Observed) -> Data:
    targets = intake_targets(x)
    mean = fmean(x.daily)
    return dict(
        nutrient=x.nutrient,
        profile=x.profile,
        days=len(x.daily),
        mean=mean,
        targets=targets,
        percent_of_reference={k: 100 * mean / v for k, v in targets.items()},
    )


def exposure_warnings(ul: float | None, exceeded: bool) -> list[str]:
    if ul is None:
        return ["No applicable upper limit was available. Exposure could not be compared."]
    if exceeded:
        return ["The compared intake exceeds the applicable upper limit on at least one day."]
    return []


def exposure_reference(x: Intake) -> tuple[float | None, str]:
    require(
        x.nutrient not in {"folate_dfe_mcg", "vitamin_a_rae_mcg", "niacin_ne_mg"},
        "Use the specific form for a UL",
    )
    ul = x.reference().get("UL")
    scope = "all_sources"
    if x.nutrient == "magnesium_mg" and x.profile == "us_canada":
        scope = "supplements"
    elif x.nutrient in {"niacin_mg", "vitamin_e_mg", "folic_acid_mcg", "magnesium_mg"}:
        scope = "added_and_supplemental"
    return ul, scope


class Exposure(Intake):
    food: Nonnegative
    fortified: Nonnegative
    supplements: Annotated[list[Nonnegative], Field(max_length=100)]


@register(
    "supplement-exposure",
    "daily-exposure",
    REFS,
    "Sum separate daily sources. Compare only the forms and sources covered by the applicable upper limit.",
    "Habitual daily exposure. No UL means no comparison. Use preformed retinol, synthetic folic acid or added niacin where relevant. EFSA magnesium covers added dissociable salts and MgO including water.",
    ages=(0, 125),
    kind="guideline_comparison",
    nutrient=str,
    profile=str,
    total=float,
    compared=float,
    scope=str,
    ul=float | None,
    above_ul=bool | None,
)
def exposure(x: Exposure) -> Data:
    ul, scope = exposure_reference(x)
    pills = fsum(x.supplements)
    added = fsum([x.fortified, pills])
    full = fsum([x.food, added])
    value = full if scope == "all_sources" else added if scope == "added_and_supplemental" else pills
    return dict(
        nutrient=x.nutrient,
        profile=x.profile,
        total=full,
        compared=value,
        scope=scope,
        ul=ul,
        above_ul=None if ul is None else value > ul,
        _warnings=exposure_warnings(ul, ul is not None and value > ul),
    )
