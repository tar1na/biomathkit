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
    readme = (ROOT / "README.md").read_text().replace("‑", "-").replace("**", "")
    for model in summary:
        planned = 594 if model["name"].startswith("Gemma 4") else 600
        scores = [f"{100 * model[a] / model['n']:.1f}%" for a in ("direct", "assisted", "verified")]
        assert (
            "| "
            + " | ".join([model["name"], *scores, f"{100 * model['completed'] / planned:.1f}%"])
            + " |"
            in readme
        )
    for name, q, before, after in [
        ("gpt-6.2-sol", "L010", 32.051282, 32),
        ("gemma27-3-27b", "L007", 1104.38, 110.5),
    ]:
        answers = {r["arm"]: r for r in rows if r["id"] == q and r["model"] == name}
        assert answers["direct"]["answer"]["answer"] == before
        assert answers["assisted"]["answer"]["answer"] == after
        assisted = answers["assisted"]
        if q == "L007":
            assert assisted["calls"] == [dict(tool="lab_conversion", method="lab-conversion", ok=True)]
        else:
            assert assisted["faithful"] and assisted["calls"][0]["calculator"] == "lab-conversion"


def test_current_gemma_records():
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
    assert [r for r in rows if r["model"] != MODEL] == [r for r in baseline if r["model"] != MODEL]
    gemma = [r for r in rows if r["model"] == MODEL]
    assert len(gemma) == 594
    assert all(r["mode"] == (None if r["arm"] == "direct" else "full") for r in gemma)
    assert [summary[-1][k] for k in ("direct", "assisted", "verified")] == [33, 147, 155]


def test_headline_scores_match_the_retained_trials():
    from .published import ROOT, featured, headline

    rows, _, _, _ = current()
    table = featured(rows)
    assert [(r["n"], r["direct"], r["assisted"], r["verified"]) for r in table] == [
        (117, 36, 111, 117),
        (75, 21, 72, 69),
        (57, 15, 41, 42),
        (60, 45, 55, 52),
        (60, 37, 59, 58),
    ]
    for path in (ROOT / "README.md", ROOT / "docs/benchmark.md"):
        assert headline(rows) in path.read_text()


def test_explorer_reproduces_scored_answers():
    import json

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
