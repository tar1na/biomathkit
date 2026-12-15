"""Small bounded LP/MILP problems on externally supplied per-100 g compositions."""

from math import fsum, isclose
from threading import BoundedSemaphore
from typing import Annotated, Any, Literal

from pydantic import Field

from ..core import Contract, Data, Nonnegative, require
from ..quantities import Identifier, check_keys
from ..registry import register

type Grams = Annotated[float, Field(ge=0, le=50000)]
type Step = Annotated[float, Field(ge=0.01, le=50000)]
type SlotCount = Annotated[int, Field(ge=1, le=42)]
SLOTS = BoundedSemaphore(1)
REFS = "cost-diet linear-diet highs"
NOTE = "Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred."


class SolverUnavailable(RuntimeError):
    """The optional solver cannot accept this calculation."""


class Food(Contract):
    id: Identifier
    nutrients: dict[str, Nonnegative]
    cost_per_100g: Nonnegative
    min_g: Grams = 0
    max_g: Grams
    current_g: Grams = 0
    available_g: Nonnegative | None = None
    excluded: bool = False
    increment_g: Step | None = None
    max_meals: SlotCount | None = None
    preference_penalty: Nonnegative = 0


class Bound(Contract):
    minimum: Nonnegative | None = None
    maximum: Nonnegative | None = None


class Problem(Contract):
    candidates: Annotated[list[Food], Field(min_length=1, max_length=64)]
    limits: Annotated[dict[str, Bound], Field(min_length=1, max_length=48)]
    objective: Literal["minimum_cost", "minimum_change"] = "minimum_cost"
    budget: Nonnegative | None = None


class Plan(Problem):
    days: Annotated[int, Field(ge=1, le=7)]
    meals_per_day: Annotated[int, Field(ge=1, le=6)]
    min_items: Annotated[int, Field(ge=1, le=64)] = 1
    minimum_serving_g: Step = 1
    per_meal: dict[str, Bound] = Field(default_factory=dict)


class Slack(Contract):
    above_minimum: float | None
    below_maximum: float | None


OUTPUT: Data = dict(
    status=str,
    objective=str,
    objective_value=float | None,
    cost=float | None,
    allocation_g=list[dict[str, float]],
    daily_totals=list[dict[str, float]],
    margins=list[dict[str, Slack]],
)


@register(
    "diet-optimization",
    "bounded-diet",
    REFS,
    "Minimize daily cost or absolute gram changes from current intake, plus optional per-100 g penalties. Limits and min/max weights apply per day.",
    NOTE,
    kind="optimization",
    ages=(0, 125),
    **OUTPUT,
)
def diet(x: Problem) -> Data:
    return optimize(x)


@register(
    "meal-plan-optimization",
    "bounded-meals",
    REFS,
    "Optimize multiple days with optional serving increments, meal constraints, minimum variety per meal and total appearance caps. Allocations are ordered by day then meal.",
    NOTE,
    kind="optimization",
    ages=(0, 125),
    **OUTPUT,
)
def meals(x: Plan) -> Data:
    return optimize(x)


def optimize(p: Problem) -> Data:
    if not SLOTS.acquire(blocking=False):
        raise SolverUnavailable("Solver occupied")
    try:
        try:
            from scipy.optimize import Bounds, LinearConstraint, milp  # type: ignore[import-untyped]
        except ImportError as exc:
            raise SolverUnavailable("Install biomathkit[optimization]") from exc
        return _solve(p, Bounds, LinearConstraint, milp)
    finally:
        SLOTS.release()


