"""Descriptive measurements and protocol-specific summaries. No treatment targets."""

from datetime import date, timedelta
from statistics import fmean
from typing import Annotated, Literal

from pydantic import Field

from ..core import Adult, Contract, Data, Height, Percent, Positive, Weight, require
from ..registry import register
from .trends import Point, Trend, trend

STAT = "descriptive_statistic"
DAY = Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")]


class Target(Contract):
    age_years: Annotated[float, Field(ge=20, lt=125)]
    height_cm: Height
    target_bmi: Positive


def at_bmi(height_cm: float, target: float) -> float:
    return target * (height_cm / 100) ** 2


@register(
    "weight-at-bmi",
    "inverse-bmi",
    "cdc-adult",
    "Weight in kg = supplied BMI × height in metres squared.",
    "Adult arithmetic scenario only. The supplied BMI is not a recommended weight goal.",
    ages=(20, 125),
    aliases=("target weight", "weight for BMI"),
    kind="arithmetic",
    units={"weight_kg": "kg"},
    weight_kg=float,
)
def weight(x: Target) -> Data:
    return dict(weight_kg=at_bmi(x.height_cm, x.target_bmi))


class Composition(Contract):
    age_years: Adult
    comparable: Literal[True]
    initial_kg: Weight
    final_kg: Weight
    initial_fat_percent: Percent
    final_fat_percent: Percent


@register(
    "body-composition-change",
    "two-compartment-change",
    "body-components",
    "Fat mass = weight × fat fraction. Fat-free mass is the remainder. Changes use final minus initial.",
    "Use comparable measurements. Shares are undefined at zero net change and can exceed 100% when components move in opposite directions. Fat-free mass includes water.",
    kind=STAT,
    aliases=("fat mass change", "lean mass change"),
    units={
        "change_kg": "kg",
        "fat_change_kg": "kg",
        "fat_free_change_kg": "kg",
        "fat_share_percent": "%",
    },
    change_kg=float,
    fat_change_kg=float,
    fat_free_change_kg=float,
    fat_share_percent=float | None,
)
def composition(x: Composition) -> Data:
    change = x.final_kg - x.initial_kg
    fat = (x.final_kg * x.final_fat_percent - x.initial_kg * x.initial_fat_percent) / 100
    return dict(
        change_kg=change,
        fat_change_kg=fat,
        fat_free_change_kg=change - fat,
        fat_share_percent=100 * fat / change if change else None,
    )


class Weights(Contract):
    age_years: Adult
    comparable: Literal[True]
    observations: Annotated[list[Point], Field(min_length=2, max_length=256)]
    window: Annotated[int, Field(ge=2, le=256)] = 7


@register(
    "weight-trend",
    "dated-weight",
    "theil-sen sample-cv linregress",
    "Weekly slope = seven times median daily slope. Mean weekly change uses the endpoints and elapsed days.",
    "Use dates in ascending order, comparable weigh-ins in kg and nulls for missing readings. Rolling windows count observations. Short-term changes include water.",
    kind=STAT,
    aliases=("weight trend", "weekly weight change"),
    units={
        "kg_per_week": "kg/week",
        "robust_kg_per_week": "kg/week",
        "relative_percent": "%",
        "cv_percent": "%",
    },
    kg_per_week=float,
    robust_kg_per_week=float,
    relative_percent=float,
    cv_percent=float,
    rolling_means_kg=list[float | None],
)
def weights(x: Weights) -> Data:
    require(
        all(v.value is None or 0 < v.value <= 700 for v in x.observations), "Use positive weights in kg"
    )
    result = trend(
        Trend(
            analyte="weight",
            unit="kg",
            comparable=x.comparable,
            observations=x.observations,
            window=x.window,
        )
    )
    return dict(
        kg_per_week=7 * result["per_day"],
        robust_kg_per_week=7 * result["theil_sen_per_day"],
        relative_percent=result["relative_percent"],
        cv_percent=result["cv_percent"],
        rolling_means_kg=[w.mean for w in result["rolling"]],
        _missing=result["_missing"],
    )


class Reading(Contract):
    systolic_mmhg: Annotated[float, Field(gt=0, le=350)]
    diastolic_mmhg: Annotated[float, Field(gt=0, le=250)]

    def pulse(self) -> float:
        require(self.systolic_mmhg > self.diastolic_mmhg, "Systolic must exceed diastolic")
        return self.systolic_mmhg - self.diastolic_mmhg


