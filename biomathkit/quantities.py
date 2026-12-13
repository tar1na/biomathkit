"""Canonical amounts. Qualifiers distinguish chemical forms and nested nutrients."""

from math import fsum
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .core import Contract, Nonnegative, Positive, require

NUTRIENTS = {
    f"{name}_{unit}": unit
    for unit, names in {
        "kcal": "energy",
        "g": "protein fat available_carbohydrate total_carbohydrate fiber natural_fiber sugar added_sugar free_sugar saturated_fat monounsaturated_fat polyunsaturated_fat trans_fat omega3 omega6 ala linoleic_acid alcohol water polyols erythritol starch organic_acids salatrims salt leucine isoleucine lysine methionine cysteine threonine histidine valine phenylalanine tyrosine tryptophan arginine glycine alanine glutamine aspartic_acid glutamic_acid proline serine asparagine",
        "mg": "sodium potassium magnesium calcium iron zinc manganese phosphorus chloride fluoride vitamin_c vitamin_e thiamin riboflavin niacin niacin_ne pantothenic_acid vitamin_b6 choline cholesterol caffeine epa dha dpa",
        "iu": "vitamin_a",
        "mcg": "copper total_folate vitamin_a_re lycopene lutein_zeaxanthin vitamin_a_rae retinol beta_carotene alpha_carotene beta_cryptoxanthin vitamin_d vitamin_k vitamin_b12 biotin food_folate folic_acid folate_dfe selenium iodine chromium molybdenum",
    }.items()
    for name in names.split()
}
type Amounts = dict[str, Nonnegative | None]
type Values = dict[str, float | None]
Identifier = Annotated[str, Field(pattern=r"^[a-zA-Z0-9._-]{1,64}$")]
Keys = Annotated[list[str], Field(min_length=1, max_length=len(NUTRIENTS))]


def check_keys(keys: list[str]) -> None:
    require(
        bool(keys) and len(keys) == len(set(keys)) and set(keys) <= NUTRIENTS.keys(),
        "Use unique nutrient identifiers from the catalog",
    )


class Portion(Contract):
    weight_g: Positive
    basis: Literal["per_100g", "consumed"]
    nutrients: Amounts
    estimated: bool = False

    @model_validator(mode="after")
    def check(self) -> Self:
        check_keys(list(self.nutrients))
        return self

    def amounts(self, grams: float | None = None) -> Values:
        factor = (self.weight_g if grams is None else grams) / (
            100 if self.basis == "per_100g" else self.weight_g
        )
        return {k: None if v is None else v * factor for k, v in self.nutrients.items()}


class Item(Portion):
    id: Identifier


def total(values: list[Values], key: str) -> float:
    return fsum(row[key] or 0.0 for row in values if key in row)


# Only compute totals when all component nutrients are present.
COMPONENTS = {
    "epa_dha_mg": ["epa_mg", "dha_mg"],
    "essential_amino_acids_g": [
        a + "_g"
        for a in (
            "histidine",
            "isoleucine",
            "leucine",
            "lysine",
            "methionine",
            "phenylalanine",
            "threonine",
            "tryptophan",
            "valine",
        )
    ],
}


def combined(values: Values) -> Values:
    return {
        k: fsum(values[c] or 0 for c in parts) if all(values.get(c) is not None for c in parts) else None
        for k, parts in COMPONENTS.items()
        if any(c in values for c in parts)
    }
