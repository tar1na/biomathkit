"""Food arithmetic on caller-supplied values. Keep all intermediate precision."""

from math import fsum
from typing import Annotated, Literal

from pydantic import Field

from ..core import Contract, Data, Nonnegative, Percent, Positive, require, table
from ..quantities import Amounts, Item, Keys, Portion, Values, check_keys, combined, total
from ..registry import register

ALL = (0, 125)
MATH = "arithmetic"
PARTIAL = "Null totals indicate missing contributions. Coverage describes reported weight, not accuracy."


def scaled(row: Values, scale: float) -> Values:
    return {k: None if v is None else v * scale for k, v in row.items()}


@register(
    "food-portion",
    "edible-weight",
    "usda-portion",
    "Amount = value per 100 g × edible grams / 100. Consumed values pass through.",
    "Supply edible weight in the same preparation state as the nutrient data.",
    ages=ALL,
    kind=MATH,
    amounts=Values,
)
def portion(x: Portion) -> Data:
    return dict(
        amounts=x.amounts(),
        _missing=[k for k, v in x.nutrients.items() if v is None],
        _estimated=["portion"] if x.estimated else [],
        _notes=["The portion size was estimated."] if x.estimated else [],
    )


class Edible(Contract):
    purchased_g: Positive
    edible_percent: Percent


@register(
    "edible-portion",
    "edible-fraction",
    "usda-portion",
    "Edible grams = purchased grams × edible percent / 100.",
    "Use an externally verified fraction for this preparation.",
    ages=ALL,
    kind=MATH,
    edible_g=float,
    refuse_g=float,
)
def edible(x: Edible) -> Data:
    mass = x.purchased_g * (x.edible_percent / 100)
    return dict(edible_g=mass, refuse_g=x.purchased_g - mass)


class Measure(Contract):
    quantity: Positive
    unit: Literal["serving", "ml", "g"]
    serving_g: Positive | None = None
    density_g_ml: Positive | None = None


@register(
    "portion-conversion",
    "mass-equivalents",
    "fndds-2023",
    "Mass = portions × portion weight or volume × density. Divide mass by the same factors for inverse measures.",
    "Supply food-specific conversion factors. No assumed density.",
    ages=ALL,
    kind=MATH,
    weight_g=float,
    servings=float | None,
    volume_ml=float | None,
)
def convert_portions(x: Measure) -> Data:
    factor = {"serving": x.serving_g, "ml": x.density_g_ml, "g": 1.0}[x.unit]
    if factor is None:
        raise ValueError("Missing portion weight or density")
    g = factor * x.quantity
    return dict(
        weight_g=g,
        servings=g / x.serving_g if x.serving_g else None,
        volume_ml=g / x.density_g_ml if x.density_g_ml else None,
    )


class Equivalent(Contract):
    amount: Nonnegative
    conversion: Literal[
        "retinol_to_re",
        "beta_carotene_to_re",
        "other_provitamin_a_carotenoids_to_re",
        "retinol_iu_to_rae",
        "supplement_beta_carotene_iu_to_rae",
        "food_beta_carotene_iu_to_rae",
        "food_alpha_carotene_iu_to_rae",
        "food_beta_cryptoxanthin_iu_to_rae",
        "natural_vitamin_e_iu_to_mg",
        "synthetic_vitamin_e_iu_to_mg",
        "natural_vitamin_e_mg_to_iu",
        "synthetic_vitamin_e_mg_to_iu",
        "kcal_to_kj",
        "kj_to_kcal",
        "mj_to_kcal",
        "kcal_to_mj",
        "mj_to_kj",
        "kj_to_mj",
        "salt_to_sodium",
        "sodium_to_salt",
        "vitamin_d_iu_to_mcg",
        "vitamin_d_mcg_to_iu",
        "retinol_to_rae",
        "food_beta_carotene_to_rae",
        "supplement_beta_carotene_to_rae",
        "alpha_carotene_to_rae",
        "beta_cryptoxanthin_to_rae",
        "food_folate_to_dfe",
        "folic_acid_with_food_to_dfe",
        "folic_acid_fasting_to_dfe",
        "tryptophan_to_ne",
        "niacin_to_ne",
        "g_to_mg",
        "mg_to_g",
        "mg_to_mcg",
        "mcg_to_mg",
    ]