class RestingPressure(Reading):
    age_years: Adult
    resting: Literal[True]


@register(
    "pressure-summary",
    "resting-map",
    "map-estimate",
    "Pulse pressure = systolic minus diastolic. Estimated MAP = diastolic + pulse pressure / 3.",
    "One resting adult cuff reading. This approximation is sensitive to heart rate and waveform and cannot replace a measured arterial pressure.",
    aliases=("mean arterial pressure", "MAP", "pulse pressure"),
    units={"map_mmhg": "mmHg", "pulse_pressure_mmhg": "mmHg"},
    map_mmhg=float,
    pulse_pressure_mmhg=float,
)
def pressure(x: RestingPressure) -> Data:
    pp = x.pulse()
    return dict(map_mmhg=x.diastolic_mmhg + pp / 3, pulse_pressure_mmhg=pp)


class PressureDay(Contract):
    day: DAY
    morning: Annotated[list[Reading], Field(min_length=2, max_length=2)]
    evening: Annotated[list[Reading], Field(min_length=2, max_length=2)]


class Home(Contract):
    age_years: Adult
    seated: Literal[True]
    at_least_one_minute_apart: Literal[True]
    days: Annotated[list[PressureDay], Field(min_length=4, max_length=7)]


@register(
    "home-blood-pressure",
    "nice-ng136-1.2.7",
    "nice-hbpm",
    "Average the paired morning and evening readings after discarding the first day of a consecutive 4–7 day log.",
    "Adult seated measurements at least one minute apart per pair. Seven days preferred. No diagnosis or treatment advice.",
    kind=STAT,
    aliases=("home blood pressure average", "HBPM"),
    units={"mean_systolic_mmhg": "mmHg", "mean_diastolic_mmhg": "mmHg"},
    mean_systolic_mmhg=float,
    mean_diastolic_mmhg=float,
    readings_used=int,
)
def home(x: Home) -> Data:
    first = date.fromisoformat(x.days[0].day)
    readings = []
    for i, day in enumerate(x.days):
        require((date.fromisoformat(day.day) - first).days == i, "Supply consecutive days")
        for r in day.morning + day.evening:
            r.pulse()
            if i:
                readings.append(r)
    return dict(
        mean_systolic_mmhg=fmean(r.systolic_mmhg for r in readings),
        mean_diastolic_mmhg=fmean(r.diastolic_mmhg for r in readings),
        readings_used=len(readings),
    )


class Pregnancy(Contract):
    as_of: DAY
    last_period: DAY | None = None
    cycle_days: Annotated[int, Field(ge=21, le=35)] | None = None
    clinical_due_date: DAY | None = None


@register(
    "pregnancy-dates",
    "obstetric-calendar",
    "acog-dating nhs-dating nhs-cycle dating-limit",
    "Due date = last period + 280 days + (regular cycle length − 28 days), or the clinician-established due date. Estimated conception = due date − 266 days.",
    "Calendar estimates only. Use clinical dating for irregular cycles or assisted reproduction. The calculated conception date cannot establish fertilization or paternity.",
    ages=(0, 125),
    kind="arithmetic",
    aliases=("estimated due date", "gestational age", "estimated conception date", "Naegele", "EDD"),
    units={"gestational_days": "days", "weeks": "weeks", "days_remainder": "days"},
    dating_basis=str,
    due_date=str,
    estimated_conception=str,
    gestational_days=int,
    weeks=int,
    days_remainder=int,
)
def pregnancy(x: Pregnancy) -> Data:
    current = date.fromisoformat(x.as_of)
    if x.clinical_due_date is not None:
        require(x.last_period is None and x.cycle_days is None, "Choose one dating basis")
        due = date.fromisoformat(x.clinical_due_date)
        basis = "clinical"
    else:
        require(
            x.last_period is not None and x.cycle_days is not None,
            "Confirm LMP and regular cycle length",
        )
        start = date.fromisoformat(str(x.last_period))
        require(current >= start, "Date before last period")
        due = start + timedelta(days=280 + int(x.cycle_days or 0) - 28)
        basis = "cycle_adjusted_lmp"
    elapsed = 280 + (current - due).days
    require(0 <= elapsed <= 42 * 7 + 6, "Outside calendar range")
    return dict(
        dating_basis=basis,
        due_date=due.isoformat(),
        estimated_conception=(due - timedelta(days=266)).isoformat(),
        gestational_days=elapsed,
        weeks=elapsed // 7,
        days_remainder=elapsed % 7,
    )
