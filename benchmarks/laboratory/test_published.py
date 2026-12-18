import json

from benchmarks.wellness.replay import span

from .published import current, eligible, replay


def test_released_cohort():
    assert not eligible(540) and eligible(541)
    rows, summary = replay()
    assert len(rows) == 1798
    assert {m["n"] for m in summary} == {198}
    assert [(m["completed"], m["direct"], m["assisted"], m["verified"]) for m in summary] == [
        (600, 147, 192, 198),
        (599, 118, 182, 177),
        (599, 37, 80, 90),
    ]


def test_readme_and_illustrations():
    from .published import ROOT

    rows, summary, _, _ = current()
    row = f"| 198 laboratory questions | {span(summary, 'direct')} | {span(summary, 'assisted')} |"
    assert row in (ROOT / "README.md").read_text()
    for name, q, before, after in [
        ("claude-opus-5-5", "L010", 32.0512, 32),
        ("gemma27-3-27b", "L007", 1104.38, 110.5),
    ]:
        answers = {r["arm"]: r for r in rows if r["id"] == q and r["model"] == name}
        assert answers["direct"]["answer"]["answer"] == before
        assert answers["assisted"]["answer"]["answer"] == after
        assisted = answers["assisted"]
        assert assisted["calls"] == [dict(tool="lab_conversion", method="lab-conversion", ok=True)]
    # The chat illustration shows the two recorded answers to one question.
    chat = (ROOT / "docs/brand/example-chat.svg").read_text()
    trials = (ROOT / "benchmarks/calculations/trials.jsonl").read_text().splitlines()
    shown = [t for t in map(json.loads, trials) if t["id"] == "Q15" and t["model"] == "gpt-6.2-sol"]
    assert [t["answer"] for t in shown] == [182, 132]
    assert all(f">{t['answer']} g<" in chat for t in shown)


def test_current_full_mcp_records():
    from ..mcp.scores import MODEL
    from .published import cohort

    rows, summary, health, layouts = current()
    assert health == {"direct": 15, "assisted": 50}
    assert [tuple(m[k] for k in ("health", "lab", "verified", "checked")) for m in layouts] == [
        (46, 88, 128, 74),
        (53, 142, 147, 80),
        (50, 147, 155, 77),
        (48, 141, 142, 78),
    ]
    baseline, _ = replay()
    assert cohort(rows)[2] == cohort(baseline)[2]
    assert len(rows) == 3 * 3 * 198
    assert {r["route"] for r in rows if r["model"] == "gpt-6.2-sol"} == {"openai/gpt-6.2-sol"}
    assert {r["route"] for r in rows if r["model"] == "claude-opus-5-5"} == {"claude-opus-5-5"}
    assert all(r["mode"] == (None if r["arm"] == "direct" else "full") for r in rows)
    gemma = [r for r in rows if r["model"] == MODEL]
    assert len(gemma) == 594
    assert [tuple(m[k] for k in ("direct", "assisted", "verified")) for m in summary] == [
        (144, 198, 198),
        (120, 197, 197),
        (33, 147, 155),
    ]


def test_headline_scores_match_the_retained_trials():
    from .published import ROOT, featured, headline

    rows, _, _, _ = current()
    table = featured(rows)
    assert [(r["n"], r["direct"], r["assisted"], r["verified"]) for r in table] == [
        (117, 39, 116, 117),
        (75, 18, 75, 75),
        (57, 14, 49, 47),
        (60, 44, 55, 52),
        (60, 38, 59, 58),
    ]
    assert headline(rows) in (ROOT / "docs/benchmark.md").read_text()
    unit = table[0]
    scores = [f"{100 * unit[arm] / unit['n']:.1f}%" for arm in ("direct", "verified")]
    assert "accuracy rose from {} to {}.".format(*scores) in (ROOT / "README.md").read_text()


def test_explorer_reproduces_scored_answers():
    from bs4 import BeautifulSoup

    from .published import ROOT

    page = BeautifulSoup((ROOT / "docs/benchmark-explorer.html").read_bytes(), "html.parser")
    explorer = json.loads(page.select_one("#data").string)["results"]
    rows, _, _, _ = current()
    assert len(explorer) == len(rows)
    for row in rows:
        displayed = explorer[f"{row['model']}/{row['id']}/{row['arm']}"]
        assert displayed == {key: value for key, value in row.items() if key in displayed}
        assert displayed["answer"] == row["answer"]
        assert displayed["correct"] == row["correct"]
        if "checked" in row:
            assert displayed["checked"] == row["checked"]
