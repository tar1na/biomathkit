"""Observations use elapsed time in UTC, clock metrics use a named local timezone."""

from datetime import UTC, datetime
from math import fsum
from statistics import fmean, pstdev
from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import Field

from ..core import Age, Contract, Data, Positive, require
from ..quantities import Amounts, Keys, check_keys
from ..registry import register
from ..statistics import clock_sd, quartiles, weighted_moments

STAMP = Annotated[
    str,
    Field(
        pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$"
    ),
]
STAT = "descriptive_statistic"
ALL = (0, 125)


def utc(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp).astimezone(UTC)


class SleepState(Contract):
    start: STAMP
    epoch_seconds: Annotated[int, Field(ge=1, le=3600)]
    states: Annotated[str, Field(min_length=2, max_length=500000, pattern=r"^[01?]+$")]


@register(
    "sleep-regularity-index",
    "sri",
    "sri-2017",
    "SRI = 200 × fraction of equal valid state pairs 24 elapsed hours apart − 100.",
    "One state per equally spaced epoch. Use 1 for sleep, 0 for wake and ? for missing. Raw score without a minimum recording duration. Short series are illustrative.",
    ages=ALL,
    kind=STAT,
    score=float,
    valid_pairs=int,
    matched_pairs=int,
    coverage_fraction=float,
    pair_days=float,
)
def regularity(x: SleepState) -> Data:
    utc(x.start)
    day, rem = divmod(86400, x.epoch_seconds)
    require(not rem and len(x.states) > day, "Epoch must divide one day and provide pairs")
    count = matches = 0
    for a, b in zip(x.states[:-day], x.states[day:], strict=True):
        if a != "?" and b != "?":
            count += 1
            matches += int(a == b)
    require(count > 0, "No valid 24-hour pairs")
    fraction = count / (len(x.states) - day)
    return dict(
        score=200 * matches / count - 100,
        valid_pairs=count,
        matched_pairs=matches,
        coverage_fraction=fraction,
        pair_days=count / day,
        _missing=["state_pairs"] if fraction < 1 else [],
    )


class Episode(Contract):
    start: STAMP
    end: STAMP


class Nights(Contract):
    timezone: Annotated[str, Field(min_length=1, max_length=80)]
    episodes: Annotated[list[Episode], Field(min_length=2, max_length=366)]


@register(
    "sleep-variability",
    "circular-clock",
    "sleep-variability",
    "Elapsed sleep intervals with population SD. Clock SD in hours is 12/π × sqrt(−2 ln mean resultant length).",
    "One main sleep interval per night in chronological order. Duration spans onset to wake. Opposing clock times with no resultant direction return null.",
    ages=ALL,
    kind=STAT,
    mean_hours=float,
    duration_sd_hours=float,
    onset_sd_hours=float | None,
    wake_sd_hours=float | None,
    midpoint_sd_hours=float | None,
)
def variability(x: Nights) -> Data:
    try:
        zone = ZoneInfo(x.timezone)
    except ZoneInfoNotFoundError as e:
        raise ValueError("Unknown IANA zone") from e
    starts = [utc(a.start) for a in x.episodes]
    ends = [utc(a.end) for a in x.episodes]
    require(
        all(a >= b for a, b in zip(starts[1:], ends[:-1], strict=True)),
        "Unordered or overlapping intervals",
    )
    spans = [b - a for a, b in zip(starts, ends, strict=True)]
    hours = [v.total_seconds() / 3600 for v in spans]
    require(min(hours) > 0 and max(hours) <= 24, "Invalid sleep interval")
    midpoints = [a + v / 2 for a, v in zip(starts, spans, strict=True)]
    return dict(
        mean_hours=fmean(hours),
        duration_sd_hours=pstdev(hours),
        onset_sd_hours=clock_sd(starts, zone),
        wake_sd_hours=clock_sd(ends, zone),
        midpoint_sd_hours=clock_sd(midpoints, zone),
    )


Days = Annotated[int, Field(ge=0, le=7)]
Minutes = Annotated[float, Field(ge=0, le=10080)]


class Week(Age):
    moderate_minutes: Minutes
    vigorous_minutes: Minutes
    strength_days: Days
    vigorous_days: Days | None = None
    bone_days: Days | None = None
    balance_days: Days | None = None


@register(
    "physical-activity-adherence",
    "who-2020",
    "who-activity",
    "Ages 5–17 average ≥60 moderate-to-vigorous minutes daily. Adults ≥150 moderate-equivalent minutes weekly plus strength on two days.",
    "One complete week. For youth supply vigorous and bone-strengthening days. From 65 supply multicomponent balance and strength days. General population minimums only.",
    ages=(5, 125),
    kind="guideline_comparison",
    aerobic_minimum_met=bool,
    strength_met=bool,
    vigorous_met=bool | None,
    bone_met=bool | None,
    balance_met=bool | None,
    weekly_minutes=float,
)
def activity(x: Week) -> Data:
    require(
        x.months >= 60 and x.moderate_minutes + x.vigorous_minutes <= 10080, "Invalid age or duration"
    )
    child = x.months < 216
    older = x.months >= 65 * 12
    require(
        (x.balance_days is not None) == older
        and (x.vigorous_days is not None) == child
        and (x.bone_days is not None) == child,
        "Age-specific day counts required",
    )
    if x.vigorous_days is not None:
        require(bool(x.vigorous_days) == bool(x.vigorous_minutes), "Inconsistent vigorous activity")
    minutes = x.moderate_minutes + (1 if child else 2) * x.vigorous_minutes
    return dict(
        aerobic_minimum_met=minutes >= (420 if child else 150),
        strength_met=x.strength_days >= (3 if child else 2),
        vigorous_met=x.vigorous_days >= 3 if x.vigorous_days is not None else None,
        bone_met=x.bone_days >= 3 if x.bone_days is not None else None,
        balance_met=x.balance_days >= 3 if x.balance_days is not None else None,
        weekly_minutes=minutes,
    )