def _solve(p: Problem, bounds: Any, constraint: Any, solver: Any) -> Data:
    import numpy as np

    foods = p.candidates
    n = len(foods)
    plan = p if isinstance(p, Plan) else None
    days, m = (plan.days, plan.meals_per_day) if plan else (1, 1)
    slots = days * m
    size = n * slots
    require(size <= 384 and len({f.id for f in foods}) == n, "Use unique IDs and at most 384 item slots")
    per_meal = plan.per_meal if plan else {}
    names = sorted(p.limits.keys() | per_meal.keys())
    check_keys(names)
    require(len(names) <= 48, "Too many constraints")
    for b in [*p.limits.values(), *per_meal.values()]:
        require(b.minimum is not None or b.maximum is not None, "Empty interval")
        require(b.minimum is None or b.maximum is None or b.minimum <= b.maximum, "Reversed interval")
    for f in foods:
        require(set(names) <= f.nutrients.keys(), "Incomplete constrained composition")
        check_keys(list(f.nutrients))
        require(f.min_g <= f.max_g, "Invalid food bounds")
        require(plan is not None or f.max_meals is None, "Meal caps require a plan")
    # Columns: portions per slot, presence flags for meal plans, absolute daily deviations.
    off = size * (2 if plan else 1)
    change = p.objective == "minimum_change"
    dim = off + (n * days if change else 0)
    cost = np.zeros(dim)
    money = np.zeros(dim)
    step = np.array([f.increment_g or 1.0 for f in foods])
    hi = np.full(dim, np.inf)
    integer = np.zeros(dim, dtype=int)
    matrix = []
    lower = []
    upper = []

    def add(row: Any, lo: float | None = None, up: float | None = None) -> None:
        matrix.append(row)
        lower.append(-np.inf if lo is None else lo)
        upper.append(np.inf if up is None else up)

    def limit_rows(start: int, count: int, rules: dict[str, Bound]) -> None:
        for key, bnd in rules.items():
            row = np.zeros(dim)
            row[start : start + n * count] = np.tile(
                step * np.array([f.nutrients[key] for f in foods]) / 100, count
            )
            add(row, bnd.minimum, bnd.maximum)

    for t in range(slots):
        start = t * n
        for i, f in enumerate(foods):
            j = start + i
            integer[j] = int(f.increment_g is not None)
            hi[j] = 0.0 if f.excluded else f.max_g / step[i]
            money[j] = f.cost_per_100g * step[i] / 100
            cost[j] = f.preference_penalty * step[i] / 100
            if plan:
                integer[size + j] = 1
                hi[size + j] = 1
                row = np.zeros(dim)
                row[j] = step[i]
                row[size + j] = -f.max_g
                add(row, up=0)
                row = row.copy()
                row[size + j] = -plan.minimum_serving_g
                add(row, lo=0)
        if plan:
            row = np.zeros(dim)
            row[size + start : size + start + n] = 1
            add(row, lo=plan.min_items)
            limit_rows(start, 1, per_meal)
    for d in range(days):
        start = d * m * n
        limit_rows(start, m, p.limits)
        for i, f in enumerate(foods):
            row = np.zeros(dim)
            row[start + i : start + m * n : n] = step[i]
            add(row, f.min_g, f.max_g)
            if change:
                j = off + d * n + i
                cost[j] = 1
                plus = row.copy()
                plus[j] = -1
                add(plus, up=f.current_g)
                minus = -row
                minus[j] = -1
                add(minus, up=-f.current_g)
    for i, f in enumerate(foods):
        if f.available_g is not None:
            row = np.zeros(dim)
            row[i:size:n] = step[i]
            add(row, up=f.available_g)
        if f.max_meals is not None:
            row = np.zeros(dim)
            row[size + i : off : n] = 1
            add(row, up=f.max_meals)
    if not change:
        cost += money
    if p.budget is not None:
        add(money, up=p.budget)
    result = solver(
        cost,
        integrality=integer,
        bounds=bounds(np.zeros(dim), hi),
        constraints=constraint(np.array(matrix), lower, upper),
        options=dict(time_limit=3.0, node_limit=20000, mip_rel_gap=0.0),
    )
    if result.status != 0:
        return dict(
            _warnings=[
                "No optimal plan was returned. Check the solver status before using any allocation."
            ],
            status={1: "limit", 2: "infeasible", 3: "unbounded"}.get(result.status, "solver_error"),
            objective=p.objective,
            objective_value=None,
            cost=None,
            allocation_g=[],
            daily_totals=[],
            margins=[],
        )
    # Reconstruct quantities and verify all constraints from the actual returned values.
    allocation = []
    for t in range(slots):
        meal = {}
        for i, f in enumerate(foods):
            value = float(result.x[t * n + i])
            meal[f.id] = max(0.0, round(value) * f.increment_g if f.increment_g else value)
        allocation.append(meal)
    return verify(p, allocation, float(result.fun), names)


def verify(p: Problem, allocation: list[dict[str, float]], objective: float, names: list[str]) -> Data:
    plan = p if isinstance(p, Plan) else None
    m = plan.meals_per_day if plan else 1
    costs = []
    penalties = []
    totals = []
    margins = []
    eps = 1e-6

    def nutrients(grams: dict[str, float]) -> dict[str, float]:
        return {key: fsum(grams[f.id] * f.nutrients[key] / 100 for f in p.candidates) for key in names}

    def check(row: dict[str, float], rules: dict[str, Bound]) -> dict[str, Slack]:
        out = {}
        for name, b in rules.items():
            a = None if b.minimum is None else row[name] - b.minimum
            z = None if b.maximum is None else b.maximum - row[name]
            require((a is None or a >= -eps) and (z is None or z >= -eps), "Nutrient limit violated")
            out[name] = Slack(above_minimum=a, below_maximum=z)
        return out

    for f in p.candidates:
        amounts = [meal[f.id] for meal in allocation]
        require(not f.excluded or max(amounts) == 0, "Exclusion violated")
        require(f.available_g is None or fsum(amounts) <= f.available_g + eps, "Availability violated")
        require(
            f.max_meals is None or sum(v > 0 for v in amounts) <= f.max_meals, "Appearance cap violated"
        )
        costs.append(fsum(amounts) * f.cost_per_100g / 100)
        penalties.append(fsum(amounts) * f.preference_penalty / 100)
    for start in range(0, len(allocation), m):
        day = allocation[start : start + m]
        if plan:
            for meal in day:
                require(
                    sum(g > 0 for g in meal.values()) >= plan.min_items
                    and all(g == 0 or g + eps >= plan.minimum_serving_g for g in meal.values()),
                    "Serving rule violated",
                )
                check(nutrients(meal), plan.per_meal)
        amounts_day = {f.id: fsum(meal[f.id] for meal in day) for f in p.candidates}
        for f in p.candidates:
            g = amounts_day[f.id]
            require(f.min_g - eps <= g <= f.max_g + eps, "Daily bounds violated")
            if p.objective == "minimum_change":
                penalties.append(abs(g - f.current_g))
        totals.append(nutrients(amounts_day))
        margins.append(check(totals[-1], p.limits))
    cost = fsum(costs)
    require(p.budget is None or cost <= p.budget + eps, "Budget violated")
    expected = fsum(penalties) + (cost if p.objective == "minimum_cost" else 0)
    require(isclose(expected, objective, abs_tol=eps), "Objective mismatch")
    return dict(
        status="optimal",
        objective=p.objective,
        objective_value=expected,
        cost=cost,
        allocation_g=allocation,
        daily_totals=totals,
        margins=margins,
    )
