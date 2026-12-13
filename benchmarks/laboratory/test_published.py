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