class Reading(Contract):
    at: STAMP
    mg_dl: Annotated[float, Field(gt=0, le=2000)]


class Series(Contract):
    readings: Annotated[list[Reading], Field(min_length=2, max_length=20000)]
    end: STAMP
    max_gap_minutes: Annotated[int, Field(ge=1, le=30)] = 5


@register(
    "glucose-monitoring",
    "duration-weighted",
    "cgm-consensus",
    "Weight each reading by elapsed time to the next reading or exclusive end, capped by max_gap_minutes. Report population SD, CV and percentages of observed time.",
    "Descriptive nonpregnancy bands in mg/dL. The window starts at the first reading. Unobserved time is excluded. No individual treatment targets.",
    ages=ALL,
    kind=STAT,
    mean_mg_dl=float,
    sd_mg_dl=float,
    cv_percent=float,
    time_percent=dict[str, float],
    observed_minutes=float,
    coverage_fraction=float,
    window_minutes=float,
)
def glucose(x: Series) -> Data:
    times = [utc(r.at) for r in x.readings] + [utc(x.end)]
    durations = [(b - a).total_seconds() for a, b in zip(times[:-1], times[1:], strict=True)]
    require(min(durations) > 0, "Strictly increasing observations required")
    weights = [min(s, x.max_gap_minutes * 60.0) for s in durations]
    observed = fsum(weights)
    window = fsum(durations)
    values = [r.mg_dl for r in x.readings]
    mean, sd = weighted_moments(values, weights)
    bands = dict.fromkeys(
        ["below_54", "54_to_below_70", "in_range", "above_180_to_250", "above_250"], 0.0
    )
    for v, w in zip(values, weights, strict=True):
        key = (
            "below_54"
            if v < 54
            else "54_to_below_70"
            if v < 70
            else "in_range"
            if v <= 180
            else "above_180_to_250"
            if v <= 250
            else "above_250"
        )
        bands[key] += w
    return dict(
        mean_mg_dl=mean,
        sd_mg_dl=sd,
        cv_percent=100 * sd / mean,
        time_percent={k: 100 * v / observed for k, v in bands.items()},
        observed_minutes=observed / 60,
        coverage_fraction=observed / window,
        window_minutes=window / 60,
        _missing=["intervals"] if observed < window else [],
    )


class Dose(Contract):
    at: STAMP
    mg: Positive


class Timing(Contract):
    bedtime: STAMP
    window_hours: Annotated[float, Field(gt=0, le=24)]
    doses: Annotated[list[Dose], Field(min_length=1, max_length=100)]


@register(
    "caffeine-timing",
    "pre-bed-window",
    "efsa-caffeine",
    "Sum recorded caffeine from bedtime minus window_hours through bedtime, including both endpoints.",
    "Logged doses during the preceding 24 hours only. No metabolic clearance or sleep effect is estimated.",
    ages=ALL,
    kind=STAT,
    within_window_mg=float,
    last_dose_hours_before=float,
)
def timing(x: Timing) -> Data:
    bed = utc(x.bedtime)
    hours = [(bed - utc(d.at)).total_seconds() / 3600 for d in x.doses]
    require(min(hours) >= 0 and max(hours) <= 24, "Dose outside recording day")
    return dict(
        within_window_mg=fsum(d.mg for h, d in zip(hours, x.doses, strict=True) if h <= x.window_hours),
        last_dose_hours_before=min(hours),
    )


class Diary(Contract):
    keys: Keys
    days: Annotated[list[Amounts | None], Field(min_length=1, max_length=366)]


class DailyStats(Contract):
    observed_days: int
    mean: float | None
    sd: float | None
    known_sum: float | None
    quartiles: list[float] | None
    coverage_fraction: float


@register(
    "dietary-intake-summary",
    "recorded-days",
    "dri-assessment",
    "Mean and population SD across reported days per nutrient. Include null placeholders for missing days.",
    "One daily total per consecutive local calendar day. Recording variability is not an estimate of physiological requirement.",
    ages=ALL,
    kind=STAT,
    calendar_days=int,
    summary=dict[str, DailyStats],
)
def summary(x: Diary) -> Data:
    check_keys(x.keys)
    for row in x.days:
        if row:
            check_keys(list(row))
    result = {}
    missing = []
    for k in x.keys:
        seq = [v for d in x.days if d and (v := d.get(k)) is not None]
        if len(seq) != len(x.days):
            missing.append(k)
        result[k] = DailyStats(
            observed_days=len(seq),
            quartiles=quartiles(seq),
            mean=fmean(seq) if seq else None,
            sd=pstdev(seq) if len(seq) > 1 else None,
            known_sum=fsum(seq) if seq else None,
            coverage_fraction=len(seq) / len(x.days),
        )
    return dict(calendar_days=len(x.days), summary=result, _missing=missing)
