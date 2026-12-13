"""Offline regression tests. No endpoint, credentials or paid requests needed."""

import json
import math
from pathlib import Path
from unittest.mock import Mock

import additional
import httpx
import pytest
from additional import LABELS, AdditionalRouter, probe
from evaluate import CASES, MODELS, RequestFailure, correct, parse, trial
from report import NAMES, audit, build, hit, readme_table, verified_output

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


def archived_summary(report):
    """The root README tracks the latest study. Check the original percentages in its archive."""
    rows = []
    for line in report.split("## By domain")[0].splitlines():
        if line.startswith("| ") and not line.startswith("| Router model"):
            name, before, after, change, *_ = map(str.strip, line.strip("|").split("|"))
            rows.append(
                (name, before.split("(")[1].rstrip(")"), after.split("(")[1].rstrip(")"), change + " pp")
            )
    return readme_table(rows)


def test_published_tables():
    spec = json.loads((ROOT / "protocol.json").read_text())
    records = list(map(json.loads, (ROOT / "trials.jsonl").read_text().splitlines()))
    rows = audit(spec, records)
    assert len(rows) == 360
    results, table = build(rows)
    assert results == (ROOT / "results.md").read_text()
    # Compute the change before rounding the two displayed percentages.
    assert ("Claude Opus 5.5", "98.3%", "96.7%", "-1.7 pp") in table
    assert readme_table(table) == archived_summary(results)
    with pytest.raises(ValueError, match="Incomplete"):
        audit(spec, records[:-1])
    with pytest.raises(ValueError, match="Duplicate"):
        audit(spec, records + [records[0]])


def test_valid_call_without_requested_subresult():
    case = next(c for c in CASES if c["id"] == "Q06")
    inputs = dict(weight_g=196, basis="consumed", nutrients={"protein_g": 29.4}, serving_g=196)
    call = dict(ok=True, method=case["calculator"], inputs=inputs)
    assert verified_output(case, [call]) is False


def test_additional_tables():
    spec = json.loads((ROOT / "protocol.json").read_text())
    assert spec["models"] == list(NAMES)
    spec["models"] = list(LABELS)
    records = list(map(json.loads, (ROOT / "additional.jsonl").read_text().splitlines()))
    unavailable = json.loads((ROOT / "timeouts.json").read_text())
    rows = audit(spec, records, tuple(LABELS), unavailable)
    assert len(rows) == 1076 and len(unavailable) == 4
    for model, case_id in unavailable:
        assert (model, "direct", case_id) not in rows
        assert (model, "assisted", case_id) in rows
    with pytest.raises(ValueError, match="Invalid transport"):
        audit(spec, records, tuple(LABELS), [*unavailable, unavailable[0]])
    results, table = build(rows, LABELS, "additional.jsonl")
    assert results == (ROOT / "additional.md").read_text()
    assert readme_table(table) == archived_summary(results)
    assert all(f"`{m}`" in (ROOT / "README.md").read_text() for m in LABELS)
    with pytest.raises(ValueError, match="identity"):
        audit(spec, [dict(records[0], served=["different"]), *records[1:]], tuple(LABELS), unavailable)
    with pytest.raises(ValueError, match="Incomplete"):
        audit(spec, records[1:], tuple(LABELS), unavailable)


@pytest.mark.parametrize("route", ["gpt-oss-120b", "provider/example"])
def test_router_round_trip(monkeypatch, route):
    monkeypatch.setenv("BMK_BENCH_URL", "https://example.invalid/v1")
    monkeypatch.setenv("BMK_BENCH_KEY", "unused")
    client = Mock()
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: client)
    call = dict(id="one", type="function", function=dict(name="echo_number", arguments='{"n":12}'))
    first = dict(role="assistant", tool_calls=[call], provider_specific_fields={"stamp": "echo"})
    final = dict(role="assistant", content="12")
    client.post.side_effect = [
        httpx.Response(200, json=dict(model=route, choices=[dict(message=msg)]))
        for msg in (first, final)
    ]
    router = AdditionalRouter(1, [route])
    probe(router, route)
    sent = client.post.call_args.kwargs["json"]
    assert sent["model"] == route
    assert "tools" not in sent
    assert sent["messages"][1]["tool_calls"] == [call]
    assert ("provider_specific_fields" in sent["messages"][1]) == (route != "gpt-oss-120b")
    assert sent["messages"][2]["tool_call_id"] == "one"
    client.post.side_effect = [
        httpx.Response(
            200, json=dict(model="wrong/" + route.split("/")[-1], choices=[dict(message=final)])
        )
    ]
    with pytest.raises(RequestFailure, match="model_mismatch"):
        router.request(route, [], None)


def test_incompatible_route_does_not_start_a_batch():
    router = Mock()
    router.request.return_value = (dict(message={"content": "12"}), "text-only")
    with pytest.raises(RequestFailure, match="missing echo"):
        probe(router, "text-only")
    router.request.assert_called_once()


def test_streamed_text_preserves_answer_and_rejects_partial_responses():
    from additional import streamed

    def frame(route, text, finish=None):
        part = dict(
            index=0, delta={"content": text, "reasoning_content": "ignored"}, finish_reason=finish
        )
        return "data: " + json.dumps(dict(model=route, choices=[part])) + "\n\n"

    def replay(body):
        client = httpx.Client(
            transport=httpx.MockTransport(lambda request: httpx.Response(200, text=body))
        )
        with client:
            return streamed(client, "https://example.invalid", {"model": "example"}).json()

    prefix = frame("example", '{"answer":')
    response = replay(prefix + frame("example", "12}", "stop") + "data: [DONE]\n")
    assert response["choices"][0]["message"] == {"role": "assistant", "content": '{"answer":12}'}
    with pytest.raises(RequestFailure, match="incomplete_stream"):
        replay(prefix)
    with pytest.raises(RequestFailure, match="model_mismatch"):
        replay(prefix + frame("fallback", "12}", "stop") + "data: [DONE]\n")


def test_platform_rounding_does_not_change_frozen_key(monkeypatch):
    saved = json.loads((ROOT / "protocol.json").read_text())
    local = json.loads(json.dumps(additional.protocol()))
    monkeypatch.setattr(additional, "protocol", lambda: local)
    case = local["cases"][27]
    case["expected"] = math.nextafter(case["expected"], math.inf)
    assert additional.frozen_protocol() == saved
    case["expected"] += 0.00001
    with pytest.raises(ValueError, match="Q28"):
        additional.frozen_protocol()
    case["expected"] = saved["cases"][27]["expected"]
    case["question"] += "?"
    with pytest.raises(ValueError, match="Q28"):
        additional.frozen_protocol()
