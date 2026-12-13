from datetime import date, timedelta
from statistics import median

import pytest

from biomathkit import calculate
from examples.cases import CASES


def trend(values, **kw):
    data = (
        CASES["measurement-trend"][0]
        | dict(
            observations=[
                dict(day=str(date(2024, 2, 28) + timedelta(days=i * i)), value=v)
                for i, v in enumerate(values)
            ]
        )
        | kw
    )
    return calculate("measurement-trend", **data)


def test_stats():
    from scipy import stats

    values = [30, 55, 43, 21, 86, 59, 64, 92, 55]
    t = [i * i for i in range(len(values))]
    r = trend(values, window=3)["result"]
    assert r["ols_per_day"] == pytest.approx(stats.linregress(t, values).slope)
    assert r["theil_sen_per_day"] == pytest.approx(stats.theilslopes(values, t).slope)
    assert r["cv_percent"] == pytest.approx(stats.variation(values, ddof=1) * 100)
    assert r["mad"] == stats.median_abs_deviation(values)
    assert r["rolling"][-1]["median"] == median(values[-3:])
    assert r["per_year"] == pytest.approx(25 * 365.2425 / 64)
    assert r["per_month"] == pytest.approx(r["per_year"] / 12)
    assert trend([0, 0], unit="g/L")["result"]["cv_percent"] is None
    gap = trend([10, None, 40])
    assert not gap["quality"]["complete"] and gap["result"]["rolling"][0]["mean"] is None
    assert calculate("reference-change", **CASES["reference-change"][0])["result"]["exceeds"]
    for v in ([None, 1], [1, 101]):
        with pytest.raises(ValueError):
            trend(v)


def audit(*rows):
    return calculate("lab-panel", measurements=list(rows))["result"]["issues"]


def test_audit():
    row = dict(analyte="total_cholesterol", value=5.2, unit="mmol/L", sample_id="A")
    h = row | dict(analyte="hdl_cholesterol", value=1.4)
    n = row | dict(analyte="non_hdl_cholesterol", value=5.8)
    assert audit(row, h, n) == ["check_rounding_or_values:non_hdl_cholesterol"]
    assert not audit(row, h, n | dict(value=3.8))
    assert audit(row, h | dict(value=6)) == ["negative_difference:total_cholesterol"]
    for text, expected in [
        ("5,2", "ambiguous_separator"),
        ("5.1", "transcription_mismatch"),
        ("x", "unparsed_number"),
    ]:
        assert audit(row | dict(reported=text)) == ["0:" + expected]
    assert not audit(row | dict(reported="5.20"))
    assert audit(row, row | dict(value=6)) == ["conflict:total_cholesterol"]
    assert audit(dict(analyte="hematocrit", unit="L/L", value=45)) == ["0:invalid_percent"]
