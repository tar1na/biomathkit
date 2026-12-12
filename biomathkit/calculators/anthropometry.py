from math import log10, pi, sqrt
from typing import Annotated

from pydantic import Field

from ..core import Adult, Contract, Data, Height, Sex, Weight, require
from ..registry import register


class Body(Contract):
    weight_kg: Weight
    height_cm: Height

    @property
    def metres(self) -> float:
        return self.height_cm / 100

    @property
    def index(self) -> float:
        return self.weight_kg / self.metres**2


class AdultBody(Body):
    age_years: Adult


class Bmi(Body):
    age_years: Annotated[float, Field(ge=20, lt=125)]


@register(
    "bmi",
    "quetelet",
    "cdc-adult",
    "BMI = kg / m². Class boundaries 18.5, 25, 30, 35, 40.",
    "CDC adult categories from age 20. Use bmi-for-age for younger people.",
    ages=(20, 125),
    bmi_kg_m2=float,
    category=str,
)
def bmi(x: Bmi) -> Data:
    labels = ["underweight", "normal", "overweight", "obesity_I", "obesity_II", "obesity_III"]
    return dict(bmi_kg_m2=x.index, category=labels[sum(x.index >= v for v in (18.5, 25, 30, 35, 40))])


@register(
    "body-surface-area",
    "mosteller",
    "mosteller-1987",
    "√(height_cm × weight_kg / 3600)",
    "Geometric estimate only.",
    ages=(0, 125),
    area_m2=float,
)
def surface(x: Body) -> Data:
    return dict(area_m2=sqrt(x.height_cm * x.weight_kg / 3600))


class BodyFat(AdultBody):
    body_fat_percent: Annotated[float, Field(ge=0, lt=100)]


@register(
    "fat-free-mass-index",
    "ffmi",
    "kouri-1995",
    "FFM / height_m²",
    "Unadjusted index. Requires an independent body fat estimate.",
    ffmi_kg_m2=float,
    fat_free_mass_kg=float,
)
def ffmi(x: BodyFat) -> Data:
    mass = x.weight_kg * (1 - x.body_fat_percent / 100)
    return dict(ffmi_kg_m2=mass / x.metres**2, fat_free_mass_kg=mass)


class Waist(AdultBody):
    waist_cm: Height


@register(
    "body-shape",
    "absi-bri-conicity",
    "krakauer-2012 thomas-2013 valdez-1993",
    "ABSI = waist_m / (BMI^(2/3) √height_m). BRI = 364.2 − 365.5 √(1 − (waist/(π height))²). Conicity = waist_m / (0.109 √(kg/m)).",
    "Raw indices only. Follow each study's waist measurement protocol.",
    absi=float,
    bri=float,
    conicity=float,
)
def shape(x: Waist) -> Data:
    r = x.waist_cm / (pi * x.height_cm)
    require(r < 1, "Invalid circumference ratio")
    return dict(
        absi=x.waist_cm / 100 / (x.index ** (2 / 3) * sqrt(x.metres)),
        bri=364.2 - 365.5 * sqrt(1 - r * r),
        conicity=x.waist_cm / 100 / (0.109 * sqrt(x.weight_kg / x.metres)),
    )


class Ratios(Contract):
    """Age enables NICE classification. For adults, also supply weight to check eligibility."""

    waist_cm: Height
    hip_cm: Height | None = None
    height_cm: Height | None = None
    age_years: Annotated[float, Field(ge=0, lt=125)] | None = None
    weight_kg: Weight | None = None


def _adiposity(x: Ratios, ratio: float | None) -> tuple[str | None, str | None]:
    if x.height_cm is None or ratio is None:
        return None, "height_required"
    if x.age_years is None:
        return None, "age_required"
    if x.age_years < 5:
        return None, "under_five"
    if x.age_years >= 18:
        if x.weight_kg is None:
            return None, "adult_weight_required"
        body = Body(weight_kg=x.weight_kg, height_cm=x.height_cm)
        if body.index >= 35:
            return None, "outside_adult_bmi_range"
    if ratio < 0.4:
        return None, "below_reference_range"
    return ("healthy" if ratio < 0.5 else "increased" if ratio < 0.6 else "high"), None


