"""Re-read two publisher tables and compare synthetic controls with the implementation."""

import hashlib
import json
import re
from decimal import Decimal as D
from decimal import localcontext
from itertools import product
from urllib.request import urlopen

from bs4 import BeautifulSoup

from biomathkit import calculate
from biomathkit.references import SOURCES


def publisher(name):
    with urlopen(SOURCES[name], timeout=30) as response:
        page = BeautifulSoup(response.read(), "html.parser")
    for marker in page.select("sup"):
        marker.decompose()
    return page


def digest(rows):
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()


def sleep():
    paragraphs = [p.get_text(" ", strip=True) for p in publisher("sleep-age").select("p")]
    start = paragraphs.index("Newborn")
    source = paragraphs[start : start + 27]
    ranges = []
    for i in range(0, 27, 3):
        age, amount = source[i + 1 : i + 3]
        lower = int(re.match(r"\d+", age)[0]) * (12 if "years" in age else 1)
        hours = list(map(int, re.findall(r"\d+", amount)))
        ranges.append((lower, hours[0], hours[1] if len(hours) == 2 else None))
    # CDC prints 4–12 months and 1–2 years. At the first birthday use the toddler row.
    assert sorted(ranges) == ranges and ranges[2][0] == 12
    for month in range(1500):
        _, lo, hi = max(row for row in ranges if row[0] <= month)
        result = calculate("sleep-duration", age_months=month, daily_hours=[lo - 1, lo + 1, None])[
            "result"
        ]
        assert (result["minimum_hours"], result["maximum_hours"]) == (lo, hi)
        assert result["shortfall_hours"] == 1 and result["observed_days"] == 2
    return dict(months=1500, source_table_sha256=digest(source))


def coronary():
    page = publisher("hard-chd")
    (table,) = [
        t for t in page.select("table") if "Cox Parameter Coefficient" in t.get_text(" ", strip=True)
    ]
    rows = [[c.get_text(strip=True) for c in r.select("td, th")] for r in table.select("tr")]
    offset = next(i for i, row in enumerate(rows) if row and row[0] == "Ln(AGE)")
    coefficients = rows[offset : offset + 9]
    assert "SBP > 120" in coefficients[4][0] and "Survival" in rows[offset + 9][0]
    caps = list(map(int, re.findall(r"If Age > (\d+) then use Ln", page.get_text(" ", strip=True))))
    assert len(caps) == 2
    errors = []
    with localcontext() as ctx:
        ctx.prec = 42
        for col, sex in enumerate(("male", "female")):
            pairs = [(D(r[1 + 3 * col]), D(r[2 + 3 * col])) for r in coefficients[: 9 - col]]
            baseline = D(rows[offset + 9][1 + 2 * col])
            center = sum(b * m for b, m in pairs)
            for age, sbp, smoke, treated, lipids in product(
                (30, 55, 70, 71, 78, 79),
                (120, 121, 160),
                (False, True),
                (False, True),
                ((180, 60), (260, 40)),
            ):
                total, hdl = lipids
                a, t, h, p = (D(v).ln() for v in (age, total, hdl, sbp))
                factors = [
                    a,
                    t,
                    h,
                    p,
                    int(treated and sbp > 120),
                    int(smoke),
                    a * t,
                    D(min(age, caps[col])).ln() * int(smoke),
                    a * a,
                ]
                raw = sum(b * factors[i] for i, (b, _) in enumerate(pairs))
                expected = 100 * (1 - baseline ** (raw - center).exp())
                actual = calculate(
                    "framingham-hard-chd",
                    include_specialist=True,
                    age_years=age,
                    sex=sex,
                    systolic_mmhg=sbp,
                    smoker=smoke,
                    bp_treatment=treated,
                    total_cholesterol_mg_dl=total,
                    hdl_mg_dl=hdl,
                    diabetes=False,
                    prior_chd=False,
                    intermittent_claudication=False,
                )["result"]["risk_percent"]
                errors.append(abs(float(expected) - actual))
    assert max(errors) < 1e-10
    return dict(
        profiles=len(errors),
        max_error_pp=max(errors),
        source_table_sha256=digest([coefficients, rows[offset + 9], caps]),
    )


if __name__ == "__main__":
    print(json.dumps({"sleep-age": sleep(), "hard-chd": coronary()}, indent=2))
