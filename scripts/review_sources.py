"""Recheck source files locally. Does not download, persist input records or replace package files."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from bs4 import BeautifulSoup

from biomathkit import calculate
from biomathkit.core import MANIFEST, table


def cdc(path):
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig", newline="")))
    differences = []
    for number, sex in (("1", "male"), ("2", "female")):
        group = [r for r in rows if r["sex"] == number]
        assert (
            group
            and [[float(r[k]) for k in ("agemos", "L", "M", "S", "sigma")] for r in group]
            == table("cdc")[sex]
        )
        for row in group:
            age = float(row["agemos"])
            if not 24 <= age < 240:
                continue
            for key in [
                "P3",
                "P5",
                "P10",
                "P25",
                "P50",
                "P75",
                "P85",
                "P90",
                "P95",
                "P98",
                "P99",
                "P99_9",
                "P99_99",
            ]:
                expected = float(key[1:].replace("_", "."))
                result = calculate(
                    "bmi-for-age",
                    age_months=age,
                    sex=sex,
                    reference="cdc-2022",
                    height_cm=100,
                    weight_kg=float(row[key]),
                )["result"]
                differences.append(abs(result["percentile"] - expected))
    assert len(rows) == 438 and len(differences) == 5642 and max(differences) < 0.01
    return dict(
        rows=len(rows),
        percentiles=len(differences),
        max_error_percentage_points=max(differences),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )


def energy_inputs():
    # Order of the equations on Health Canada's reference page.
    sexes = ("male", "female")
    levels = ("inactive", "low_active", "active", "very_active")
    for month in (1, 4, 8, 24):
        for sex in sexes:
            yield dict(age_months=month, sex=sex, height_cm=55 + month, weight_kg=4 + month / 3)
    for age in (3, 6, 11, 15, 37):
        for sex in sexes:
            for level in levels:
                yield dict(
                    age_years=age,
                    sex=sex,
                    activity=level,
                    height_cm=min(94 + age * 5, 174),
                    weight_kg=min(8 + age * 3, 72),
                )
    for bmi in (17, 22, 27, 33):
        for level in levels:
            yield dict(
                age_years=32,
                sex="female",
                height_cm=163,
                weight_kg=76,
                gestation_weeks=29,
                pre_pregnancy_bmi=bmi,
                activity=level,
            )
    for stage in ("months_0_6", "months_7_12"):
        for age in (17, 31):
            for level in levels:
                yield dict(
                    age_years=age,
                    sex="female",
                    height_cm=162,
                    weight_kg=60,
                    breastfeeding=stage,
                    activity=level,
                )


def energy(path):
    # Parse numeric coefficients only. Never evaluate external expressions.
    html = BeautifulSoup(path.read_bytes(), "html.parser")
    equations = [
        p.get_text(" ", strip=True)
        for p in html.select("p,li")
        if p.get_text(" ", strip=True).startswith("EER =")
    ]
    assert len(equations) == 80
    diffs = []
    for idx, (line, inputs) in enumerate(zip(equations, energy_inputs(), strict=True)):
        cleaned = re.sub(r"[^.0-9+\-]", "", line.replace("–", "-").replace("−", "-"))
        terms = list(map(Decimal, re.findall(r"[+-]?\d+(?:\.\d+)?", cleaned)))
        assert len(terms) == (4 if 40 <= idx < 48 else 6 if 48 <= idx < 72 else 5), idx
        years = (
            Decimal(inputs["age_months"]) / 12
            if "age_months" in inputs
            else Decimal(inputs["age_years"])
        )
        factors = [1, years, inputs["height_cm"], Decimal(str(inputs["weight_kg"]))]
        if "gestation_weeks" in inputs:
            factors.append(inputs["gestation_weeks"])
        factors.extend([1] * (len(terms) - len(factors)))
        expected = sum(v * factor for v, factor in zip(terms, factors, strict=True))
        actual = calculate("energy-requirement", **inputs)["result"]["kcal_day"]
        error = abs(float(expected) - actual)
        assert error < 1e-8, (idx, error)
        diffs.append(error)
    return dict(equations=len(diffs), max_error_kcal_day=max(diffs))


def framingham(path):
    import xlrd

    # Read only cached numeric results in the published workbook.
    sheet = xlrd.open_workbook(str(path)).sheet_by_name("Sheet2")
    assert sheet.col_values(0, 2, 9) == ["AGE", "SBP", "TCL", "HDL", "SMOKE", "TRTBP", "DIAB"]
    age, sbp, total, hdl, smoking, _, diabetes = sheet.col_values(1, 2, 9)
    assert smoking == diabetes == "n"
    assert age.is_integer()
    errors = []
    for col, sex, treated in [
        (3, "male", False),
        (4, "male", True),
        (5, "female", False),
        (6, "female", True),
    ]:
        label = f"Coeff. {sex.title()} " + ("TRT" if treated else "No TRT")
        assert sheet.cell_value(0, col) == label
        expected = 100 * sheet.cell_value(12, col)
        got = calculate(
            "framingham-cvd",
            sex=sex,
            age_years=int(age),
            systolic_mmhg=sbp,
            total_cholesterol_mg_dl=total,
            hdl_mg_dl=hdl,
            smoker=False,
            bp_treatment=treated,
            diabetes=False,
            prior_cvd=False,
        )["result"]["ten_year_percent"]
        errors.append(abs(expected - got))
    assert max(errors) < 1e-9
    return dict(scenarios=len(errors), max_error_percentage_points=max(errors))


def rebuild(source):
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work) / "biomathkit" / "datasets"
        folder.mkdir(parents=True)
        subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("import_tables.py").resolve()),
                str(source.resolve()),
                str(folder),
                "--include-cdc",
            ],
            cwd=work,
            check=True,
        )
        reference = {k: v for k, v in MANIFEST.items() if k != "retention.json"}
        names = set(reference) | {"manifest.json"}
        assert {file.name for file in folder.iterdir()} == names
        assert json.loads((folder / "manifest.json").read_text()) == reference
        for name, entry in reference.items():
            assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == entry["sha256"], name
        return len(reference)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Assertions must be enabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Also install pyreadr and pandas before running this check",
    )
    args = parser.parse_args()
    report = {
        "cdc": cdc(args.source / "cdc.csv"),
        "energy": energy(args.source / "eer.html"),
        "framingham": framingham(args.source / "framingham.xls"),
    }
    if args.rebuild:
        report["rebuilt"] = rebuild(args.source)
    print(json.dumps(report, indent=2))
