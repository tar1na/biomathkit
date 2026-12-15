"""Sleep timing and exercise measurements with explicit clocks and protocols."""

from datetime import timedelta
from math import atan2, cos, fsum, hypot, pi, sin
from typing import Annotated, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import Field

from ..core import Adult, Age, Contract, Data, Nonnegative, Positive, Sex, Weight, require
from ..registry import register
from .lifestyle import Episode, utc

STAT = "descriptive_statistic"


class Efficiency(Contract):
    in_bed_minutes: Annotated[float, Field(gt=0, le=1440)]
    asleep_minutes: Nonnegative


@register(
    "sleep-efficiency",
    "time-in-bed",
    "sleep-efficiency",
    "100 × total sleep time / time in bed.",
    "Use one interval with measured sleep minutes. Time between onset and waking can include wakefulness.",
    ages=(0, 125),
    kind=STAT,
    units={"efficiency_percent": "%"},
    efficiency_percent=float,
)
def efficiency(x: Efficiency) -> Data:
    require(x.asleep_minutes <= x.in_bed_minutes, "Sleep exceeds time in bed")
    return dict(efficiency_percent=100 * x.asleep_minutes / x.in_bed_minutes)


class SleepEpisode(Episode):
    day_type: Literal["work", "free"]


class ClockDiary(Contract):
    timezone: Annotated[str, Field(min_length=1, max_length=80)]
    episodes: Annotated[list[SleepEpisode], Field(min_length=1, max_length=366)]


def circular(hours: list[float]) -> float | None:
    c = fsum(cos(v * pi / 12) for v in hours)
    s = fsum(sin(v * pi / 12) for v in hours)
    if hypot(c, s) < 1e-10:
        return None
    return (atan2(s, c) * 12 / pi % 24) % 24


@register(
    "sleep-midpoints",
    "social-jetlag",
    "social-jetlag jetlag-definition sleep-variability",
    "Midpoint in elapsed time, expressed locally. Social jetlag is the shortest absolute clock distance between work and free circular mean midpoints.",
    "Use a main sleep per night and label by wake day. Both groups need defined means for social jetlag. No sleep-debt adjustment.",
    ages=(0, 125),
    kind=STAT,
    aliases=("social jetlag", "sleep midpoint", "social jet lag"),
    units={"social_jetlag_hours": "h"},
    midpoints=list[str],
    work_mean_hour=float | None,
    free_mean_hour=float | None,
    social_jetlag_hours=float | None,
)
def midsleep(x: ClockDiary) -> Data:
    try:
        zone = ZoneInfo(x.timezone)
    except ZoneInfoNotFoundError as e:
        raise ValueError("Unknown time zone") from e
    last = None
    dates = set()
    times = []
    groups: dict[str, list[float]] = {"work": [], "free": []}
    for ep in x.episodes:
        a, b = utc(ep.start), utc(ep.end)
        day = b.astimezone(zone).date()
        require(
            (last is None or a >= last)
            and day not in dates
            and timedelta(0) < b - a <= timedelta(days=1),
            "Overlapping, repeated or invalid night",
        )
        dates.add(day)
        last = b
        mid = (a + (b - a) / 2).astimezone(zone)
        times.append(mid.isoformat())
        groups[ep.day_type].append(
            mid.hour + mid.minute / 60 + (mid.second + mid.microsecond / 1e6) / 3600
        )
    work, free = circular(groups["work"]), circular(groups["free"])
    gap = abs((free - work + 12) % 24 - 12) if work is not None and free is not None else None
    return dict(
        midpoints=times,
        work_mean_hour=work,
        free_mean_hour=free,
        social_jetlag_hours=gap,
        _missing=[k for k in groups if not groups[k]],
    )


class SleepDays(Age):
    daily_hours: Annotated[
        list[Annotated[float, Field(ge=0, le=24)] | None], Field(min_length=1, max_length=366)
    ]


@register(
    "sleep-duration",
    "cdc-sleep",
    "sleep-age",
    "Compare each 24-hour total with the age-band minimum and sum recorded shortfalls.",
    "Include naps. Use one age band per series. The adult 18–60 recommendation specifies a minimum only. Observed shortfall does not measure physiological sleep debt.",
    ages=(0, 125),
    kind="guideline_comparison",
    aliases=("sleep shortfall", "sleep duration by age"),
    units={"mean_hours": "h", "shortfall_hours": "h", "minimum_hours": "h", "maximum_hours": "h"},
    minimum_hours=int,
    maximum_hours=int | None,
    mean_hours=float | None,
    observed_days=int,
    shortfall_hours=float | None,
    below_days=int,
)
def duration(x: SleepDays) -> Data:
    bands = [
        (4, 14, 17),
        (12, 12, 16),
        (36, 11, 14),
        (72, 10, 13),
        (156, 9, 12),
        (216, 8, 10),
        (732, 7, None),
        (780, 7, 9),
        (1500, 7, 8),
    ]
    lo, hi = next((lo, hi) for end, lo, hi in bands if x.months < end)
    vals = [v for v in x.daily_hours if v is not None]
    return dict(
        minimum_hours=lo,
        maximum_hours=hi,
        mean_hours=fsum(vals) / len(vals) if vals else None,
        observed_days=len(vals),
        shortfall_hours=fsum(max(0, lo - v) for v in vals) if vals else None,
        below_days=sum(v < lo for v in vals),
        _missing=[f"day {i + 1}" for i, v in enumerate(x.daily_hours) if v is None],
    )


