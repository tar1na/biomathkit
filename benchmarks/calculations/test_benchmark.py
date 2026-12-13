"""Offline regression tests. No endpoint, credentials or paid requests needed."""

import json
from pathlib import Path
from unittest.mock import Mock

import pytest
from evaluate import CASES, MODELS, correct, parse, trial
from report import audit, build, hit, readme_table

ROOT = Path(__file__).parent


def test_output_format_and_tolerance():
    assert parse('Text {"answer":9}\n```json\n{"answer": 2.3}\n```')[0] == 2.3
    assert parse('{"answer":null}')[0] is None
    for invalid in ["{}", '{"answer":false}', '{"answer":"1.0"}', '{"answer":NaN}', "I cannot answer"]:
        with pytest.raises(ValueError):
            parse(invalid)
    assert correct(dict(id="test", expected=100), 101)
    assert not correct(dict(id="test", expected=100), 101.01)
    assert correct(dict(id="test", expected=0), 0.001)
    assert hit(CASES[6], dict(status="invalid_answer", answer=None)) == 0
    assert hit(CASES[6], dict(status="answered", answer=None)) == 1
    assert not correct(CASES[47], 7.01)


def test_model_must_report_the_number():
    model = MODELS[0]
    c = CASES[0]
    router = Mock()
    call = dict(
        id="synthetic",
        type="function",
        function=dict(
            name="calculate",
            arguments=json.dumps(
                {"calculator": c["calculator"], "inputs_json": json.dumps(c["inputs"])}
            ),
        ),
    )
    router.request.side_effect = [
        (dict(message=dict(role="assistant", tool_calls=[call])), model),
        (dict(message=dict(role="assistant", content='{"answer":0}')), model),
    ]
    r = trial(router, model, "assisted", c)
    assert r["tools"][0]["ok"]
    assert hit(c, r) == 0
    assert router.request.call_args.args[-1] is None


def test_published_tables():
    spec = json.loads((ROOT / "protocol.json").read_text())
    records = list(map(json.loads, (ROOT / "trials.jsonl").read_text().splitlines()))
    rows = audit(spec, records)
    assert len(rows) == 360
    results, table = build(rows)
    assert results == (ROOT / "results.md").read_text()
    assert readme_table(table) in (ROOT.parents[1] / "README.md").read_text()
    with pytest.raises(ValueError, match="Incomplete"):
        audit(spec, records[:-1])
    with pytest.raises(ValueError, match="Duplicate"):
        audit(spec, records + [records[0]])
