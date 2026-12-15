"""Network-enabled evidence replay. No model or BioMathKit imports. No records are saved."""

import argparse
import hashlib
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from bs4 import BeautifulSoup

from .audit import AUDITED, ROOT, validate

FILES = {
    "BIOPRO_L": "912b345aad6b71d53a3bc299a7f3bb0d5530e9fa5b6e76d2d00103979861a476",
    "TCHOL_E": "1e137eb4fcccd0c0e104b4b1849f00b09e8a9077e2143e844a09bb673507fff1",
    "TRIGLY_E": "59b5e7d9d15e003c6892893052a1820851c744fffa091f637c3b8881bab1e85e",
    "HDL_E": "3c7021fb4411990551c3ea3f86c5b870c325a23b2b1656054d1ec10883bee19c",
}


def read(url):
    if not url.startswith("https://"):
        raise ValueError("Expected HTTPS")
    with urlopen(url, timeout=45) as response:
        return response.read()


def normalize(s):
    return " ".join(s.replace(r"\/", "/").lower().split())


def check(item, cache=None):
    key, src = item
    if not src["checks"]:
        return key, None
    saved = cache / f"{key}.txt" if cache else None
    if saved and saved.is_file():
        text = saved.read_text(encoding="utf-8")
    else:
        text = extract_text(read(src["url"]))
    t = normalize(text)
    for probe in src["checks"]:
        if normalize(probe) not in t:
            raise ValueError(f"{key}: evidence text changed or unavailable. Check {src['url']}")
    if saved and not saved.exists():
        saved.write_text(text, encoding="utf-8")
    return key, t


def extract_text(b):
    if b.startswith(b"%PDF"):
        out = subprocess.run(
            ["pdftotext", "-", "-"], input=b, stdout=subprocess.PIPE, timeout=40, check=True
        )
        text = out.stdout.decode("utf-8")
    else:
        text = BeautifulSoup(b, "html.parser").get_text(" ", strip=True)
    return text


