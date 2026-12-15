"""Third-edition controls. Recompute from the question before exercising the API."""

import json
import re
from collections import Counter
from datetime import date, datetime
from decimal import Decimal as D
from itertools import combinations
from statistics import median

import pytest
from pydantic import ValidationError

from biomathkit import calculate

from .audit import ROOT
from .report import read_trial
from .wellness import AUDIT_SHA, OBSERVED_SHA, dataset, hit

ROWS = list(dataset(OBSERVED_SHA).values())
DATA = json.loads((ROOT / "data-sources.json").read_bytes())


def from_question(r):
    text = r["question"]
    method = r["calculator"]
    x = [D(z) for z in re.findall(r"[0-9]+(?:\.[0-9]+)?", text)]
    if method == "food-portion":
        energy, base, mass = x[-3:]
        return energy * mass / base
    if method == "nutrient-density":
        _, energy, fiber, target = x[-4:]
        return target * fiber / energy
    if method == "dietary-change":
        return (x[3] - x[2]) * 100 / x[2]
    if method == "nutrient-gaps":
        return max(D(0), 300 - (x[2] + x[3]) / 2)
    if method == "daily-intake":
        return (x[1] + x[2]) / (x[0] if "mg/kg/day" in text else 1)
    if method == "nutrient-conversion":
        return 40 * x[0]
    if method == "waist-ratios":
        return x[1] / x[2]
    if method == "bmi":
        if "No height" in text:
            return "missing"
        return 10000 * x[2] / x[1] ** 2
    if method == "weight-at-bmi":
        return x[2] * x[1] ** 2 / 10000
    if method == "body-surface-area":
        return (x[0] * x[1]).sqrt() / 60
    if method == "protein-requirement":
        kg, age = x
        index = 1 if "female" in text else 0
        return kg * D(str(DATA["protein-table"]["pairs"][int(age) - 3][index]))
    if method == "met-expenditure":
        met = 8 if "vigorous" in text else 4
        assert met == x[3]
        return x[4] * (met - int("net kcal" in text)) * x[2] / 60
    if method in ("sleep-midpoints", "sleep-variability"):
        times = [datetime.fromisoformat(t) for t in re.findall(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ", text)]
        a, b, c, d = times
        if "equally weighted" in text:
            return D(((b - a) + (d - c)).total_seconds()) / 7200
        delta = abs(((d - c) / 2 + c) - ((b - a) / 2 + a)).total_seconds() % 86400
        return D(min(delta, 86400 - delta)) / 3600
    if method == "sleep-efficiency":
        return x[-2] * 100 / x[-1]
    if method == "measurement-trend":
        pairs = re.findall(r"(\d{4}-\d\d-\d\d) = ([\d]+\.[\d]+)", text)
        days = [date.fromisoformat(d).toordinal() for d, _ in pairs]
        values = [D(v) for _, v in pairs]
        assert len(values) == 5
        if "Theil" in text:
            return median(
                (values[j] - values[i]) / (days[j] - days[i]) for i, j in combinations(range(5), 2)
            )
        if "moving" in text:
            return sum(values[-3:]) / 3
        return (values[-1] - values[0]) * (100 / values[0] if "percentage" in text else 1)
    if method == "lab-conversion":
        if "Lp(a)" in text:
            assert x[0] in [n for pair in DATA["lpa-table"]["pairs"] for n in pair]
            return "unsupported"
        (coeff,) = [
            c
            for source, c in [("TCHOL_E", "0.02586"), ("TRIGLY_E", "0.01129"), ("BIOPRO_L", "88.4")]
            if source in text
        ]
        assert x[1] == r["decimals"]
        return round(x[0] * D(coeff), int(x[1]))
    if method == "friedewald":
        return x[1] - (x[2] + x[3] / 5)
    if method == "pressure-summary":
        return x[1] + (x[0] - x[1]) / 3
    raise AssertionError(method)


def test_source_coverage():
    prior = list(dataset(AUDIT_SHA).values())
    assert Counter(r["group"] for r in ROWS) == Counter(r["group"] for r in prior)
    assert len(ROWS) == len({r["question"] for r in ROWS}) == 500
    assert {r["question"] for r in ROWS}.isdisjoint(r["question"] for r in prior)
    assert Counter(r["evidence"] for r in ROWS) == {"published_pair": 45, "derived": 435, "status": 20}
    assert {s for r in ROWS for s in r["data"]} == DATA.keys()
    methods = json.loads((ROOT / "sources.json").read_bytes())
    for i, r in enumerate(ROWS, 1):
        assert r["row"] == i and r["data"] and r["selection"]
        assert r["sources"] and set(r["sources"]) <= methods.keys()
        assert "SEQN" not in str(r) and "participant_id" not in str(r)
        if r["evidence"] == "published_pair":
            assert not hit(r, r["expected"] + 10 ** -r["decimals"])
            assert r["sample_count"] >= 10


def test_replay():
    for r in ROWS:
        ref = from_question(r)
        if isinstance(ref, str):
            assert ref == r["expected"]
        else:
            assert abs(D(str(r["expected"])) - ref) < D("1e-9"), r["row"]
        if ref == "missing":
            with pytest.raises(ValidationError) as err:
                calculate(r["calculator"], **r["inputs"])
            assert err.value.errors()[0]["loc"] == ("height_cm",)
            continue
        result = calculate(r["calculator"], **r["inputs"])["result"]
        if ref == "unsupported":
            assert not result["convertible"] and result["observation"]["issue"]
            continue
        for part in r["field"].split("."):
            result = result[int(part) if part.isdigit() else part]
        if r["decimals"] is not None:
            result = round(result, r["decimals"])
        assert result == pytest.approx(r["expected"], rel=0, abs=1e-9), r["row"]
        assert hit(r, result)


def test_old_trials_cannot_score_new_cases(tmp_path):
    (tmp_path / "trials").mkdir()
    trial = tmp_path / "trials/0001-direct.json"
    for old in [{}, {"source": AUDIT_SHA}]:
        trial.write_text(json.dumps(old))
        with pytest.raises(ValueError, match="do not match"):
            read_trial(tmp_path, 1, "direct", hit, ROWS[0], [], OBSERVED_SHA)


def test_output_instruction_does_not_relax_grading():
    from .wellness import ORIGINAL_SYSTEM, SYSTEM, parse

    assert SYSTEM.startswith(ORIGINAL_SYSTEM)
    assert "raw JSON" in SYSTEM
    with pytest.raises(ValueError):
        parse('```json\n{"answer": 42}\n```')
    assert not hit({"expected": 42}, "42")
    assert not hit({"expected": 42}, None)


def test_trial_sends_only_prompt_and_question(monkeypatch):
    import asyncio

    from . import wellness

    async def conversation(client, http, dep, tools, mode, system, user, parse):
        assert user == "Example question"
        assert system == "Server instructions\n" + wellness.GUIDE + "\n" + wellness.SYSTEM
        return {"value": parse('{"answer": 2}')}

    monkeypatch.setattr(wellness, "conversation", conversation)
    result = asyncio.run(
        wellness.trial(
            None,
            None,
            None,
            [],
            "Server instructions",
            "wellness",
            dict(
                question="Example question",
                expected=99,
                calculator="never-send",
                inputs={"private": 42},
            ),
        )
    )
    assert result == {"value": 2}
