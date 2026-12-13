"""Defined chemical forms and absolute daily amounts, without product data."""

from math import fsum
from typing import Annotated, Literal

from pydantic import Field

from ..core import Contract, Data, Nonnegative, Weight, require
from ..quantities import Identifier
from ..registry import register

ALL = (0, 125)
MATH = "arithmetic"


class Mineral(Contract):
    form: Literal[
        "sodium_chloride",
        "potassium_chloride",
        "magnesium_oxide",
        "calcium_carbonate",
        "ferrous_sulfate_anhydrous",
        "ferrous_sulfate_heptahydrate",
    ]
    basis: Literal["compound_mg", "elemental_mg", "elemental_mmol", "elemental_meq"]
    amount: Nonnegative


_FE_SO4 = 55.845 + 32.06 + 4 * 15.999
# Element, atomic mass, charge magnitude, formula mass. One metal atom per formula unit.
_FORMS = {
    "sodium_chloride": ("sodium", 22.990, 1, 22.990 + 35.45),
    "potassium_chloride": ("potassium", 39.098, 1, 39.098 + 35.45),
    "magnesium_oxide": ("magnesium", 24.305, 2, 24.305 + 15.999),
    "calcium_carbonate": ("calcium", 40.078, 2, 40.078 + 12.011 + 3 * 15.999),
    "ferrous_sulfate_anhydrous": ("iron", 55.845, 2, _FE_SO4),
    "ferrous_sulfate_heptahydrate": ("iron", 55.845, 2, _FE_SO4 + 7 * (2 * 1.008 + 15.999)),
}


@register(
    "mineral-equivalents",
    "stoichiometric-mass",
    "ciaaw pubchem-mgo pubchem-caco3 pubchem-ferrous ods-k ucum",
    "Formula mass and elemental atomic weight in mg/mmol. Ionic mEq = mmol × absolute charge.",
    "Pure compounds in the stated hydration state. Supply the actual label basis. Stoichiometric equivalents do not estimate absorption or dosing.",
    ages=ALL,
    kind=MATH,
    element=str,
    compound_mg=float,
    elemental_mg=float,
    elemental_mmol=float,
    elemental_meq=float,
)
def mineral(x: Mineral) -> Data:
    element, mass, charge, molar = _FORMS[x.form]
    divisor = {"compound_mg": molar, "elemental_mg": mass, "elemental_mmol": 1, "elemental_meq": charge}[
        x.basis
    ]
    mmol = x.amount / divisor
    return dict(
        element=element,
        compound_mg=mmol * molar,
        elemental_mg=mmol * mass,
        elemental_mmol=mmol,
        elemental_meq=mmol * charge,
    )


class Intake(Contract):
    id: Identifier
    amount: Nonnegative | None
    basis: Literal["mg_day", "mg_kg_day"]


class Daily(Contract):
    nutrient: Identifier
    weight_kg: Weight
    sources: Annotated[list[Intake], Field(min_length=1, max_length=100)]


@register(
    "daily-intake",
    "mass-per-body-weight",
    "ucum",
    "Sum daily masses of one nutrient across distinct sources. Convert mg/kg/day using measured weight in kg.",
    "Use one chemical form and mass basis. A missing amount makes both totals unknown. No dosing recommendations.",
    ages=ALL,
    kind=MATH,
    nutrient=str,
    known_mg_day=float,
    mg_day=float | None,
    mg_kg_day=float | None,
)
def intake(x: Daily) -> Data:
    require(len({s.id for s in x.sources}) == len(x.sources), "Duplicate source")
    missing = [s.id for s in x.sources if s.amount is None]
    known = fsum(
        s.amount * (x.weight_kg if s.basis == "mg_kg_day" else 1)
        for s in x.sources
        if s.amount is not None
    )
    return dict(
        nutrient=x.nutrient,
        known_mg_day=known,
        mg_day=None if missing else known,
        mg_kg_day=None if missing else known / x.weight_kg,
        _missing=missing,
    )
