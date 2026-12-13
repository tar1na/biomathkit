import json

import pytest

from .compare import comparisons, read_cohorts
from .run import ARMS, CASES, MODELS, protocol
from .test_benchmark import simulate


def test_common_comparison_and_coverage(tmp_path):
    dirs = []
    for i, model in enumerate(MODELS[:2]):
        root = tmp_path / model
        root.mkdir()
        dirs.append(root)
        (root / "protocol.json").write_text(
            json.dumps(protocol(), ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        )
        for a in ARMS:
            for c in CASES[:2]:
                if i == 0 and a == "direct" and c == CASES[0]:
                    continue
                stored = simulate(c, a) | dict(model=model)
                (root / f"trial-{a}-{c['id']}.json").write_text(json.dumps(stored))
    rows, digest = read_cohorts(dirs)
    assert len(digest) == 64 and len(rows) == 11
    text = comparisons(rows)
    assert "Shared questions across every model (1)" in text
    assert "| Claude Opus 5.5 | 2 | 100.0%" in text
    assert "| GPT-6.2 Sol | 1 | 100.0% | 100.0% | 100.0% | 0.5% | 1.0% | 1.0% |" in text
    assert "| Claude Opus 5.5 | 1 | 1 | 0 | +1 |" in text
    assert "exclusions include L001" in text
    with pytest.raises(ValueError, match="Duplicate"):
        comparisons(rows + rows)
    with pytest.raises(ValueError, match="No complete"):
        comparisons(rows[:1])
    (dirs[0] / "protocol.json").write_text("{}")
    with pytest.raises(ValueError, match="Protocol mismatch"):
        read_cohorts(dirs)


def test_offline_report_keeps_model_content_as_data():
    from bs4 import BeautifulSoup

    from .view import render

    example = simulate(CASES[0], "direct") | dict(model=MODELS[0])
    example["answer"] = {"answer": 0, "unit": "</script><img src=x>", "comparator": "="}
    page = BeautifulSoup(render([example], "0" * 64), "html.parser")
    assert len(page.select("script")) == 2
    assert not page.select("img")
    packed = json.loads(page.select_one("#data").string)
    assert next(iter(packed["results"].values()))["answer"] == example["answer"]
    assert page.select_one("meta[http-equiv=Content-Security-Policy]")["content"].startswith(
        "default-src 'none'"
    )
