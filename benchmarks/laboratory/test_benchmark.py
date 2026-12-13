"""Simulated replies exercise the protocol without publishing any model scores."""

import json

from .replay import CASES, check, score
from .run import ARMS, report, trial


def simulate(case, arm):
    answers = []
    if arm != "direct":
        answers.append({k: case[k] for k in ("calculator", "inputs")} | dict(field=case["path"]))
        if case["second"]:
            step = case["second"]
            inputs = step["inputs"] | {
                step["key"]: case["inputs"]["value"] / (88.4 if step["slug"] == "egfr" else 0.1791)
            }
            answers.append(dict(calculator=step["slug"], inputs=inputs, field=step["path"]))
        if arm == "verified":
            answers.append(case["expected"] | dict(answer=-1))
    answers.append(case["expected"])

    def ask(model, messages):
        assert list(messages[1].values()) == ["user", case["question"]]
        return json.dumps(answers.pop(0))

    return trial(ask, "simulation", arm, case)


def test_all_questions():
    assert check() == 200
    rows = [simulate(c, a) for c in CASES for a in ARMS]
    assert len(rows) == 600 and all(r["correct"] for r in rows)
    stats = report(rows)
    assert all(row["paired"] == 200 for row in stats.values())
    assert all(
        row["verification"] and not row["verification"].get("matches")
        for row in rows
        if row["arm"] == "verified"
    )
    assert report(rows[:-1])["simulation/direct"]["paired"] == 199


def test_wrong_answers():
    c = CASES[0]
    for wrong in (dict(answer=None), dict(answer=True), dict(unit="wrong"), dict(comparator="<")):
        assert not score(c["expected"], c["expected"] | wrong)["correct"]
    assert not trial(lambda *_: "no answer", "simulation", "direct", c)["correct"]
    assert not trial(
        lambda *_: '{"calculator":"diet-optimization","inputs":{}}', "simulation", "assisted", c
    )["correct"]


def test_fidelity_is_separate_from_correctness():
    case = CASES[0]
    turns = iter(
        [
            dict(
                calculator=case["calculator"],
                inputs=case["inputs"] | dict(value=200),
                field=case["path"],
            ),
            dict(answer=11.1, unit="mmol/L", comparator="="),
        ]
    )
    row = trial(lambda *_: json.dumps(next(turns)), "simulation", "assisted", case)
    assert row["faithful"] and not row["correct"]


def test_invalid_numbers_and_duplicate_properties():
    for text in [
        '{"answer":NaN}',
        '{"answer":1e9999}',
        '{"answer":1,"answer":2}',
        '{"answer":' + ("9" * 600) + "}",
    ]:
        result = trial(lambda *_, raw=text: raw, "simulation", "direct", CASES[0])
        assert result["error"] == "invalid_output"
        json.dumps(result, allow_nan=False)


def test_provider_failures_are_resumable(tmp_path, monkeypatch):
    import sys

    import httpx
    import pytest

    from . import run as runner

    monkeypatch.setenv("BMK_BENCH_URL", "https://simulation.invalid/v1")
    monkeypatch.setenv("BMK_BENCH_KEY", "dummy")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "mock",
            "--out",
            str(tmp_path),
            "--models",
            runner.MODELS[0],
            "--workers",
            "1",
            "--cap",
            "1",
            "--count",
            "1",
        ],
    )
    model = runner.MODELS[0]
    good = dict(model=model, choices=[dict(message=dict(content="{}"))])
    replies = iter(
        [(429, {}), (200, dict(model=model, choices=[])), (200, good | dict(model="wrong"))]
        + [(200, good)] * 3
    )

    def respond(req):
        assert req.url.host == "simulation.invalid"
        status, data = next(replies)
        return httpx.Response(status, json=data, headers={"x-litellm-response-cost": "0.02"})

    original = httpx.Client
    monkeypatch.setattr(
        httpx, "Client", lambda **kw: original(transport=httpx.MockTransport(respond), **kw)
    )
    with pytest.raises(SystemExit):
        runner.run()
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["unavailable"] == dict(http_429=1, malformed_response=1, model_mismatch=1)
    assert len(summary["unavailable_trials"]) == 3 and summary["completed"] == 0
    runner.run()
    runner.run()
    assert json.loads((tmp_path / "summary.json").read_text())["completed"] == 3
    saved = next(tmp_path.glob("trial*.json"))
    saved.write_text(json.dumps(json.loads(saved.read_text()) | dict(correct=True)))
    with pytest.raises(ValueError, match="Saved score"):
        runner.run()


def test_presentation_is_distinct_from_the_answer():
    from .run import sample_cases

    ordered = sample_cases()
    assert len({c["group"] for c in ordered[:9]}) == 9
    assert len({c["id"] for c in ordered}) == len(CASES)
    c = CASES[0]
    fenced = "```json\n" + json.dumps(c["expected"]) + "\n```"
    assert trial(lambda *_: fenced, "simulation", "direct", c)["correct"]
    assert not trial(lambda *_: fenced + fenced, "simulation", "direct", c)["correct"]


def test_saved_trial_audit_and_paired_stats():
    import pytest

    from .report import summarize
    from .run import MODELS

    data = [simulate(c, a) | dict(model=MODELS[0]) for c in CASES[:3] for a in ARMS]
    md = summarize(data[:-1])
    assert "| 2 | 100.0% | 100.0% | 100.0% |" in md
    with pytest.raises(ValueError, match="duplicate"):
        summarize(data + data)
    data[-1]["verification"]["matches"] = True
    with pytest.raises(ValueError, match="disagrees"):
        summarize(data)
