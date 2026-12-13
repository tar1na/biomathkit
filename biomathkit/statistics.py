"""Descriptive statistics over supplied observations, with no imputation."""

from datetime import datetime
from math import cos, hypot, log, pi, sin, sqrt
from statistics import fmean, quantiles
from zoneinfo import ZoneInfo


def quartiles(seq: list[float]) -> list[float] | None:
    """Linear interpolation at 25%, 50%, 75% of the observed index span."""
    return quantiles(seq, n=4, method="inclusive") if len(seq) > 1 else None


def weighted_moments(values: list[float], weights: list[float]) -> tuple[float, float]:
    mean = fmean(values, weights)
    return mean, sqrt(fmean([(v - mean) ** 2 for v in values], weights))


def clock_sd(stamps: list[datetime], zone: ZoneInfo) -> float | None:
    angles = [
        (t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6) * pi / 43200
        for t in (s.astimezone(zone) for s in stamps)
    ]
    length = hypot(fmean(map(cos, angles)), fmean(map(sin, angles)))
    if length < 1e-12:
        return None
    return sqrt(-2 * log(min(1.0, length))) * 12 / pi
