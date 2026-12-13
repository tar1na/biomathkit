"""Descriptive comparisons of explicitly comparable samples."""

from datetime import date
from itertools import combinations
from math import hypot, sqrt
from statistics import fmean, median, stdev
from typing import Annotated, Literal

from pydantic import Field

from ..core import Contract, Data, Nonnegative, Positive, require
from ..registry import register
from .laboratory import ALL, Label

STAT = "descriptive_statistic"


class Point(Contract):
    day: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")]
    value: Nonnegative | None


class Trend(Contract):
    analyte: Label
    unit: Label
    comparable: Literal[True]
    observations: Annotated[list[Point], Field(min_length=2, max_length=256)]
    window: Annotated[int, Field(ge=2, le=256)] = 2


class Window(Contract):
    day: str
    mean: float | None
    median: float | None


@register(
    "measurement-trend",
    "dated-observations",
    "sample-cv linregress theil-sen mad lab-limits",
    "Endpoint change, daily, monthly and yearly rates, least squares and Theil–Sen daily slopes, sample CV, raw MAD and trailing summaries.",
    "Confirm same analyte, units, specimen and comparable assays. One point per day. Use ratio scales for relative changes and CV. Nulls invalidate affected windows. No clinical significance inferred.",
    ages=ALL,
    kind=STAT,
    analyte=str,
    unit=str,
    change=float,
    relative_percent=float | None,
    percentage_points=float | None,
    elapsed_days=int,
    per_day=float,
    per_month=float,
    per_year=float,
    ols_per_day=float,
    theil_sen_per_day=float,
    cv_percent=float | None,
    mad=float,
    rolling=list[Window],
    observed_count=int,
)
def trend(x: Trend) -> Data:
    rows = x.observations
    days = [date.fromisoformat(r.day).toordinal() for r in rows]
    require(
        all(b > a for a, b in zip(days[:-1], days[1:], strict=True)), "Use distinct increasing dates"
    )
    require(x.window <= len(rows), "Window exceeds input")
    first, last = rows[0].value, rows[-1].value
    if first is None or last is None:
        raise ValueError("Both endpoints required")
    pts = [(d, r.value) for d, r in zip(days, rows, strict=True) if r.value is not None]
    vals = [v for _, v in pts]
    require(x.unit != "%" or max(vals) <= 100, "Invalid percentage")
    mid = median(vals)
    avg = fmean(vals)
    center = fmean(d for d, _ in pts)
    delta = last - first
    elapsed = days[-1] - days[0]
    rate = delta / elapsed
    rolling = []
    for j in range(x.window, len(rows) + 1):
        block = [r.value for r in rows[j - x.window : j] if r.value is not None]
        valid = len(block) == x.window
        rolling.append(
            Window(
                day=rows[j - 1].day,
                mean=fmean(block) if valid else None,
                median=median(block) if valid else None,
            )
        )
    return dict(
        analyte=x.analyte,
        unit=x.unit,
        change=delta,
        relative_percent=100 * delta / first if first else None,
        percentage_points=delta if x.unit == "%" else None,
        elapsed_days=elapsed,
        per_day=rate,
        per_month=rate * 365.2425 / 12,
        per_year=rate * 365.2425,
        ols_per_day=sum((d - center) * (v - avg) for d, v in pts)
        / sum((d - center) ** 2 for d, _ in pts),
        theil_sen_per_day=median((b - a) / (t - s) for (s, a), (t, b) in combinations(pts, 2)),
        cv_percent=100 * stdev(vals) / avg if avg else None,
        mad=median(abs(v - mid) for v in vals),
        rolling=rolling,
        observed_count=len(pts),
        _missing=[r.day for r in rows if r.value is None],
    )


class Variation(Contract):
    analyte: Label
    unit: Label
    baseline: Positive
    follow_up: Nonnegative
    analytical_cv_percent: Positive
    biological_cv_percent: Positive
    analytical_source: Annotated[str, Field(min_length=1, max_length=240)]
    biological_source: Annotated[str, Field(min_length=1, max_length=240)]
    comparable: Literal[True]


@register(
    "reference-change",
    "symmetric-rcv-95",
    "variation",
    "Two-sided 95% RCV (%) = 1.96 × √2 × hypot(CVa, CVi). Compare absolute relative change with the threshold.",
    "Two single, independent, comparable measurements with stable analytical variation and symmetric normally distributed variation. Caller must verify coefficients and suitability. No inference of disease.",
    ages=ALL,
    kind=STAT,
    rcv_percent=float,
    relative_percent=float,
    exceeds=bool,
    assumptions=Variation,
)
def rcv(x: Variation) -> Data:
    limit = 1.96 * sqrt(2) * hypot(x.analytical_cv_percent, x.biological_cv_percent)
    change = 100 * (x.follow_up - x.baseline) / x.baseline
    return dict(rcv_percent=limit, relative_percent=change, exceeds=abs(change) > limit, assumptions=x)