# Source units for forms are mcg except niacin and tryptophan (mg), salt (g), sodium (mg).
CONVERSIONS = {
    "retinol_to_re": (1, "mcg RE"),
    "beta_carotene_to_re": (0.16666666666666666, "mcg RE"),
    "other_provitamin_a_carotenoids_to_re": (0.08333333333333333, "mcg RE"),
    "retinol_iu_to_rae": (0.3, "mcg RAE"),
    "supplement_beta_carotene_iu_to_rae": (0.3, "mcg RAE"),
    "food_beta_carotene_iu_to_rae": (0.05, "mcg RAE"),
    "food_alpha_carotene_iu_to_rae": (0.025, "mcg RAE"),
    "food_beta_cryptoxanthin_iu_to_rae": (0.025, "mcg RAE"),
    "natural_vitamin_e_iu_to_mg": (0.67, "mg"),
    "synthetic_vitamin_e_iu_to_mg": (0.45, "mg"),
    "natural_vitamin_e_mg_to_iu": (1.4925373134328357, "IU"),
    "synthetic_vitamin_e_mg_to_iu": (2.2222222222222223, "IU"),
    "kcal_to_kj": (4.184, "kJ"),
    "kj_to_kcal": (0.2390057361376673, "kcal"),
    "mj_to_kcal": (239.0057361376673, "kcal"),
    "kcal_to_mj": (0.004184, "MJ"),
    "mj_to_kj": (1000, "kJ"),
    "kj_to_mj": (0.001, "MJ"),
    "salt_to_sodium": (400.0, "mg"),
    "sodium_to_salt": (0.0025, "g"),
    "vitamin_d_iu_to_mcg": (0.025, "mcg"),
    "vitamin_d_mcg_to_iu": (40.0, "IU"),
    "retinol_to_rae": (1.0, "mcg RAE"),
    "food_beta_carotene_to_rae": (1 / 12, "mcg RAE"),
    "supplement_beta_carotene_to_rae": (0.5, "mcg RAE"),
    "alpha_carotene_to_rae": (1 / 24, "mcg RAE"),
    "beta_cryptoxanthin_to_rae": (1 / 24, "mcg RAE"),
    "food_folate_to_dfe": (1.0, "mcg DFE"),
    "folic_acid_with_food_to_dfe": (1 / 0.6, "mcg DFE"),
    "folic_acid_fasting_to_dfe": (2.0, "mcg DFE"),
    "tryptophan_to_ne": (1 / 60, "mg NE"),
    "niacin_to_ne": (1.0, "mg NE"),
    "g_to_mg": (1000.0, "mg"),
    "mg_to_g": (0.001, "g"),
    "mg_to_mcg": (1000.0, "mcg"),
    "mcg_to_mg": (0.001, "mg"),
}


@register(
    "nutrient-conversion",
    "nutrient-equivalents",
    "eu-1169 ods-retinol ods-folate ods-niacin ods-vitd ods-e efsa-re nist-energy",
    "Multiply a single form by its conversion factor. EU label salt = sodium × 2.5 by mass.",
    "Use the form and unit in the rule. Default masses are mcg for folate and carotenoids, mg for niacin, tryptophan and sodium, g for salt. Thermochemical kcal. Never add equivalents to the source.",
    ages=ALL,
    version="1.1.0",
    kind=MATH,
    value=float,
    unit=str,
)
def convert(x: Equivalent) -> Data:
    factor, unit = CONVERSIONS[x.conversion]
    return dict(value=x.amount * factor, unit=unit)


class MealItems(Contract):
    items: Annotated[list[Item], Field(min_length=1, max_length=250)]
    keys: Keys | None = None


def aggregate(items: list[Item], rows: list[Values], keys: list[str] | None) -> Data:
    require(len({x.id for x in items}) == len(items), "Repeated item ID")
    names = sorted({k for row in rows for k in row}) if keys is None else keys
    check_keys(names)
    weight = fsum(x.weight_g for x in items)
    missing: list[str] = []
    amounts: Values = {}
    known: Values = {}
    coverage = {}
    for k in names:
        absent = [x.id for x, row in zip(items, rows, strict=True) if row.get(k) is None]
        present = fsum(x.weight_g for x, row in zip(items, rows, strict=True) if row.get(k) is not None)
        coverage[k] = present / weight
        known[k] = total(rows, k) if present else None
        amounts[k] = None if absent else known[k]
        missing.extend(f"{i}/{k}" for i in absent)
    estimated = [x.id for x in items if x.estimated]
    return dict(
        amounts=amounts,
        combined=combined(amounts),
        known=known,
        coverage=coverage,
        weight_g=weight,
        _missing=missing,
        _warnings=[
            "Some nutrient contributions are unknown. Treat known amounts as subtotals and check coverage."
        ]
        if missing
        else [],
        _estimated=estimated,
        _notes=["At least one portion size was estimated."] if estimated else [],
    )


