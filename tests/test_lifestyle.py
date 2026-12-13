import pytest

from biomathkit import calculate
from examples.cases import CASES


def run(name, **kwargs):
    return calculate(name, **(CASES[name][0] | kwargs))["result"]


def test_sri():
    first = "1" * 8 + "0" * 16
    assert run("sleep-regularity-index", states=first * 2)["score"] == 100
    assert run("sleep-regularity-index", states=first + "0" * 8 + "1" * 16)["score"] == -100
    assert run("sleep-regularity-index", states=first + "?" * 12 + first[12:])["valid_pairs"] == 12
    for extra in [
        dict(states="?" * 48),
        dict(states="0" * 24),
        dict(epoch_seconds=501),
        dict(start="2026-03-10T00:00"),
    ]:
        with pytest.raises(ValueError):
            run("sleep-regularity-index", **extra)


def test_dst_and_midnight():
    episodes = [
        dict(start="2026-03-28T23:00:00+02:00", end="2026-03-29T07:00:00+03:00"),
        dict(start="2026-03-30T01:00:00+03:00", end="2026-03-30T08:00:00+03:00"),
    ]
    result = run("sleep-variability", episodes=episodes, timezone="Europe/Tallinn")
    assert result["mean_hours"] == 7
    assert result["onset_sd_hours"] == pytest.approx(1.005801, abs=0.00001)
    for extra in [
        dict(episodes=episodes[::-1]),
        dict(timezone="Bad/Bad"),
        dict(episodes=[episodes[0]] * 2),
    ]:
        with pytest.raises(ValueError):
            run("sleep-variability", **extra)


def test_cgm():
    values = [53, 54, 70, 180, 181, 250, 251]
    readings = [dict(at=f"2026-03-20T00:{i * 5:02d}:00Z", mg_dl=v) for i, v in enumerate(values)]
    out = run("glucose-monitoring", readings=readings, end="2026-03-20T00:35:00Z")
    assert out["time_percent"]["in_range"] == pytest.approx(200 / 7)
    assert out["time_percent"]["below_54"] == pytest.approx(100 / 7)
    assert sum(out["time_percent"].values()) == pytest.approx(100)
    assert (
        run("glucose-monitoring", readings=readings, end="2026-03-20T01:10:00Z", max_gap_minutes=5)[
            "coverage_fraction"
        ]
        == 0.5
    )
    with pytest.raises(ValueError):
        run("glucose-monitoring", readings=readings[::-1])


def test_days():
    with pytest.raises(ValueError):
        run("dietary-intake-summary", days=[{"protein_g": 1}], keys=["oops"])
    assert (
        run("dietary-intake-summary", days=[None, {}], keys=["iron_mg"])["summary"]["iron_mg"]["mean"]
        is None
    )
    assert (
        run("dietary-intake-summary", days=[{"iron_mg": 0}, None], keys=["iron_mg"])["summary"][
            "iron_mg"
        ]["mean"]
        == 0
    )
    with pytest.raises(ValueError):
        run("caffeine-timing", doses=[dict(at="2026-03-21T00:00Z", mg=10)])
    with pytest.raises(ValueError):
        run("physical-activity-adherence", age_years=4)


def test_clock_and_week():
    opposite = [
        dict(start="2026-03-19T02:00:00Z", end="2026-03-19T07:00:00Z"),
        dict(start="2026-03-19T14:00:00Z", end="2026-03-19T19:00:00Z"),
    ]
    assert run("sleep-variability", episodes=opposite)["onset_sd_hours"] is None
    r = run(
        "physical-activity-adherence",
        age_years=16,
        moderate_minutes=390,
        vigorous_days=3,
        bone_days=3,
        strength_days=3,
    )
    assert r["aerobic_minimum_met"] and r["vigorous_met"] and r["bone_met"]
    assert run("physical-activity-adherence", age_years=65, balance_days=2)["balance_met"] is False
    r = run("dietary-intake-summary", days=[{"fiber_g": 1}, {"fiber_g": 3}])
    assert r["summary"]["fiber_g"]["sd"] == 1


def test_percentiles():
    row = run("dietary-intake-summary", days=[{"fiber_g": 1}, None, {"fiber_g": 3}])["summary"][
        "fiber_g"
    ]
    assert row["quartiles"] == [1.5, 2, 2.5]
    assert row["coverage_fraction"] == pytest.approx(2 / 3)
