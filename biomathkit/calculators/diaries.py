"""Caller-supplied dietary logs. No interpolation or food database."""

from math import fsum
from statistics import fmean
from typing import Annotated, Literal

from pydantic import Field

from ..core import Contract, Data, Nonnegative, Positive, Weight, require
from ..quantities import Amounts, Identifier, Keys
from ..registry import register
from .assessment import REFS, Intake, exposure_reference, exposure_warnings, intake_targets
from .lifestyle import Diary, summary
from .nutrition import LifeStage

ALL = (0, 125)


class GapDiary(LifeStage):
    profile: Literal["us_canada", "efsa"] = "us_canada"
    keys: Keys
    records: Annotated[list[Amounts | None], Field(min_length=1, max_length=366)]


class Gap(Contract):
    nutrient: str
    observed_days: int
    mean: float | None
    reference_type: str | None
    reference_value: float | None
    gap: float | None
    percent_short: float | None
    targets: dict[str, float]


def person(x: LifeStage) -> Data:
    return x.model_dump(include=set(LifeStage.model_fields))


@register(
    "nutrient-gaps",
    "recorded-gaps",
    REFS,
    "Rank complete daily means by positive shortfall as a percentage of RDA or AI. Report EAR separately when available.",
    "Describes recorded days only. A gap does not establish deficiency. Compare like forms and one life stage. US/Canada needs local DRI files.",
    ages=ALL,
    kind="guideline_comparison",
    aliases=("multi day adequacy", "nutrient gaps", "intake shortfall"),
    calendar_days=int,
    comparisons=list[Gap],
)
def gaps(x: GapDiary) -> Data:
    log = summary(Diary(keys=x.keys, days=x.records))
    rows = []
    for key in x.keys:
        stats = log["summary"][key]
        targets = intake_targets(Intake(**person(x), profile=x.profile, nutrient=key))
        ref = next((k for k in ("RDA", "AI") if k in targets), None)
        target = targets[ref] if ref else None
        gap = max(target - stats.mean, 0.0) if target and stats.observed_days == len(x.records) else None
        rows.append(
            Gap(
                nutrient=key,
                observed_days=stats.observed_days,
                mean=stats.mean,
                targets=targets,
                reference_type=ref,
                reference_value=target,
                gap=gap,
                percent_short=100 * gap / target if target and gap is not None else None,
            )
        )
    rows.sort(key=lambda r: (-(r.percent_short if r.percent_short is not None else -1), r.nutrient))
    return dict(calendar_days=len(x.records), comparisons=rows, _missing=log["_missing"])


class Change(Contract):
    keys: Keys
    before: Annotated[list[Amounts | None], Field(min_length=1, max_length=366)]
    after: Annotated[list[Amounts | None], Field(min_length=1, max_length=366)]


class Comparison(Contract):
    before_mean: float | None
    after_mean: float | None
    before_days: int
    after_days: int
    change: float | None
    relative_percent: float | None


@register(
    "dietary-change",
    "daily-mean-change",
    "dri-assessment",
    "Subtract complete period means per nutrient. Relative change uses the first period as baseline.",
    "Keep diary methods and nutrient units comparable. Missing days suppress the change. A zero baseline has no relative change.",
    ages=ALL,
    kind="descriptive_statistic",
    aliases=("compare diets", "dietary periods"),
    differences=dict[str, Comparison],
)
def changes(x: Change) -> Data:
    logs = [summary(Diary(keys=x.keys, days=d)) for d in (x.before, x.after)]
    missing = sorted(set(logs[0]["_missing"] + logs[1]["_missing"]))
    result = {}
    for key in x.keys:
        a, b = [d["summary"][key] for d in logs]
        diff = None if key in missing else b.mean - a.mean
        result[key] = Comparison(
            before_mean=a.mean,
            after_mean=b.mean,
            before_days=a.observed_days,
            after_days=b.observed_days,
            change=diff,
            relative_percent=100 * diff / a.mean if diff is not None and a.mean else None,
        )
    return dict(differences=result, _missing=missing)


class ProteinPortion(Contract):
    id: Identifier
    meal: Identifier
    source: Literal["plant", "animal", "other", "unknown"]
    protein_g: Nonnegative | None


class ProteinDay(Contract):
    items: Annotated[list[ProteinPortion], Field(min_length=1, max_length=256)]
    weight_kg: Weight | None = None


@register(
    "protein-distribution",
    "protein-shares",
    "usda-portion proteins",
    "Sum consumed protein per source and meal. Divide complete totals by body mass or total protein for relative values.",
    "Source categories are supplied by the caller. Unknown origin stays separate. Missing grams suppress percentages. No protein prescription.",
    ages=ALL,
    kind="arithmetic",
    aliases=("protein by meal", "protein sources", "plant protein share"),
    units={"total_g": "g", "known_g": "g", "g_per_kg": "g/kg"},
    total_g=float | None,
    known_g=float,
    g_per_kg=float | None,
    source_g=dict[str, float | None],
    meal_g=dict[str, float | None],
    source_percent=dict[str, float] | None,
    meal_percent=dict[str, float] | None,
)
def distribution(x: ProteinDay) -> Data:
    require(len({i.id for i in x.items}) == len(x.items), "Duplicate food entry")
    missing = [i.id for i in x.items if i.protein_g is None]
    known = fsum(i.protein_g for i in x.items if i.protein_g is not None)

    def split(field: str) -> dict[str, float | None]:
        parts: dict[str, list[float | None]] = {}
        for i in x.items:
            parts.setdefault(getattr(i, field), []).append(i.protein_g)
        return {
            key: None if None in vs else fsum(v for v in vs if v is not None)
            for key, vs in parts.items()
        }

    def shares(groups: dict[str, float | None]) -> dict[str, float] | None:
        return (
            {k: 100 * v / known for k, v in groups.items() if v is not None}
            if known and not missing
            else None
        )

    meals = split("meal")
    sources = split("source")
    return dict(
        total_g=None if missing else known,
        known_g=known,
        g_per_kg=known / x.weight_kg if x.weight_kg and not missing else None,
        meal_g=meals,
        source_g=sources,
        source_percent=shares(sources),
        meal_percent=shares(meals),
        _missing=missing,
    )


