"""Check the WHO anthroplus data-raw/survey_who2007_z.csv without storing participant data."""

import csv
import sys
from collections import Counter

from biomathkit import calculate

counts = Counter()
with open(sys.argv[1], newline="") as stream:
    for row in csv.DictReader(stream):
        for method, key, fields in [
            ("height-for-age", "zhfa", {"height_cm": "height"}),
            ("weight-for-age", "zwfa", {"weight_kg": "weight"}),
            ("bmi-for-age", "zbfa", {"weight_kg": "weight", "height_cm": "height"}),
        ]:
            if row[key] in ("", "NA"):
                continue
            params = dict(age_months=float(row["age.mo"]), sex={"1": "male", "2": "female"}[row["sex"]])
            extra = {field: float(row[source]) for field, source in fields.items()}
            if key == "zbfa":
                extra["reference"] = "who-2007"
            actual = calculate(method, **params, **extra)["result"]["z_score"]
            assert abs(float(row[key]) - actual) <= 0.006, (key, row["id"])
            counts[key] += 1
assert all(counts[k] for k in ("zhfa", "zwfa", "zbfa"))
print(counts)
