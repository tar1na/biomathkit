"""WHO growth standards and CDC extended BMI. No network access at runtime."""

from bisect import bisect_left
from math import erfc, expm1, log, sqrt
from statistics import NormalDist
from typing import Literal

from ..core import Age, Data, Height, Sex, Weight, require, table
from ..registry import register

normal = NormalDist()
LMS = "z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3."
LIMIT = "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory."


class Child(Age):
    sex: Sex


class Stature(Child):
    length_cm: Height | None = None
    height_cm: Height | None = None

    def size(self) -> float:
        if self.months < 24:
            if self.length_cm is None or self.height_cm is not None:
                raise ValueError("Recumbent length required")
            return self.length_cm
        if self.height_cm is None or self.length_cm is not None:
            raise ValueError("Standing height required")
        return self.height_cm


class Mass(Child):
    weight_kg: Weight


class Head(Child):
    head_cm: Height


class WeightSize(Stature):
    weight_kg: Weight


class BMI(WeightSize):
    reference: Literal["who-2006", "who-2007", "cdc-2022"]


def parameters(name: str, sex: str, at: float) -> list[float]:
    rows: list[list[float]] = table(name)[sex]
    require(rows[0][0] <= at <= rows[-1][0], "Outside reference table")
    i = bisect_left(rows, at, key=lambda r: r[0])
    if rows[i][0] == at:
        return rows[i][1:]
    a, b = rows[i - 1], rows[i]
    f = (at - a[0]) / (b[0] - a[0])
    return [x + f * (y - x) for x, y in zip(a[1:], b[1:], strict=True)]


def score(child: Child, value: float, name: str, at: float) -> Data:
    power, median, s, *extra = parameters(name, child.sex, at)

    def boundary(z: float) -> float:
        return float(median * (1 + power * s * z) ** (1 / power))

    z = expm1(power * log(value / median)) / (power * s) if power else log(value / median) / s
    if name == "cdc":
        reference = "cdc-2022"
        if z > normal.inv_cdf(0.95):
            excess = (value - boundary(normal.inv_cdf(0.95))) / extra[0]
            tail = 0.05 * erfc(excess / sqrt(2))
            require(tail > 0, "Above numerical range")
            z = -normal.inv_cdf(tail)
    else:
        reference = "who-2007" if name in {"bfa", "hfa", "wfa"} else "who-2006"
        if name in {"wfh", "wfl", "wei", "bmi", "bfa", "wfa"} and abs(z) > 3:
            sign = 1 if z > 0 else -1
            z = sign * (3 + (value - boundary(3 * sign)) / (boundary(3 * sign) - boundary(2 * sign)))
    return dict(reference=reference, z_score=z, percentile=100 * normal.cdf(z))


def who(child: Child, value: float, young: str, older: str, max_months: int = 228) -> Data:
    if child.days <= 1826:
        return score(child, value, young, child.days)
    require(child.months < max_months + 1, "Age outside WHO reference")
    return score(child, value, older, child.months)


OUT: Data = dict(reference=str, z_score=float, percentile=float)


@register(
    "bmi-for-age",
    "bmi-lms",
    "who-2006 who-2007 cdc-2022",
    LMS + " CDC uses the extended half-normal distribution above P95.",
    LIMIT,
    ages=(0, 20),
    bmi_kg_m2=float,
    category=str,
    **OUT,
)
def bmi_age(x: BMI) -> Data:
    bmi = x.weight_kg / (x.size() / 100) ** 2
    if x.reference == "cdc-2022":
        require(24 <= x.months < 240, "CDC BMI supports ages 2 to under 20")
        result = score(x, bmi, "cdc", x.months)
        p = result["percentile"]
        category = (
            "underweight"
            if p < 5
            else "healthy_weight"
            if p < 85
            else "overweight"
            if p < 95
            else "obesity"
        )
    else:
        result = who(x, bmi, "bmi", "bfa")
        require(x.reference == result["reference"], "WHO reference does not match age")
        z = result["z_score"]
        if x.reference == "who-2006":
            category = (
                "severe_wasting"
                if z < -3
                else "wasting"
                if z < -2
                else "obesity"
                if z > 3
                else "overweight"
                if z > 2
                else "possible_risk_of_overweight"
                if z > 1
                else "within_reference"
            )
        else:
            category = (
                "severe_thinness"
                if z < -3
                else "thinness"
                if z < -2
                else "obesity"
                if z > 2
                else "overweight"
                if z > 1
                else "within_reference"
            )
    return dict(**result, bmi_kg_m2=bmi, category=category)


@register("height-for-age", "who-lms", "who-2006 who-2007", LMS, LIMIT, ages=(0, 229 / 12), **OUT)
def height_age(x: Stature) -> Data:
    return who(x, x.size(), "len", "hfa")


@register(
    "weight-for-age",
    "who-lms",
    "who-2006 who-2007",
    LMS,
    "WHO weight-for-age covers through completed month 120.",
    ages=(0, 121 / 12),
    **OUT,
)
def weight_age(x: Mass) -> Data:
    return who(x, x.weight_kg, "wei", "wfa", 120)


@register(
    "head-circumference-for-age",
    "who-lms",
    "who-2006",
    LMS,
    "Birth through day 1826.",
    ages=(0, 1826.5 / 365.25),
    **OUT,
)
def head_age(x: Head) -> Data:
    return score(x, x.head_cm, "hc", x.days)


@register(
    "weight-for-length-height",
    "who-lms",
    "who-2006",
    LMS,
    LIMIT,
    ages=(0, 1826.5 / 365.25),
    indicator=str,
    **OUT,
)
def weight_size(x: WeightSize) -> Data:
    require(x.days <= 1826, "Outside WHO reference")
    indicator = "wfl" if x.months < 24 else "wfh"
    return dict(indicator=indicator, **score(x, x.weight_kg, indicator, x.size()))
