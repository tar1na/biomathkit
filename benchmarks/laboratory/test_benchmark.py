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
