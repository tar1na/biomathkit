from typing import Literal

from ..core import Contract, Data, Nonnegative
from ..registry import register

FACTORS = {"glucose": 0.0555, "cholesterol": 0.02586, "triglycerides": 0.01129}


class Analyte(Contract):
    analyte: Literal["glucose", "cholesterol", "triglycerides"]
    unit: Literal["mg/dL", "mmol/L"]
    value: Nonnegative


@register(
    "concentration",
    "si-conversion",
    "si",
    "mg/dL × analyte factor → mmol/L. Inverse divides by the same factor.",
    "Factors are specific to the named analyte.",
    ages=(0, 125),
    value=float,
    unit=str,
)
def concentration(x: Analyte) -> Data:
    f = FACTORS[x.analyte]
    return (
        dict(value=x.value * f, unit="mmol/L")
        if x.unit == "mg/dL"
        else dict(value=x.value / f, unit="mg/dL")
    )


class Salt(Contract):
    value: Nonnegative
    unit: Literal["salt_g", "sodium_mg"]


@register(
    "salt-sodium",
    "nacl",
    "salt",
    "Sodium mg = NaCl g × 1000 × 22.99 / 58.44",
    "Pure sodium chloride only.",
    ages=(0, 125),
    salt_g=float,
    sodium_mg=float,
)
def salt(x: Salt) -> Data:
    f = 1000 * 22.99 / 58.44
    return (
        dict(salt_g=x.value, sodium_mg=x.value * f)
        if x.unit == "salt_g"
        else dict(salt_g=x.value / f, sodium_mg=x.value)
    )
