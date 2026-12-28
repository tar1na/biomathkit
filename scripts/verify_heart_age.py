"""Cross-check against Framingham's published tables, without using the library's inverse.

Read only public coefficients. Use decimal arithmetic for the forward equation and
compare with reference risks on either side of each whole-year rounding boundary.
"""

import json
import re
from bisect import bisect_right
from decimal import Decimal as D
from decimal import localcontext
from itertools import product
from urllib.request import urlopen

from bs4 import BeautifulSoup

from biomathkit import calculate
from biomathkit.references import SOURCES
from scripts.verify_prevention import digest


def forward(survival, center, coefficients):
    a, tc, h, untreated, treated, smoke, dm = map(D, coefficients)

    def risk(age, total=180, hdl=45, sbp=125, therapy=False, smoker=False, diabetes=False):
        xb = (
            a * D(age).ln()
            + tc * D(total).ln()
            + h * D(hdl).ln()
            + (treated if therapy else untreated) * D(sbp).ln()
            + smoke * int(smoker)
            + dm * int(diabetes)
        )
        return 100 * (1 - D(survival) ** (xb - D(center)).exp())

    return risk


def verify():
    # The publisher puts the two centering constants in superscripts.
    with urlopen(SOURCES["framingham-tables"], timeout=30) as response:
        page = BeautifulSoup(response.read(), "html.parser")
    heading = next(
        h for h in page.select("h2, h3, h4, h5") if "Primary Model" in h.get_text(" ", strip=True)
    )
    tables = heading.find_all_next("table", limit=2)
    assert len(tables) == 2
    factors = []
    errors = []
    with localcontext() as ctx:
        ctx.prec = 42
        for sex, table in zip(("male", "female"), tables, strict=True):
            rows = [
                [c.get_text(" ", strip=True) for c in r.select("th, td")] for r in table.select("tr")
            ]
            title = rows[0][0]
            assert title.startswith("Men" if sex == "male" else "Women")
            assert [r[0] for r in rows[2:]] == [
                "Log of Age",
                "Log of Total Cholesterol",
                "Log of HDL Cholesterol",
                "Log of SBP if not treated",
                "Log of SBP if treated",
                "Smoking",
                "Diabetes",
            ]
            survival = re.search(r"= (0\.\d+)", title)[1]
            note = table.find_next("p").get_text(" ", strip=True)
            center = re.search(re.escape(survival) + r"[^0-9]+(\d+\.\d+)", note)[1]
            coefficients = [r[1] for r in rows[2:]]
            factors.append([sex, survival, center, *coefficients])
            risk = forward(survival, center, coefficients)

            low, high = risk(30), risk(80)
            cuts = [risk(D(i) + D("0.5")) for i in range(30, 80)]
            for age, (total, hdl), sbp, therapy, smoker, diabetes in product(
                range(30, 75),
                [(160, 58), (240, 38)],
                [110, 150],
                [False, True],
                [False, True],
                [False, True],
            ):
                if sex == "female":
                    hdl += 10
                expected = risk(age, total, hdl, sbp, therapy, smoker, diabetes)
                band = "below_30" if expected < low else "above_80" if expected > high else "30_to_80"
                years = 30 + bisect_right(cuts, expected) if band == "30_to_80" else None
                inputs = dict(
                    age_years=age,
                    sex=sex,
                    total_cholesterol_mg_dl=total,
                    hdl_mg_dl=hdl,
                    systolic_mmhg=sbp,
                    bp_treatment=therapy,
                    smoker=smoker,
                    diabetes=diabetes,
                    prior_cvd=False,
                )
                actual = calculate("framingham-heart-age", **inputs)["result"]
                errors.append(abs(actual["ten_year_percent"] - float(expected)))
                assert (actual["heart_age_years"], actual["age_band"]) == (years, band), inputs
    assert len(errors) == 2880 and max(errors) < 1e-10
    fingerprint = digest(factors)
    assert fingerprint == "294aad3f247bd64d1709ce99fca57a42738bf03e83038f1ce36c008bb9fbd553", (
        "Published coefficients changed. Review the primary model before accepting new values."
    )
    return dict(profiles=len(errors), max_error_pp=max(errors), source_sha256=fingerprint)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
