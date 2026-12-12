"""Numerical checks against the seven-item ADA and eight-item FINDRISC editions."""

from itertools import product

import pytest

from biomathkit import calculate
from examples.cases import CASES


def test_ada_scoring():
    combinations = product(
        [(39, 0), (40, 1), (49, 1), (50, 2), (59, 2), (60, 3)],
        [("male", False, 1), ("female", False, 0), ("female", True, 1)],
        [False, True],
        [False, True],
        [False, True],
        range(4),
    )
    for (age, years), (sex, prior, extra), history, pressure, active, weight in combinations:
        result = calculate(
            "ada-risk",
            age_years=age,
            sex=sex,
            gestational_diabetes=prior,
            parent_or_sibling_history=history,
            hypertension=pressure,
            physically_active=active,
            weight_chart_points=weight,
        )["result"]
        score = years + extra + history + pressure + (not active) + weight
        assert result == {"points": score, "increased_risk": score >= 5}
    with pytest.raises(ValueError):
        calculate("ada-risk", **(CASES["ada-risk"][0] | {"gestational_diabetes": True}))


def test_findrisc_scoring():
    seen = set()
    combinations = product(
        [(44, 0), (45, 2), (54, 2), (55, 3), (64, 3), (65, 4)],
        [(24.9, 0), (25, 1), (30, 1), (30.1, 3)],
        [
            ("male", 93, 0),
            ("male", 94, 3),
            ("male", 102, 3),
            ("male", 103, 4),
            ("female", 79, 0),
            ("female", 80, 3),
            ("female", 88, 3),
            ("female", 89, 4),
        ],
        [("none", 0), ("extended", 3), ("first_degree", 5)],
        product([False, True], repeat=4),
    )
    for (age, years), (bmi, mass), (sex, cm, waist), (family, relative), (
        active,
        daily,
        bp,
        high,
    ) in combinations:
        result = calculate(
            "findrisc",
            sex=sex,
            age_years=age,
            weight_kg=bmi * 4,
            height_cm=200,
            waist_cm=cm,
            family=family,
            daily_activity_30_min=active,
            daily_fruit_or_vegetables=daily,
            bp_medication=bp,
            high_glucose_history=high,
        )["result"]
        expected = (
            years
            + mass
            + waist
            + relative
            + (0 if active else 2)
            + (0 if daily else 1)
            + (2 if bp else 0)
            + (5 if high else 0)
        )
        band = next(
            label
            for upper, label in [
                (6, "low"),
                (11, "slightly_elevated"),
                (14, "moderate"),
                (20, "high"),
                (26, "very_high"),
            ]
            if expected <= upper
        )
        assert result == {"points": expected, "band": band}
        seen.add(expected)
    assert seen == set(range(27))