def nhanes():
    import pandas as pd

    frames = {}
    for name, digest in FILES.items():
        year = 2021 if name == "BIOPRO_L" else 2007
        b = read(f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{name}.xpt")
        if hashlib.sha256(b).hexdigest() != digest:
            raise ValueError(f"Unexpected data for {name}")
        frames[name] = pd.read_sas(BytesIO(b), format="xport").set_index("SEQN")
        if not frames[name].index.is_unique:
            raise ValueError(f"Duplicate participants in {name}")
    return frames


def compare(pages, frames):
    """Compare reference equations against released pairs at CDC reporting precision."""
    import pandas as pd

    controls = {}
    rows, _ = validate()
    verified = 0

    def test(name, actual, expected, limit):
        delta = (actual - expected).abs()
        if delta.empty or delta.isna().any() or delta.max() > limit + 1e-10:
            raise ValueError(name)
        controls[name] = {
            "n": len(delta),
            "maximum_absolute_difference": round(float(delta.max()), 10),
            "allowed": limit,
        }

    # One reporting half-unit per column. Published glucose SI values are integer-rounded.
    for file, u, v, p, key, limit in [
        ("BIOPRO_L", "LBXSGL", "LBDSGLSI", "chem", 41, 0.5),
        ("BIOPRO_L", "LBXSCR", "LBDSCRSI", "chem", 43, 0.005),
        ("TCHOL_E", "LBXTC", "LBDTCSI", "tc", 42, 0.005),
        ("BIOPRO_L", "LBXSCH", "LBDSCHSI", "chem", None, 0.005),
    ]:
        factor = float(re.search(v.lower() + r"\) by multiplying by ([0-9]+\.[0-9]+)", pages[p])[1])
        pairs = frames[file][[u, v]].dropna()
        test(u, pairs[u] * factor, pairs[v], limit)
        controls[u]["factor"] = factor
        if key is not None:
            for row in rows:
                if row["template"] == key:
                    verified += 1
                if (
                    row["template"] == key
                    and abs(row["inputs"]["value"] * factor - row["expected"]) > 1e-12
                ):
                    raise ValueError(row["row"])
    # Align participants, never row positions. Compare with CDC's derived LDL, not a measured LDL assay.
    lipids = pd.concat([frames[f] for f in ("TCHOL_E", "TRIGLY_E", "HDL_E")], axis=1)[
        ["LBXTC", "LBDHDD", "LBXTR", "LBDLDL"]
    ].dropna()
    test("LBDLDL", lipids.LBXTC - lipids.LBDHDD - lipids.LBXTR / 5, lipids.LBDLDL, 0.5)
    if verified != 45:
        raise ValueError("Missing conversion cases")
    return controls


def external_checks(pages):
    """Use published constants, the structured inputs and external numerical libraries."""
    from math import isclose, sqrt

    import pandas as pd
    from pint import UnitRegistry
    from scipy.stats import theilslopes

    def numbers(page, pattern):
        match = re.search(pattern, pages[page])
        if match is None:
            raise ValueError((page, pattern))
        return list(map(float, match.groups()))

    (sugar,) = numbers("sugar", r"gram of sugar provides (\d+) calories")
    (kcal,) = numbers("kcal", r"1 kcal = ([\d.]+) kj")
    (magnesium,) = numbers("efsa", r"men and (\d+) mg/day for women")
    (bsa,) = numbers("bsa", r"height × weight \) / (\d+)")
    n, d = numbers("bench", r"(\d+)/\((\d+) − rep")
    intercept, pounds, years, sex, minutes, pulse = numbers(
        "walk", r"max = ([\d.]+) - ([\d.]+).*?- ([\d.]+).*?\+ ([\d.]+).*?- ([\d.]+).*?- ([\d.]+)"
    )
    (iu,) = numbers("vitamin", r"equal to (\d+) iu")
    mass = {
        symbol: numbers("mass", symbol + r" ([\d.]+)")[0]
        for symbol in ("magnesium", "oxygen", "sodium", "chlorine")
    }
    ranges = [
        numbers("sleep", label + r" (\d+)–(\d+) " + u + r" (\d+)–\d+ hours")
        for label, u in (("infant", "months"), ("toddler", "years"))
    ]
    ranges.append(numbers("sleep", r"(13)–(17) years (\d+)–\d+ hours"))
    sys, dia = numbers("map", r"1/(\d+) sbp\+(\d+)/3 dbp")
    units = UnitRegistry()
    (gi,) = numbers("gi", r"gi ÷ (\d+) x")
    (density,) = numbers("density", r"appropriate units\)/(\d+) kcal")
    checked = 0
    rows, _ = validate()
    for r in rows:
        k = r["template"]
        v = r["inputs"]
        if k == 1:
            value = v["energy_kcal"] * 0.1 / sugar
        elif k == 2:
            value = v["gi"] / gi * v["available_carbohydrate_g"]
        elif k == 3:
            value = v["natural_fiber_g"] / (v["energy_kcal"] * kcal / 1000)
        elif k in (4, 5):
            foods = v["nutrients"]
            scale = density / foods["energy_kcal"] if k == 4 else v["serving_g"] / v["weight_g"]
            value = foods["fiber_g"] * scale
        elif k == 6:
            means = pd.Series([pd.DataFrame(v[part]).fiber_g.mean() for part in ("before", "after")])
            value = means.pct_change().iloc[-1] * 100
        elif k in (7, 8):
            groups = pd.DataFrame(v["items"]).groupby("source").protein_g.sum()
            value = 100 * groups["plant" if k == 7 else "animal"] / groups.sum()
        elif k == 9:
            diary = pd.DataFrame(v["days"])
            value = (diary.intake_kcal - diary.expenditure_kcal).mean()
        elif k == 10:
            value = magnesium - pd.DataFrame(v["records"]).magnesium_mg.mean()
        elif k in (11, 12):
            height = v["height_cm"] * units.cm
            if k == 11:
                value = (v["weight_kg"] * units.kg / height**2).to("kg/m**2").magnitude
            else:
                value = (v["target_bmi"] * units.kg / units.m**2 * height**2).to("kg").magnitude
        elif k == 13:
            value = sqrt(v["height_cm"] * v["weight_kg"] / bsa)
        elif k == 14:
            value = v["waist_cm"] / v["height_cm"]
        elif k in (15, 16):
            weights = pd.Series([v["initial_kg"], v["final_kg"]])
            fractions = pd.Series([v["initial_fat_percent"], v["final_fat_percent"]]) / 100
            value = (weights * (fractions if k == 15 else 1 - fractions)).diff().iloc[-1]
        elif k == 17:
            loss = (v["before_kg"] - v["after_kg"] + v["fluid_l"] - v["urine_l"]) * units.liter
            value = (loss / (v["duration_minutes"] * units.minute)).to("liter/hour").magnitude
        elif k == 18:
            value = v["load_kg"] * n / (d - v["repetitions"])
        elif k == 19:
            gross = v["met"] * v["weight_kg"]
            value = (
                ((gross - v["weight_kg"]) * v["duration_minutes"] * units.minute).to("hour").magnitude
            )
        elif k == 20:
            value = (v["intake_kcal"] - v["net_exercise_kcal"]) / v["fat_free_mass_kg"]
        elif k == 21:
            value = (
                intercept
                - pounds * (v["weight_kg"] * units.kg).to("lb").magnitude
                - years * v["age_years"]
                + sex * (v["sex"] == "male")
                - minutes * v["mile_seconds"] / 60
                - pulse * v["finish_bpm"]
            )
        elif k == 22:
            value = v["asleep_minutes"] / v["in_bed_minutes"] * 100
        elif k in (23, 24, 32):
            series = pd.Series(v["daily_hours"], dtype=float)
            age = v.get("age_months", v.get("age_years", 0) * 12)
            matches = [
                lo for (a, b, lo), unit in zip(ranges, [1, 12, 12], strict=True) if a <= age // unit <= b
            ]
            if len(matches) != 1:
                raise ValueError("Overlapping sleep recommendations")
            value = series.mean() if k == 24 else (matches[0] - series).clip(lower=0).sum()
        elif k in (25, 26):
            times = {}
            for ep in v["episodes"]:
                midpoint = pd.to_datetime([ep["start"], ep["end"]], utc=True).mean()
                times[ep["day_type"]] = (midpoint - midpoint.normalize()) / pd.Timedelta(hours=1)
            value = times["free"] if k == 25 else abs(times["free"] - times["work"])
        elif k in (27, 28):
            values = pd.DataFrame(v["observations"]).value
            value = values.pct_change().iloc[-1] * 100 if k == 27 else values.diff().iloc[-1]
        elif k in (29, 30):
            obs = pd.DataFrame(v["observations"])
            dates = pd.to_datetime(obs.day)
            weeks = (dates - dates.min()).dt.days / 7
            value = (
                theilslopes(obs.value, weeks).slope
                if k == 29
                else obs.value.rolling(v["window"]).mean().iloc[-1]
            )
        elif k == 31:
            # WHO 6–9 row checked separately against the published age table.
            if not 6 <= v["age_years"] <= 9:
                raise ValueError("Check age group")
            value = 350 - v["produce_g"]
        elif k == 33:
            value = (pd.Timestamp(v["as_of"]) - pd.Timestamp(v["last_period"])).days
        elif k == 36:
            value = v["amount"] / iu
        elif k == 37:
            value = v["amount"] * mass["magnesium"] / (mass["magnesium"] + mass["oxygen"])
        elif k == 38:
            value = 1000 * v["value"] * mass["sodium"] / (mass["sodium"] + mass["chlorine"])
        elif k == 39:
            diet, supplement = v["sources"]
            total = diet["amount"] * units.mg / units.day + supplement[
                "amount"
            ] * units.mg / units.kg / units.day * (v["weight_kg"] * units.kg)
            value = (total / (v["weight_kg"] * units.kg)).to("mg/kg/day").magnitude
        elif k == 40:
            series = [v["food"], v["fortified"], *[pr["amounts"] for pr in v["products"]]]
            value = pd.DataFrame(series).sum(axis=0).mean()
        elif k == 44:
            (denominator,) = numbers("ldl", r"triglycerides/(\d+)")
            value = (
                v["total_cholesterol_mg_dl"]
                - v["hdl_mg_dl"]
                - v["fasting_triglycerides_mg_dl"] / denominator
            )
        elif k == 45:
            value = (v["systolic_mmhg"] + dia * v["diastolic_mmhg"]) / sys
        elif k in (34, 35, 41, 42, 43):
            continue
        else:
            raise ValueError(k)
        if not isclose(value, r["expected"], abs_tol=1e-10, rel_tol=0):
            raise ValueError((r["row"], value, r["expected"]))
        checked += 1
    if checked != 435:
        raise ValueError("Incomplete cross-check")
    return checked


def status_checks(pages):
    """Check that the two nonnumeric controls test the intended preconditions."""
    rows, _ = validate()
    if "height in meters" not in pages["bmi"] or "not accurate" not in pages["lpa"]:
        raise ValueError("Check published preconditions")
    count = 0
    for row in rows:
        k = row["template"]
        args = row["inputs"]
        if k == 34:
            if (
                "height_cm" in args
                or "Height unavailable" not in row["question"]
                or row["expected"] != "missing"
            ):
                raise ValueError(row["row"])
        elif k == 35:
            if (args["analyte"], args["unit"], args["target"], row["expected"]) != (
                "lipoprotein_a",
                "mg/dL",
                "nmol/L",
                "unsupported",
            ) or "universal factor" not in row["question"]:
                raise ValueError(row["row"])
        else:
            continue
        count += 1
    if count != 20:
        raise ValueError("Missing status cases")
    return count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--cache", type=Path, help="Local directory of extracted publisher text. Never commit it."
    )
    opts = parser.parse_args()
    if opts.cache:
        opts.cache.mkdir(parents=True, exist_ok=True)
    if validate()[0] != json.loads(AUDITED.read_bytes()):
        raise ValueError("Rebuild and inspect the audited dataset before verification")
    sources = json.loads((ROOT / "sources.json").read_text())
    with ThreadPoolExecutor(4) as pool:
        pages = dict(pool.map(partial(check, cache=opts.cache), sources.items()))
    print(
        json.dumps(
            dict(
                dataset=hashlib.sha256(AUDITED.read_bytes()).hexdigest(),
                inputs={
                    k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest()
                    for k in ("sources.json", "rules.tsv", "audit.csv")
                },
                automated=sorted(k for k, t in pages.items() if t),
                manual=sorted(k for k, t in pages.items() if t is None),
                page_hashes={k: hashlib.sha256(t.encode()).hexdigest() for k, t in pages.items() if t},
                external_checks=external_checks(pages),
                status_checks=status_checks(pages),
                nhanes=compare(pages, nhanes()),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