class EnergyDay(Contract):
    intake_kcal: Nonnegative | None
    expenditure_kcal: Positive | None


class Balance(Contract):
    days: Annotated[list[EnergyDay | None], Field(min_length=1, max_length=366)]
    estimated_expenditure: bool


@register(
    "energy-balance",
    "recorded-energy",
    "dri-energy-2023 atwater",
    "Daily difference = energy intake − total energy expenditure. Average only observed pairs.",
    "Use complete, same-day totals. No prediction of weight change. Estimated expenditure and food logs carry uncertainty.",
    ages=ALL,
    kind="arithmetic",
    aliases=("energy balance", "calorie deficit"),
    units={"total_kcal": "kcal", "mean_kcal_day": "kcal/day"},
    daily_kcal=list[float | None],
    total_kcal=float | None,
    mean_kcal_day=float | None,
    observed_days=int,
)
def balance(x: Balance) -> Data:
    days = [
        d.intake_kcal - d.expenditure_kcal
        if d and d.intake_kcal is not None and d.expenditure_kcal is not None
        else None
        for d in x.days
    ]
    vals = [v for v in days if v is not None]
    return dict(
        daily_kcal=days,
        observed_days=len(vals),
        total_kcal=fsum(vals) if len(vals) == len(days) else None,
        mean_kcal_day=fmean(vals) if vals else None,
        _missing=[f"day {i + 1}" for i, v in enumerate(days) if v is None],
        _estimated=["expenditure_kcal"] if x.estimated_expenditure else [],
        _notes=["The balance uses estimated energy expenditure."] if x.estimated_expenditure else [],
    )


class Product(Contract):
    id: Identifier
    amounts: Annotated[list[Nonnegative | None], Field(min_length=1, max_length=366)]


class Schedule(LifeStage):
    nutrient: Identifier
    profile: Literal["us_canada", "efsa"] = "us_canada"
    food: Annotated[list[Nonnegative | None], Field(min_length=1, max_length=366)]
    fortified: Annotated[list[Nonnegative | None], Field(min_length=1, max_length=366)]
    products: Annotated[list[Product], Field(min_length=1, max_length=50)]
    exclude_ids: list[Identifier] = Field(default_factory=list, max_length=50)


class ExposureDay(Contract):
    day_index: int
    total: float | None
    compared: float | None
    above_ul: bool | None
    active_ids: list[str]
    overlap: bool | None


@register(
    "supplement-schedule",
    "scheduled-exposure",
    REFS,
    "Apply the source-specific upper limit separately each day for one nutrient form. Report overlapping products, peak, and mean only over a complete schedule.",
    "One daily amount per product. Use zero for a confirmed day off and null for unknown. A daily comparison cannot establish safety. No dose advice. US/Canada needs local DRI files.",
    ages=ALL,
    kind="guideline_comparison",
    aliases=("supplement overlap", "irregular supplement schedule", "remove a supplement"),
    nutrient=str,
    ul=float | None,
    scope=str,
    daily=list[ExposureDay],
    mean_daily=float | None,
    peak_daily=float | None,
    days_above_ul=list[int],
    overlap_days=list[int],
)
def schedule(x: Schedule) -> Data:
    n = len(x.food)
    ids = {p.id for p in x.products}
    require(
        len(ids) == len(x.products)
        and len(set(x.exclude_ids)) == len(x.exclude_ids)
        and set(x.exclude_ids) <= ids,
        "Invalid source IDs",
    )
    require(len(x.fortified) == n and all(len(p.amounts) == n for p in x.products), "Unequal day counts")
    products = [p for p in x.products if p.id not in x.exclude_ids]
    base = Intake(**person(x), nutrient=x.nutrient, profile=x.profile)
    limit, scope = exposure_reference(base)
    missing = []
    rows = []
    totals = []
    for i, (food, added) in enumerate(zip(x.food, x.fortified, strict=True)):
        active = [p.id for p in products if p.amounts[i]]
        unknown = [p.id for p in products if p.amounts[i] is None]
        vals = [p.amounts[i] for p in products]
        components = [food, added, *vals]
        covered = (
            components
            if scope == "all_sources"
            else [added, *vals]
            if scope == "added_and_supplemental"
            else vals
        )
        if None in components:
            missing.append(f"day {i + 1}")
        total = None if None in components else fsum(v for v in components if v is not None)
        compared = None if None in covered else fsum(v for v in covered if v is not None)
        if total is not None:
            totals.append(total)
        rows.append(
            ExposureDay(
                day_index=i + 1,
                total=total,
                compared=compared,
                above_ul=compared > limit if limit is not None and compared is not None else None,
                active_ids=active,
                overlap=True if len(active) > 1 else None if unknown else False,
            )
        )
    above = [r.day_index for r in rows if r.above_ul]
    warnings = exposure_warnings(limit, bool(above))
    if missing:
        warnings.append(
            "The supplement log is incomplete. Daily totals and comparisons may be unavailable."
        )
    return dict(
        _warnings=warnings,
        nutrient=x.nutrient,
        scope=scope,
        ul=limit,
        daily=rows,
        mean_daily=fmean(totals) if not missing else None,
        peak_daily=max(totals) if not missing else None,
        days_above_ul=above,
        overlap_days=[r.day_index for r in rows if r.overlap],
        _missing=missing,
    )
