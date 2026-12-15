import hashlib
import json
from collections import Counter

import pytest
from pydantic import ValidationError

from biomathkit import calculate

from .audit import V1_SHA
from .cases import DATA, questions
from .wellness import hit, parse


def test_independent_answers():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == V1_SHA
    rows = questions()
    assert rows == json.loads(DATA.read_text())
    assert len({q["question"] for q in rows}) == len(rows) == 500
    assert sorted(Counter(q["group"] for q in rows).values()) == [20, 30, 40, 50, 50, 60, 75, 75, 100]
    for q in rows:
        if q["expected"] == "missing":
            with pytest.raises(ValidationError):
                calculate(q["calculator"], **q["inputs"])
            continue
        result = calculate(q["calculator"], **q["inputs"])["result"]
        for k in q["field"].split("."):
            result = result[int(k) if k.isdigit() else k]
        if q["expected"] == "unsupported":
            assert result is None
        else:
            assert hit(q, result), q["row"]
        assert not hit(q, None)


def test_replies():
    assert parse('{"answer": 2.5}') == 2.5
    assert parse('{"answer": false}') is None
    assert parse('{"answer": "unsupported"}') == "unsupported"
    assert not hit(dict(expected=1), "missing")


def test_medcalc_scoring():
    from .scoring import extract, hit

    assert extract('{"Answer": "str(1+2)"}', 5) is None
    assert extract('{"Answer": "2/29/2024"}', 13) == "02/29/2024"
    assert extract('{"Answer": "2/29/2023"}', 68) is None
    assert extract('{"Answer": [32, 4]}', 69) == [32, 4]
    assert extract('{"Answer": "5 out of 9"}', 25) == 5
    assert extract('{"Answer": "22.5%"}', 46) == 0.225
    case = {"Calculator ID": "5", "Ground Truth Answer": "90", "Lower Limit": "89", "Upper Limit": "91"}
    assert all(hit(case, n) for n in (89, 90, 91))
    assert not any(hit(case, n) for n in (None, 88.9, 91.1))


def test_report_distinguishes_stops_and_losses():
    from .report import metrics

    rows = []
    for baseline, correct, stop in [(True, False, "ambiguous"), (False, True, ""), (False, False, "")]:
        result = dict(
            correct=correct,
            stop=stop,
            answered=not stop,
            error="",
            methods="",
            matched=False,
            calls=1,
            rejected=0,
            repeated=0,
            seconds=1,
            tokens=3,
        )
        rows.append(dict(previous={}, results=dict(direct=dict(correct=baseline), compact=result)))
    stats = metrics(rows, "compact")
    assert stats["gains"] == stats["losses"] == stats["stops"] == 1
    assert stats["correct"] == 1 and stats["n"] == 3
    assert stats["reasons"] == {"ambiguous": 1} and stats["answered"] == 2