SUM_FIELDS: Data = dict(
    amounts=Values, combined=Values, known=Values, coverage=dict[str, float], weight_g=float
)


@register(
    "meal-nutrients",
    "edible-meal",
    "usda-portion faorecipe",
    "Sum each nutrient after converting to consumed amounts. Missing ingredients produce null totals and known subtotals.",
    PARTIAL,
    ages=ALL,
    kind=MATH,
    **SUM_FIELDS,
)
def meal_totals(x: MealItems) -> Data:
    return aggregate(x.items, [i.amounts() for i in x.items], x.keys)


@register(
    "nutrient-coverage",
    "mass-coverage",
    "usda-portion",
    "Reported edible grams divided by total edible grams, independently for each requested nutrient.",
    PARTIAL,
    ages=ALL,
    kind="descriptive_statistic",
    coverage=dict[str, float],
    weight_g=float,
)
def coverage(x: MealItems) -> Data:
    return {k: v for k, v in meal_totals(x).items() if k not in ("known", "amounts", "combined")}


class Density(Portion):
    serving_g: Positive | None = None


@register(
    "nutrient-density",
    "edible-density",
    "usda-portion nnr-fibre",
    "Scale to 100 g, one supplied serving, 1,000 kcal or 1 MJ. One kcal = 4.184 kJ.",
    "Energy densities require positive reported energy. Units follow the nutrient identifier.",
    ages=ALL,
    kind=MATH,
    per_100g=Values,
    per_serving=Values | None,
    per_1000_kcal=Values | None,
    per_mj=Values | None,
)
def density(x: Density) -> Data:
    row = x.amounts()
    energy = row.get("energy_kcal")
    return dict(
        per_100g=x.amounts(100),
        per_serving=x.amounts(x.serving_g) if x.serving_g else None,
        per_1000_kcal=scaled(row, 1000 / energy) if energy else None,
        per_mj=scaled(row, 1000 / (4.184 * energy)) if energy else None,
        _missing=[k for k, v in row.items() if v is None],
        _estimated=["portion"] if x.estimated else [],
        _notes=["The portion size was estimated."] if x.estimated else [],
    )


class Label(Contract):
    available_carbohydrate_g: Nonnegative
    fat_g: Nonnegative
    protein_g: Nonnegative
    fiber_g: Nonnegative = 0
    polyols_g: Nonnegative = 0
    erythritol_g: Nonnegative = 0
    alcohol_g: Nonnegative = 0
    organic_acids_g: Nonnegative = 0
    salatrims_g: Nonnegative = 0


@register(
    "food-label-energy",
    "eu-annex-xiv",
    "eu-1169",
    "Sum the EU Annex XIV energy contributions separately in kcal and kJ.",
    "Enter mutually exclusive components. Exclude all polyols from carbohydrate, erythritol from polyols, and salatrims from fat. Omitted components mean zero.",
    ages=ALL,
    kind=MATH,
    kcal=float,
    kj=float,
)
def label(x: Label) -> Data:
    terms = [
        (x.available_carbohydrate_g + x.protein_g, 4, 17),
        (x.fat_g, 9, 37),
        (x.fiber_g, 2, 8),
        (x.polyols_g, 2.4, 10),
        (x.alcohol_g, 7, 29),
        (x.organic_acids_g, 3, 13),
        (x.salatrims_g, 6, 25),
    ]
    return dict(kcal=fsum(v * c for v, c, _ in terms), kj=fsum(v * j for v, _, j in terms))


class Yield(Contract):
    raw_g: Positive
    cooked_g: Positive


@register(
    "cooking-yield",
    "mass-yield",
    "faorecipe",
    "Yield = final edible grams / initial edible grams.",
    "Include all ingredients before cooking. Mass changes do not imply nutrient retention.",
    ages=ALL,
    kind=MATH,
    yield_factor=float,
    change_g=float,
)
def cooking(x: Yield) -> Data:
    return dict(yield_factor=x.cooked_g / x.raw_g, change_g=x.cooked_g - x.raw_g)


