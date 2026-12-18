import json

from .replay import HERE, correct, read, span, summarize, table


def test_results():
    q, results = read()
    assert len(results) == 2000
    assert len({r["group"] for r in q.values()}) == 9
    scores = summarize(q, results)
    assert scores == json.loads((HERE / "scores.json").read_bytes())
    for name in ("docs/benchmark.md", "benchmarks/wellness/README.md"):
        assert table(scores) in (HERE.parents[1] / name).read_text(encoding="utf-8")
    models = scores["All"][:3]
    row = f"| 500 preventive health questions | {span(models, 'direct')} | {span(models, 'assisted')} |"
    assert row in (HERE.parents[1] / "README.md").read_text(encoding="utf-8")


def test_grades():
    assert not correct(dict(expected=0, decimals=None), False)
    assert not correct(dict(expected=1.2, decimals=2), 1.200001)
    assert correct(dict(expected=1.2, decimals=None), 1.200001)
    assert not correct(dict(expected="missing"), "unsupported")
