from itertools import product

import pytest

from biomathkit import calculate
from examples.cases import BOUNDS, FOODS


def diet(**fields):
    return calculate("diet-optimization", **(dict(candidates=FOODS, limits=BOUNDS) | fields))["result"]


def test_enumeration():
    choices = [
        (x + 2 * y, x, y)
        for x, y in product(range(4), repeat=2)
        if 300 <= 100 * x + 200 * y <= 400 and 10 * x + 10 * y >= 25
    ]
    cost, x, y = min(choices)
    r = diet(candidates=[f | dict(increment_g=100) for f in FOODS])
    assert r["status"] == "optimal"
    assert r["cost"] == pytest.approx(cost)
    assert r["allocation_g"] == [{"a": 100 * x, "b": 100 * y}]
    assert r["daily_totals"][0]["energy_kcal"] == 300
    assert diet(budget=2)["status"] == "infeasible"
    assert diet(candidates=[FOODS[0] | dict(excluded=True), FOODS[1]])["allocation_g"] == []
    with pytest.raises(ValueError):
        diet(candidates=[FOODS[0], FOODS[0]])
    with pytest.raises(ValueError):
        diet(candidates=[FOODS[0] | dict(nutrients={})])
    with pytest.raises(ValueError):
        diet(limits=dict(energy_kcal={}))
    with pytest.raises(ValueError):
        diet(limits=dict(energy_kcal=dict(minimum=20, maximum=10)))


def test_changes():
    r = diet(
        objective="minimum_change",
        candidates=[FOODS[0] | dict(current_g=200), FOODS[1] | dict(current_g=100)],
    )
    assert r["objective_value"] == 0 and r["allocation_g"] == [dict(a=200, b=100)]
    assert r["daily_totals"][0]["protein_g"] == 30
    assert diet(limits={"protein_g": {"maximum": 4}})["cost"] == 0


def test_variety():
    args = dict(
        candidates=[f | dict(increment_g=100, max_meals=1) for f in FOODS],
        limits={"energy_kcal": {"minimum": 150}},
        days=2,
        meals_per_day=1,
        min_items=1,
    )
    r = calculate("meal-plan-optimization", **args)["result"]
    assert r["cost"] == pytest.approx(4)
    assert all(v["energy_kcal"] >= 150 for v in r["daily_totals"])
    assert (
        calculate("meal-plan-optimization", **(args | dict(days=3)))["result"]["status"] == "infeasible"
    )


def test_solver_lifecycle(monkeypatch):
    import sys
    from types import SimpleNamespace

    import scipy.optimize

    from biomathkit import SolverUnavailable
    from biomathkit.calculators.optimization import SLOTS

    with SLOTS, pytest.raises(SolverUnavailable):
        diet()
    with monkeypatch.context() as m:
        m.setitem(sys.modules, "scipy.optimize", None)
        with pytest.raises(SolverUnavailable):
            diet()
    for code, expected in [(1, "limit"), (2, "infeasible"), (3, "unbounded"), (4, "solver_error")]:

        def fake(*args, code=code, **kw):
            return SimpleNamespace(status=code)

        monkeypatch.setattr(scipy.optimize, "milp", fake)
        assert diet()["status"] == expected
    assert diet(candidates=[f | dict(available_g=0) for f in FOODS])["status"] == "solver_error"
