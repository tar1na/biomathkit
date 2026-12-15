"""Integrity checks, no network traffic and no model access."""

import csv
import hashlib
import json
from collections import Counter

import pytest
from pydantic import ValidationError

from biomathkit import calculate

from .audit import ROOT, V1_SHA, validate
from .report import read_trial
from .wellness import AUDIT_SHA, dataset, hit, parse


def test_audited_keys_and_evidence():
    rows, records = validate()
    assert rows == list(dataset(AUDIT_SHA).values())
    assert len({q["question"] for q in rows}) == 500
    assert Counter(q["template"] for q in rows) == {i: 10 if i <= 35 else 15 for i in range(1, 46)}
    with (ROOT / "audit.csv").open(encoding="utf-8") as file:
        assert list(csv.DictReader(file)) == [{k: str(v) for k, v in rec.items()} for rec in records]
    assert sum(r["prompt_changed"] for r in records) == 238
    assert sum(r["key_changed"] for r in records) == 12
    sources = json.loads((ROOT / "sources.json").read_text())
    evidence = json.loads((ROOT / "verification.json").read_text())
    assert evidence["dataset"] == AUDIT_SHA
    for key, digest in evidence["inputs"].items():
        assert hashlib.sha256((ROOT / key).read_bytes()).hexdigest() == digest
    assert evidence["status_checks"] == 20
    assert (
        set(evidence["automated"])
        == {k for k, v in sources.items() if v["checks"]}
        == set(evidence["page_hashes"])
    )
    guide = (ROOT / "AUDIT.md").read_text()
    assert all(src["url"] in guide for src in sources.values())
    assert set(evidence["manual"]) == {k for k, v in sources.items() if not v["checks"]}
    assert evidence["external_checks"] == 435
    assert sum(c["n"] for c in evidence["nhanes"].values()) == 29433
    assert all(c["maximum_absolute_difference"] <= c["allowed"] for c in evidence["nhanes"].values())


def test_calculator_agreement_after_freezing():
    for q in dataset(AUDIT_SHA).values():
        if q["expected"] == "missing":
            with pytest.raises(ValidationError) as error:
                calculate(q["calculator"], **q["inputs"])
            assert [(e["loc"], e["type"]) for e in error.value.errors()] == [(("height_cm",), "missing")]
            continue
        result = calculate(q["calculator"], **q["inputs"])["result"]
        if q["expected"] == "unsupported":
            assert result["convertible"] is False
            assert result["observation"]["issue"] and result["observation"]["value"] is None
            continue
        for field in q["field"].split("."):
            result = result[int(field) if field.isdigit() else field]
        assert result == pytest.approx(q["expected"], rel=0, abs=1e-10), q["row"]
        assert hit(q, float(format(result, ".6g")))
        assert not hit(q, None)


def test_questions_discriminate():
    rows = dataset(AUDIT_SHA)
    slopes = []
    for r in rows.values():
        k = r["template"]
        if k == 42:
            assert "TCHOL_E" in r["question"]
            assert not hit(r, r["inputs"]["value"] * 0.0259)
        elif k == 32:
            assert r["inputs"]["age_months"] != 12
        elif k == 29:
            assert "rolling" not in r["question"]
            obs = r["inputs"]["observations"]
            assert not hit(r, (obs[-1]["value"] - obs[0]["value"]) * 7 / 25)
            slopes.append(r["expected"])
        elif k == 27:
            assert not hit(r, rows[r["row"] + 1]["expected"])
    assert len(set(slopes)) == 10


def test_scorer_and_version_isolation(tmp_path):
    with pytest.raises(ValueError):
        dataset("unrecognized")
    assert not hit(dict(expected=0), False)
    assert not hit(dict(expected="missing"), "unsupported")
    assert not hit(dict(expected="unsupported"), None)
    assert parse('{"answer":"1.0"}') is None
    assert parse('{"answer":NaN}') is None
    for bad in ['{"answer":1,"answer":2}', '{"answer":0,"comment":1}', "answer 1"]:
        with pytest.raises(ValueError):
            parse(bad)
    (tmp_path / "trials").mkdir()
    trial = tmp_path / "trials/0001-direct.json"
    for rec in ({}, {"source": V1_SHA}):
        trial.write_text(json.dumps(rec))
        with pytest.raises(ValueError, match="do not match"):
            read_trial(tmp_path, 1, "direct", hit, {}, [], AUDIT_SHA)