@register(
    "waist-ratios",
    "circumference-ratios",
    "who-waist ashwell-2012 nice-ng246",
    "Waist divided by hip or height in the same units. NICE waist-to-height boundaries at 0.4, 0.5 and 0.6.",
    "NICE central adiposity bands apply from age five. Adult BMI must be below 35. Below 0.4 the ratio is unclassified.",
    version="1.1.0",
    ages=(0, 125),
    waist_hip=float | None,
    waist_height=float | None,
    central_adiposity=str | None,
    unclassified_reason=str | None,
)
def waist(x: Ratios) -> Data:
    require(bool(x.hip_cm or x.height_cm), "Provide hip or height")
    ratio = x.waist_cm / x.height_cm if x.height_cm else None
    band, reason = _adiposity(x, ratio)
    return dict(
        waist_hip=x.waist_cm / x.hip_cm if x.hip_cm else None,
        waist_height=ratio,
        central_adiposity=band,
        unclassified_reason=reason,
    )


class Hip(Contract):
    age_years: Adult
    hip_cm: Height
    height_cm: Height


@register(
    "body-adiposity-index",
    "bergman",
    "bergman-2011",
    "hip_cm / height_m^1.5 − 18",
    "Population dependent estimate from adult cohorts.",
    bai=float,
)
def bai(x: Hip) -> Data:
    return dict(bai=x.hip_cm / (x.height_cm / 100) ** 1.5 - 18)


class SexBody(AdultBody):
    sex: Sex


@register(
    "lean-body-mass",
    "boer",
    "boer-1984",
    "Male 0.407 kg + 0.267 cm − 19.2. Female 0.252 kg + 0.473 cm − 48.3.",
    "Adult regression estimate.",
    lean_mass_kg=float,
)
def lean(x: SexBody) -> Data:
    mass = (
        0.407 * x.weight_kg + 0.267 * x.height_cm - 19.2
        if x.sex == "male"
        else 0.252 * x.weight_kg + 0.473 * x.height_cm - 48.3
    )
    require(0 < mass <= x.weight_kg, "Regression outside domain")
    return dict(lean_mass_kg=mass)


class Navy(Contract):
    age_years: Adult
    sex: Sex
    height_cm: Height
    neck_cm: Height
    abdomen_cm: Height | None = None
    waist_cm: Height | None = None
    hip_cm: Height | None = None


@register(
    "body-fat",
    "hodgdon-beckett-siri",
    "navy-1984",
    "Fat % = 495/density − 450. Density uses sex-specific log10 circumference and height in cm.",
    "Adult US Navy cohorts. Men measure abdomen at navel. Women measure natural waist and hips.",
    body_fat_percent=float,
)
def fat(x: Navy) -> Data:
    if x.sex == "male":
        if x.abdomen_cm is None or x.waist_cm or x.hip_cm:
            raise ValueError("Male protocol requires abdomen")
        d = 1.0324 - 0.19077 * log10(x.abdomen_cm - x.neck_cm) + 0.15456 * log10(x.height_cm)
    else:
        if not x.waist_cm or not x.hip_cm or x.abdomen_cm:
            raise ValueError("Female protocol requires waist and hips")
        d = 1.29579 - 0.35004 * log10(x.waist_cm + x.hip_cm - x.neck_cm) + 0.221 * log10(x.height_cm)
    value = 495 / d - 450
    require(0 < value < 100, "Outside density model")
    return dict(body_fat_percent=value)


class Devine(Contract):
    age_years: Adult
    sex: Sex
    height_cm: Annotated[float, Field(ge=152.4, le=300)]


@register(
    "reference-weight",
    "devine",
    "devine-1974",
    "50 (male) or 45.5 (female) + 2.3 kg per inch above 60 inches.",
    "Historical adult equation. No target weight or dosing advice.",
    weight_kg=float,
)
def devine(x: Devine) -> Data:
    return dict(weight_kg=(50 if x.sex == "male" else 45.5) + 2.3 * (x.height_cm / 2.54 - 60))