class Walk(Contract):
    age_years: Annotated[float, Field(ge=30, lt=70)]
    sex: Sex
    weight_kg: Weight
    mile_seconds: Annotated[float, Field(gt=0, le=86400)]
    finish_bpm: Annotated[float, Field(gt=0, le=300)]
    protocol: Literal["rockport_one_mile_walk"]


@register(
    "rockport-vo2max",
    "rockport-relative",
    "rockport rockport-relative",
    "132.853 − 0.0769 × lb − 0.3877 × years + 6.315 × male − 3.2649 × minutes − 0.1565 × bpm.",
    "Age 30–69. Recorded one-mile track walk only. A regression estimate cannot replace direct gas exchange testing.",
    ages=(30, 70),
    aliases=("Rockport", "VO2max walk", "one mile walk"),
    units={"vo2_ml_kg_min": "mL/kg/min"},
    vo2_ml_kg_min=float,
)
def rockport(x: Walk) -> Data:
    v = (
        132.853
        - 0.0769 * x.weight_kg / 0.45359237
        - 0.3877 * x.age_years
        + 6.315 * (x.sex == "male")
        - 3.2649 * x.mile_seconds / 60
        - 0.1565 * x.finish_bpm
    )
    require(v > 0, "Outside prediction domain")
    return dict(
        vo2_ml_kg_min=v,
        _estimated=["vo2_ml_kg_min"],
        _notes=["VO₂max was estimated from the one-mile walk."],
    )


class Lift(Contract):
    age_years: Adult
    load_kg: Positive
    repetitions: Annotated[int, Field(ge=1, le=10)]
    protocol: Literal["bench_press_to_fatigue"]


@register(
    "one-rep-max",
    "brzycki",
    "brzycki bench-validation",
    "Estimated 1RM = load × 36 / (37 − repetitions).",
    "Use a recorded adult bench press set to fatigue of 1–10 repetitions. Prediction uncertainty depends on training status. No loading advice.",
    aliases=("1RM", "one repetition maximum", "Brzycki"),
    units={"estimated_kg": "kg"},
    estimated_kg=float,
)
def strength(x: Lift) -> Data:
    return dict(
        estimated_kg=x.load_kg * 36 / (37 - x.repetitions),
        _estimated=["estimated_kg"],
        _notes=["The maximum load is an estimate based on repetitions to fatigue."],
    )


class Exercise(Contract):
    age_years: Adult
    duration_minutes: Annotated[float, Field(gt=0, le=1440)]


class Sweat(Exercise):
    before_kg: Weight
    after_kg: Weight
    fluid_l: Nonnegative
    urine_l: Nonnegative


@register(
    "sweat-rate",
    "exercise-fluid-balance",
    "sweat-rate",
    "Estimated sweat L = pre minus post kg + fluid consumed L − urine L. Divide by elapsed hours.",
    "Assumes 1 kg/L and comparable dry measurements. Other mass changes affect estimates. No fluid prescription.",
    aliases=("exercise sweat loss", "exercise body mass change"),
    units={"sweat_l": "L", "sweat_l_h": "L/h", "change_percent": "%", "change_kg": "kg"},
    sweat_l=float,
    sweat_l_h=float,
    change_percent=float,
    change_kg=float,
)
def sweat(x: Sweat) -> Data:
    change = x.after_kg - x.before_kg
    loss = x.fluid_l - change - x.urine_l
    require(loss >= 0, "Negative sweat loss")
    return dict(
        sweat_l=loss,
        sweat_l_h=60 * loss / x.duration_minutes,
        change_percent=100 * change / x.before_kg,
        change_kg=change,
        _estimated=["sweat_l"],
        _notes=["The sweat estimate treats 1 kg of mass change as 1 L of fluid."],
    )


class Met(Exercise):
    weight_kg: Weight
    met: Positive


@register(
    "met-expenditure",
    "conventional-met",
    "met-energy",
    "Gross kcal = supplied MET × kg × hours. Net subtracts 1 MET for rest.",
    "Adults. The 1 kcal/kg/hour resting convention can differ from measured metabolism. Use an activity-specific MET.",
    aliases=("MET calories", "exercise expenditure"),
    units={"gross_kcal": "kcal", "net_kcal": "kcal"},
    gross_kcal=float,
    net_kcal=float,
)
def met_energy(x: Met) -> Data:
    rest = x.weight_kg * x.duration_minutes / 60
    return dict(
        gross_kcal=rest * x.met,
        net_kcal=rest * (x.met - 1),
        _estimated=["gross_kcal", "net_kcal"],
        _notes=["The net estimate subtracts 1 MET for resting expenditure."],
    )


class Availability(Contract):
    age_years: Adult
    intake_kcal: Nonnegative
    net_exercise_kcal: Nonnegative
    fat_free_mass_kg: Weight


@register(
    "energy-availability",
    "ioc-ea",
    "ioc-ea",
    "Daily (intake − net exercise expenditure) / fat-free mass.",
    "Use the same day and net exercise energy above rest. No diagnostic threshold, REDs assessment or dietary prescription.",
    aliases=("exercise energy availability",),
    units={"kcal_kg_ffm_day": "kcal/kg/day"},
    kcal_kg_ffm_day=float,
)
def energy_available(x: Availability) -> Data:
    return dict(kcal_kg_ffm_day=(x.intake_kcal - x.net_exercise_kcal) / x.fat_free_mass_kg)
