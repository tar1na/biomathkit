"""Third-party equation replay. The sources and the calculator are never bundled."""

import argparse
import gzip
import hashlib
import json
import subprocess
from math import floor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from openpyxl import load_workbook

from biomathkit import calculate

CKID = "https://raw.githubusercontent.com/ckidstudy/CKiD_U25/da0a6c3a498f39cc30262a9cc42b8616e06ba8cb/U25eGFR.excel_calculator.xlsx"
NIDDK = "https://www.niddk.nih.gov/_ux/niddk/9.40.0/scripts/niddk-gfr-calculator.js"
EGFR = "egfr_ml_min_1_73m2"


def fetch(url, path, digest, download):
    if download:
        with urlopen(url, timeout=60) as res:
            data = res.read()
        if data.startswith(b"\x1f\x8b"):
            data = gzip.decompress(data)
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path.name} hash mismatch")


def check_workbook(path):
    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    errors = []
    try:
        for a, s, h, cr, cy, _, gcr, _, gcy, avg in book["U25eGFR"].iter_rows(
            min_row=3, max_col=10, values_only=True
        ):
            if a is None:
                continue
            result = calculate(
                "egfr-u25",
                age_years=a,
                sex={"M": "male", "F": "female"}[s],
                height_cm=h,
                creatinine_mg_dl=cr,
                cystatin_c_mg_l=cy,
            )["result"]
            for key, ref in (("creatinine_estimate", gcr), ("cystatin_estimate", gcy), (EGFR, avg)):
                errors.append(abs(result[key] - ref))
    finally:
        book.close()
    if len(errors) != 24 or max(errors) > 1e-10:
        raise ValueError("CKiD workbook comparison failed")
    print(f"CKiD study workbook: {len(errors)} estimates, maximum absolute difference {max(errors):.3g}")


def scenarios():
    # Cover both sides of the adult equation knots and all U25 age bands.
    for sex in ("male", "female"):
        for age in (18, 25, 55, 80):
            for cr, cy in ((0.5, 0.6), (0.9 if sex == "male" else 0.7, 0.8), (1.6, 1.3)):
                yield dict(age_years=age, sex=sex, creatinine_mg_dl=cr, cystatin_c_mg_l=cy)
        for age in (1, 5, 11, 12, 14, 15, 17, 18, 21, 25):
            yield dict(
                age_years=age,
                sex=sex,
                height_cm=min(178, 75 + age * 6),
                creatinine_mg_dl=1.1,
                cystatin_c_mg_l=1.4,
            )


def check_browser(path):
    inputs = list(scenarios())
    actual = json.loads(
        subprocess.check_output(
            ["node", Path(__file__).parent / "explorer" / "renal.mjs", path],
            input=json.dumps(inputs),
            text=True,
            timeout=180,
        )
    )
    counts = {"CKD-EPI": 0, "U25": 0}
    for x, values in zip(inputs, actual, strict=True):
        child = "height_cm" in x
        name, prefix = ("egfr-u25", "U25") if child else ("egfr", "CKD-EPI")
        combined = calculate(name, **x)["result"][EGFR]
        cr = calculate(name, **(x | dict(cystatin_c_mg_l=None)))["result"][EGFR]
        checks = {"Creatinine and Cystatin C": combined, "Creatinine": cr}
        if child:
            checks["Cystatin C"] = calculate(name, **(x | dict(creatinine_mg_dl=None, height_cm=None)))[
                "result"
            ][EGFR]
        for label, local in checks.items():
            published = values[prefix + " " + label]
            if floor(local + 0.5) != published:
                raise ValueError((x, label, local, published))
            counts[prefix] += 1
    print("NIDDK calculator comparisons at integer precision", counts)


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--browser", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        root = args.inputs or Path(temp)
        fetch(
            CKID,
            root / "u25.xlsx",
            "356721d0384511a35e4747848ead468a0b4c277a444ba190f8bc1e6f53fc4b22",
            args.inputs is None,
        )
        check_workbook(root / "u25.xlsx")
        if args.browser:
            fetch(
                NIDDK,
                root / "gfr.js",
                "872df2dcfb1ce2f7fe959e3eff9e52ae93be9e62bb29a31db4d0d37c379b0722",
                args.inputs is None,
            )
            check_browser(root / "gfr.js")


if __name__ == "__main__":
    run()