type Factors = dict[str, Annotated[float, Field(ge=0, le=1)]]


type Code = Annotated[str, Field(pattern=r"^[0-9]{4}$")]


class Retention(Contract):
    nutrients: Amounts
    retention: Factors | None = None
    retention_code: Code | None = None


def resolve(row: Values, factors: Factors | None, code: str | None) -> Factors:
    if code is None:
        return factors or {}
    require(factors is None, "Choose a USDA code or custom fractions")
    entry = table("retention").get(code)
    if entry is None:
        raise ValueError("Unknown preparation code")
    return {k: v for k, v in entry["factors"].items() if k in row}


def retained(row: Values, factors: Factors) -> Values:
    check_keys(list(row))
    require(factors.keys() <= row.keys(), "Unexpected retention key")
    return {k: v * factors[k] if v is not None and k in factors else None for k, v in row.items()}


@register(
    "nutrient-retention",
    "true-retention",
    "usda-retention faorecipe",
    "Retained quantity = original amount × USDA or caller-supplied retention fraction.",
    "Supply nutrient-specific fractions in [0,1] for the actual process. An unknown fraction gives a null result.",
    ages=ALL,
    kind=MATH,
    amounts=Values,
)
def retention(x: Retention) -> Data:
    require(x.retention is not None or x.retention_code is not None, "Supply retention factors or code")
    row = retained(x.nutrients, resolve(x.nutrients, x.retention, x.retention_code))
    return dict(amounts=row, _missing=[k for k, v in row.items() if v is None])


class Ingredient(Item):
    retention_code: Code | None = None
    preparation: Literal["raw", "as_served"]
    retention: Factors | None = None

    def final(self) -> Values:
        if self.preparation == "raw":
            return retained(self.amounts(), resolve(self.nutrients, self.retention, self.retention_code))
        require(self.retention is None and self.retention_code is None, "Already adjusted")
        return self.amounts()


class Recipe(Contract):
    items: Annotated[list[Ingredient], Field(min_length=1, max_length=250)]
    cooked_g: Positive
    servings: Positive
    keys: Keys | None = None


@register(
    "recipe-nutrients",
    "recipe-yield",
    "faorecipe usda-retention",
    "Apply retention once to raw ingredients, sum amounts, divide by final weight or serving count.",
    "Include additions explicitly. Account for discarded liquid or fat in the supplied retention fractions. Coverage uses initial ingredient weights.",
    ages=ALL,
    kind=MATH,
    per_100g=Values,
    per_serving=Values,
    yield_factor=float,
    **SUM_FIELDS,
)
def recipe(x: Recipe) -> Data:
    result = aggregate(list(x.items), [i.final() for i in x.items], x.keys)
    return dict(
        **result,
        per_100g=scaled(result["amounts"], 100 / x.cooked_g),
        per_serving=scaled(result["amounts"], 1 / x.servings),
        yield_factor=x.cooked_g / result["weight_g"],
    )


class Swap(Contract):
    original: Item
    alternative: Item
    comparison: Literal["equal_energy", "equal_weight", "as_supplied"]


@register(
    "food-substitution",
    "portion-delta",
    "usda-portion",
    "Change = alternative amount − original amount at matched energy, weight or supplied portions.",
    "No recommendation is inferred. Energy matching requires both energy amounts to be positive.",
    ages=ALL,
    kind=MATH,
    alternative_g=float,
    changes=Values,
)
def swap(x: Swap) -> Data:
    a = x.original.amounts()
    b = x.alternative.amounts()
    g = x.alternative.weight_g
    if x.comparison == "equal_energy":
        ea, eb = a.get("energy_kcal"), b.get("energy_kcal")
        if not ea or not eb:
            raise ValueError("Energy required")
        g *= ea / eb
    elif x.comparison == "equal_weight":
        g = x.original.weight_g
    b = x.alternative.amounts(g)
    diff = {
        k: (b[k] or 0.0) - (a[k] or 0.0) if a.get(k) is not None and b.get(k) is not None else None
        for k in sorted(a.keys() | b.keys())
    }
    return dict(
        alternative_g=g,
        changes=diff,
        _missing=[k for k, v in diff.items() if v is None],
        _estimated=[p.id for p in (x.original, x.alternative) if p.estimated],
        _notes=["At least one portion size was estimated."]
        if x.original.estimated or x.alternative.estimated
        else [],
    )
