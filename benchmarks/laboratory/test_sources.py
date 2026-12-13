"""External numerical examples for offline reference-change verification."""

import pytest

from biomathkit import calculate

# PMC7755783, Table 3. Pairs from one study, only for regression tests.
# CVs are deliberately caller-supplied. Never use these as clinical defaults.
TABLE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7755783/"


@pytest.mark.parametrize(
    ("analyte", "cvi", "cva", "reference"),
    [
        ("calcium", 2.10, 1.92, 7.88),
        ("glucose", 5.60, 2.23, 16.70),
        ("creatinine", 5.95, 4.59, 20.84),
        ("uric_acid", 8.60, 2.07, 24.52),
        ("cholesterol", 5.95, 1.95, 17.35),
        ("total_protein", 2.75, 1.96, 9.36),
        ("albumin", 3.20, 2.65, 11.52),
        ("ast", 12.30, 7.42, 39.82),
        ("alt", 19.40, 5.59, 55.96),
    ],
)
def test_published_change_estimates(analyte, cvi, cva, reference):
    def limit(offset):
        return calculate(
            "reference-change",
            analytical_source=TABLE,
            biological_source=TABLE,
            analyte=analyte,
            unit="index",
            comparable=True,
            baseline=100,
            follow_up=110,
            analytical_cv_percent=cva + offset,
            biological_cv_percent=cvi + offset,
        )["result"]["rcv_percent"]

    # Independent two-decimal rounding in each of the three published columns.
    assert limit(-0.005) <= reference + 0.005
    assert limit(0.005) >= reference - 0.005
