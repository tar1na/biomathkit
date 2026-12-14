from .published import eligible, replay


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

    rows, summary = replay()
    readme = (ROOT / "README.md").read_text().replace("‑", "-").replace("**", "")
    for model in summary:
        scores = [f"{100 * model[a] / model['n']:.1f}%" for a in ("direct", "assisted", "verified")]
        assert (
            "| " + " | ".join([model["name"], *scores, f"{100 * model['completed'] / 600:.1f}%"]) + " |"
            in readme
        )
    for name, q, before, after in [
        ("gpt-6.2-sol", "L010", 32.051282, 32),
        ("gemma27-3-27b", "L007", 1104.38, 110.5),
    ]:
        answers = {r["arm"]: r for r in rows if r["id"] == q and r["model"] == name}
        assert answers["direct"]["answer"]["answer"] == before
        assert answers["assisted"]["answer"]["answer"] == after
        assert (
            answers["assisted"]["faithful"]
            and answers["assisted"]["calls"][0]["calculator"] == "lab-conversion"
        )


def test_headline_scores_match_the_retained_trials():
    from .published import ROOT, featured, headline

    rows, _ = replay()
    table = featured(rows)
    assert [(r["n"], r["direct"], r["assisted"], r["verified"]) for r in table] == [
        (117, 36, 89, 95),
        (75, 21, 55, 54),
        (57, 15, 30, 33),
        (60, 45, 53, 58),
        (60, 37, 60, 47),
    ]
    for path in (ROOT / "README.md", ROOT / "docs/benchmark.md"):
        assert headline(rows) in path.read_text()
