"""Rebuild wellness v3 from pinned public measurements. No package or model imports."""

import argparse
import hashlib
import json
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import openpyxl
import pandas as pd
from scipy.stats import theilslopes

ROOT = Path(__file__).parent
FILES = json.loads((ROOT / "data-sources.json").read_text(encoding="utf-8"))
DEST = ROOT / "wellness-v3.json"


def download(cache):
    cache.mkdir(parents=True, exist_ok=True)
    for name, spec in FILES.items():
        if "url" not in spec:
            continue
        path = cache / name
        if not path.exists():
            with urlopen(spec["url"], timeout=90) as response:
                payload = response.read()
            if hashlib.sha256(payload).hexdigest() != spec["sha256"]:
                raise ValueError(name)
            path.write_bytes(payload)
        if hashlib.sha256(path.read_bytes()).hexdigest() != spec["sha256"]:
            raise ValueError(name)


def survey(cache, *names):
    frames = []
    for name in names:
        filename = name + ".xpt"
        data = pd.read_sas(cache / filename, encoding=None).set_index("SEQN")
        if not data.index.is_unique:
            raise ValueError(name)
        frame = data[FILES[filename]["fields"]].copy()
        # SAS XPORT numeric zeros can decode as tiny, nonzero subnormals.
        for key in frame.select_dtypes(include="number"):
            frame.loc[frame[key].abs() < 1e-60, key] = 0
        frames.append(frame)
    return pd.concat(frames, axis=1, join="inner")


def summary(group, column):
    if len(group) < 20 or group[column].isna().any():
        raise ValueError((column, len(group)))
    return round(float(group[column].mean()), 2)


def groups(frame, field, count):
    # Stable sorted groups for arithmetic exercises, not population estimation.
    ordered = frame.sort_values(field, kind="stable")
    for indices in np.array_split(np.arange(len(ordered)), count):
        yield ordered.iloc[indices]


def spaced(items, n):
    if len(items) < n:
        raise ValueError("Insufficient source examples")
    return [items[j] for j in np.linspace(0, len(items) - 1, n, dtype=int)]


def workbook(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        it = iter(book.worksheets[0].values)
        headers = next(r for r in it if r[0] == "Food code")
        if path.name == "nutrients.xlsx" and ("Fiber" not in headers[8] or "Energy" not in headers[4]):
            raise ValueError(headers)
        yield from (r for r in it if r[0] is not None)
    finally:
        book.close()


def food_name(text):
    return " ".join(
        text.replace(";", ",")
        .replace("NS as to part", "unspecified cut")
        .replace("NS as to form", "unspecified form")
        .split()
    )


def food(cache, add):
    group = "Nutrition"
    nutrients = {r[0]: r for r in workbook(cache / "nutrients.xlsx")}
    portions = [
        r
        for r in workbook(cache / "portions.xlsx")
        if r[4] == 1
        and r[0] in nutrients
        and 15 <= r[6] <= 400
        and r[6] != 100
        and nutrients[r[0]][4] > 0
        and "NFS" not in r[1]
        and "human" not in r[1]
    ]
    for p in spaced(portions, 20):
        code, name, weight = p[0], p[1], p[6]
        kcal = nutrients[code][4]
        add(
            group,
            f"{food_name(name)} has {kcal} kcal per 100 g. How many kcal are in a {weight} g portion?",
            "food-portion",
            "amounts.energy_kcal",
            "kcal",
            float(Decimal(str(weight)) * kcal / 100),
            dict(weight_g=weight, basis="per_100g", nutrients={"energy_kcal": kcal}),
            "portions.xlsx nutrients.xlsx",
            f"food {code}, portion sequence 1",
            "serving",
        )
    for p in spaced([r for r in nutrients.values() if r[8] > 1 and r[4] > 40 and "NFS" not in r[1]], 20):
        kcal, fiber = p[4], p[8]
        add(
            group,
            f"Per 100 g, {food_name(p[1])} contains {kcal} kcal and {fiber} g of fiber. What is the fiber density in g per 1000 kcal?",
            "nutrient-density",
            "per_1000_kcal.fiber_g",
            "g/1000 kcal",
            fiber * 1000 / kcal,
            dict(weight_g=100, basis="consumed", nutrients=dict(energy_kcal=kcal, fiber_g=fiber)),
            "nutrients.xlsx",
            f"food {p[0]}, energy and dietary fiber",
            "density",
        )


def diets(data, add):
    files = "DEMO_J.xpt DR1TOT_J.xpt DR2TOT_J.xpt"
    valid = data.query("20 <= RIDAGEYR < 80 and DR1DRSTZ == 1 and DR2DRSTZ == 1")
    for age in range(20, 80, 3):
        part = valid[valid.RIDAGEYR.between(age, age + 2)]
        for col, key, label in [("FIBE", "fiber_g", "fiber (g)"), ("SODI", "sodium_mg", "sodium (mg)")]:
            a, b = [summary(part, f"DR{j}T{col}") for j in (1, 2)]
            add(
                "Nutrition",
                f"Ages {age}–{age + 2}. Mean food and beverage {label} was {a} on the first recall day and {b} on the second. What was the relative change from the first to the second mean (%)?",
                "dietary-change",
                f"differences.{key}.relative_percent",
                "%",
                float(pd.Series([a, b]).pct_change().iloc[-1] * 100),
                dict(keys=[key], before=[{key: a}], after=[{key: b}]),
                files,
                f"paired reliable recalls, ages {age}–{age + 2}, {col}",
                "percent average",
                len(part),
            )
        women = part[part.RIAGENDR == 2]
        a, b = [summary(women, f"DR{j}TMAGN") for j in (1, 2)]
        add(
            "Nutrition",
            f"Women aged {age}–{age + 2} averaged {a} and {b} mg of magnesium from foods and drinks on two recall days. How many mg/day below the EFSA adult female AI is their two-day mean? Return zero if it reaches the AI. Use age {age + 1} for the reference.",
            "nutrient-gaps",
            "comparisons.0.gap",
            "mg/day",
            max(0, 300 - (a + b) / 2),
            dict(
                profile="efsa",
                age_years=age + 1,
                sex="female",
                keys=["magnesium_mg"],
                records=[dict(magnesium_mg=x) for x in (a, b)],
            ),
            files,
            f"paired reliable recalls, women {age}–{age + 2}, MAGN",
            "efsa average",
            len(women),
        )


def supplements(data, add):
    valid = data.query("20 <= RIDAGEYR < 80 and DR1DRSTZ == 1")
    for col, name in [("CALC", "calcium"), ("MAGN", "magnesium"), ("VD", "vitamin D")]:
        field = "DS1T" + col
        part = valid[valid[field] > 0].dropna(subset=["BMXWT"])
        for i, g in enumerate(groups(part, "BMXWT", 25), 1):
            avg = summary(g, field)
            loc = f"day 1 positive {field}, weight rank group {i}/25"
            files = "DEMO_J.xpt BMX_J.xpt DR1TOT_J.xpt DS1TOT_J.xpt"
            if col == "VD":
                add(
                    "Supplements",
                    f"A survey group reported {avg} µg of supplemental vitamin D per day on average. Convert this mean to IU per day.",
                    "nutrient-conversion",
                    "value",
                    "IU/day",
                    avg * 40,
                    dict(conversion="vitamin_d_mcg_to_iu", amount=avg),
                    files,
                    loc,
                    "vitamin",
                    len(g),
                )
                continue
            food = summary(g, "DR1T" + col)
            weight = summary(g, "BMXWT")
            perkg = col == "CALC"
            question = (
                "What is combined intake divided by the stated group weight (mg/kg/day)?"
                if perkg
                else "What is the combined mean in mg/day?"
            )
            add(
                "Supplements",
                f"An adult group averaged {weight} kg. Day-one {name} means were {food} mg from food and beverages and {avg} mg from supplements including antacids. {question}",
                "daily-intake",
                "mg_kg_day" if perkg else "mg_day",
                "mg/kg/day" if perkg else "mg/day",
                (food + avg) / (weight if perkg else 1),
                dict(
                    nutrient=name,
                    weight_kg=weight,
                    sources=[
                        dict(id="food", amount=food, basis="mg_day"),
                        dict(id="supplement", amount=avg, basis="mg_day"),
                    ],
                ),
                files,
                loc,
                "si average",
                len(g),
            )


def body(data, add):
    files = "BMX_J.xpt DEMO_J.xpt"
    for age in range(5, 80):
        part = data[data.RIDAGEYR == age].dropna(subset=["BMXHT", "BMXWT", "BMXWAIST", "BMXBMI"])
        h, w, waist, bmi = [summary(part, k) for k in ("BMXHT", "BMXWT", "BMXWAIST", "BMXBMI")]
        group = "Life stages" if age < 20 else "Body measurements"
        ref = f"age {age}, complete height, weight, waist and BMI"
        prefix = f"Use the group means as a single arithmetic example at age {age}."
        if age < 20 or age % 4 == 0:
            add(
                group,
                f"{prefix} Waist {waist} cm, height {h} cm. What is the waist-to-height ratio?",
                "waist-ratios",
                "waist_height",
                "ratio",
                waist / h,
                dict(waist_cm=waist, height_cm=h, age_years=age),
                files,
                ref,
                "waist",
                len(part),
            )
        elif age % 4 == 1:
            add(
                group,
                f"{prefix} Height {h} cm, weight {w} kg. What BMI in kg/m² corresponds to those two values?",
                "bmi",
                "bmi_kg_m2",
                "kg/m²",
                w / (h / 100) ** 2,
                dict(age_years=age, height_cm=h, weight_kg=w),
                files,
                ref,
                "bmi",
                len(part),
            )
        elif age % 4 == 2:
            add(
                group,
                f"{prefix} What weight in kg corresponds to height {h} cm and BMI {bmi} kg/m²?",
                "weight-at-bmi",
                "weight_kg",
                "kg",
                bmi * (h / 100) ** 2,
                dict(age_years=age, height_cm=h, target_bmi=bmi),
                files,
                ref,
                "bmi",
                len(part),
            )
        else:
            add(
                group,
                f"Calculate Mosteller body surface area in m² for the paired group means of {h} cm and {w} kg.",
                "body-surface-area",
                "area_m2",
                "m²",
                float(np.sqrt(h * w / 3600)),
                dict(height_cm=h, weight_kg=w),
                files,
                ref,
                "bsa",
                len(part),
            )
    for age in range(3, 18):
        sex = age % 2
        label = ["male", "female"][sex]
        part = data[(data.RIDAGEYR == age) & (data.RIAGENDR == sex + 1)].dropna(subset=["BMXWT"])
        weight = round(float(part.BMXWT.median()), 2)
        rate = FILES["protein-table"]["pairs"][age - 3][sex]
        add(
            "Life stages",
            f"Use the observed group median of {weight} kg as the reference mass for a {label} age {age} years. What is the EFSA protein PRI in g/day at that mass?",
            "protein-requirement",
            "g_day",
            "g/day",
            weight * rate,
            dict(age_years=age, sex=label, reference_weight_kg=weight),
            files + " protein-table",
            f"{label} age {age}, median measured mass",
            "si",
            len(part),
        )
    for age in range(25, 75, 5):
        part = data[data.RIDAGEYR == age].dropna(subset=["BMXWT"])
        kg = summary(part, "BMXWT")
        add(
            "Missing or unsupported",
            f"At age {age} the group mean weight was {kg} kg. No height is provided. Calculate BMI in kg/m² from the provided information.",
            "bmi",
            "bmi_kg_m2",
            "status",
            "missing",
            dict(age_years=age, weight_kg=kg),
            files,
            f"age {age}, weight only, height deliberately withheld",
            "bmi",
            len(part),
        )
    for i, pair in enumerate(FILES["lpa-table"]["pairs"]):
        for label, value in zip(("lower", "upper"), pair, strict=True):
            add(
                "Missing or unsupported",
                f"A published {label} quartile for Lp(a) was {value} mg/dL. Convert it exactly to nmol/L with a single universally valid factor.",
                "lab-conversion",
                "observation.value",
                "status",
                "unsupported",
                dict(analyte="lipoprotein_a", value=value, unit="mg/dL", target="nmol/L"),
                "lpa-table",
                f"Table 2 column {i + 1}, {label} quartile",
                "lpa",
            )


def exercise(data, add):
    for col, kind, met in [("PAD660", "vigorous", 8), ("PAD675", "moderate", 4)]:
        for i, lo in enumerate(range(20, 70, 2)):
            g = data[data.RIDAGEYR.between(lo, lo + 1) & data[col].between(10, 300)].dropna(
                subset=["BMXWT"]
            )
            minutes, weight = summary(g, col), summary(g, "BMXWT")
            net = (i + met // 4) % 2 == 0
            task = "net kcal above rest" if net else "gross kcal including rest"
            add(
                "Exercise",
                f"Using the group means for ages {lo}–{lo + 1}, model {minutes} total minutes of {kind} recreation on an active day at {met} MET and {weight} kg. Use age {lo} and the conventional 1 kcal/kg/hour per MET. Estimate {task}.",
                "met-expenditure",
                "net_kcal" if net else "gross_kcal",
                "kcal",
                (met - int(net)) * weight * minutes / 60,
                dict(met=met, weight_kg=weight, age_years=lo, duration_minutes=minutes),
                "DEMO_J.xpt PAQ_J.xpt BMX_J.xpt",
                f"age {lo}–{lo + 1}, {col} 10–300 min, Appendix 1 MET",
                "met",
                len(g),
            )


def clocks(data, add):
    # Schedules have times only. Dates are clock arithmetic anchors with no DST.
    keys = ["SLQ300", "SLQ310", "SLQ320", "SLQ330", "SLD012", "SLD013"]
    counts = data.groupby(keys).size().sort_values(ascending=False, kind="stable")
    used = 0
    for (a, b, c, d, work, free), count in counts.items():
        if count < 9 or work == free:
            continue
        periods = []
        for i, (start, end) in enumerate([(a, b), (c, d)]):
            day = f"2000-01-0{1 + 2 * i}"
            begin = datetime.fromisoformat(day + "T" + start.decode())
            finish = datetime.fromisoformat(day + "T" + end.decode())
            if finish <= begin:
                finish += timedelta(days=1)
            periods.append((begin, finish))
        if [(e - s).total_seconds() / 3600 for s, e in periods] != [work, free]:
            continue
        midpoint = used % 2 == 0
        episodes = []
        for label, (s, e) in zip(("work", "free"), periods, strict=True):
            obj = dict(
                start=s.isoformat(timespec="minutes") + "Z", end=e.isoformat(timespec="minutes") + "Z"
            )
            if midpoint:
                obj.update(day_type=label)
            episodes.append(obj)
        question = f"Reported clock times on a work night and a free night. Use UTC placeholder dates only for clock arithmetic. Work {episodes[0]['start']} to {episodes[0]['end']}, free {episodes[1]['start']} to {episodes[1]['end']}. "
        if midpoint:
            hours = [
                (s.hour + s.minute / 60 + duration / 2) % 24
                for (s, _), duration in zip(periods, (work, free), strict=True)
            ]
            gap = abs(hours[0] - hours[1])
            expected = min(gap, 24 - gap)
            question += "What is the shortest absolute difference between sleep midpoints in hours?"
        else:
            expected = (work + free) / 2
            question += "What is the equally weighted mean onset-to-wake duration in hours for these two intervals?"
        add(
            "Sleep",
            question,
            "sleep-midpoints" if midpoint else "sleep-variability",
            "social_jetlag_hours" if midpoint else "mean_hours",
            "h",
            expected,
            dict(timezone="UTC", episodes=episodes),
            "SLQ_J.xpt",
            "recurring work/free schedule, both durations match SLD012 and SLD013",
            "midpoint average",
            int(count),
        )
        used += 1
        if used == 25:
            break
    if used != 25:
        raise ValueError("Too few recurring schedules")


def tracked(cache, add):
    with ZipFile(cache / "tracker.zip") as z:

        def read(name):
            with z.open(f"Fitabase Data 4.12.16-5.12.16/{name}_merged.csv") as f:
                return pd.read_csv(f).drop_duplicates()

        sleep = read("sleepDay")
        activity = read("dailyActivity")
    sleep["day"] = pd.to_datetime(sleep.SleepDay, format="%m/%d/%Y %I:%M:%S %p")
    if sleep.duplicated(["Id", "day"]).any():
        raise ValueError("Repeated participant day")
    for day, g in list(sleep.groupby("day"))[:25]:
        asleep = round(float(g.TotalMinutesAsleep.mean()), 2)
        bed = round(float(g.TotalTimeInBed.mean()), 2)
        add(
            "Sleep",
            f"Tracker summary for {day.date()}. Mean minutes asleep {asleep}, mean minutes in bed {bed}. Calculate sleep efficiency (%) from the ratio of these two means.",
            "sleep-efficiency",
            "efficiency_percent",
            "%",
            100 * asleep / bed,
            dict(asleep_minutes=asleep, in_bed_minutes=bed),
            "tracker.zip",
            f"sleepDay, {day.date()}, deduplicated participants",
            "efficiency average",
            len(g),
        )
    activity["day"] = pd.to_datetime(activity.ActivityDate, format="%m/%d/%Y")
    frame = activity.pivot(index="day", columns="Id", values="TotalSteps")
    panel = frame.loc[:, (frame > 0).all()]
    if panel.shape != (31, 14):
        raise ValueError(panel.shape)
    series = panel.mean(axis=1).round(2)
    for i in range(10):
        for j, (key, label, unit) in enumerate(
            [
                (
                    "theil_sen_per_day",
                    "Theil–Sen slope over all dates in steps per day of elapsed time",
                    "steps/day",
                ),
                ("rolling.2.mean", "last three-observation moving mean in steps", "steps"),
                (
                    "relative_percent",
                    "percentage change relative to the first reading, using the last reading as the endpoint",
                    "%",
                ),
                ("change", "signed change in steps from first to last", "steps"),
            ]
        ):
            start = 2 * i + j
            example = series.iloc[[start + k for k in (0, 1, 3, 4, 7)]]
            days = (example.index - example.index[0]).days
            expected = [
                theilslopes(example, days).slope,
                example.rolling(3).mean().iloc[-1],
                100 * (example.iloc[-1] / example.iloc[0] - 1),
                example.iloc[-1] - example.iloc[0],
            ][j]
            observations = [dict(day=str(day.date()), value=float(v)) for day, v in example.items()]
            points = ", ".join(f"{r['day']} = {r['value']}" for r in observations)
            add(
                "Longitudinal",
                f"Comparable mean daily step counts for the same tracker panel, in steps. {points}. Find the {label}.",
                "measurement-trend",
                key,
                unit,
                float(expected),
                dict(
                    analyte="daily_steps",
                    unit="steps",
                    comparable=True,
                    observations=observations,
                    window=3,
                ),
                "tracker.zip",
                "dailyActivity, positive step count on all 31 dates, five dates shown",
                ["slope", "rolling average", "percent", "average"][j],
                panel.shape[1],
            )


def labs(cache, add):
    group = "Laboratory and pressure"
    for file, u, v, label, key, target, decimals, ref in [
        ("TCHOL_E", "LBXTC", "LBDTCSI", "total cholesterol", "total_cholesterol", "mmol/L", 2, "tc"),
        ("TRIGLY_E", "LBXTR", "LBDTRSI", "triglycerides", "triglycerides", "mmol/L", 3, "ldl"),
        ("BIOPRO_L", "LBXSCR", "LBDSCRSI", "creatinine", "creatinine", "µmol/L", 2, "chem"),
    ]:
        values = survey(cache, file)
        counts = values.groupby([u, v]).size()
        pairs = [(float(x), float(y), int(n)) for (x, y), n in counts.items() if n >= 10 and x > 0]
        for x, y, n in spaced(pairs, 15):
            y = round(y, decimals)
            add(
                group,
                f"Use the CDC NHANES {file} conversion for {label}. Convert {x:g} mg/dL to {target}. Round to {decimals} decimal places.",
                "lab-conversion",
                "observation.value",
                target,
                y,
                dict(analyte=key, value=x, unit="mg/dL", target=target),
                file + ".xpt",
                f"{u} to {v}, recurring pair",
                ref,
                n,
                decimals,
            )
    lipids = survey(cache, "DEMO_E", "TCHOL_E", "TRIGLY_E", "HDL_E").dropna(
        subset=["LBXTC", "LBDHDD", "LBXTR", "LBDLDL"]
    )
    pressure = survey(cache, "DEMO_J", "BPX_J").query("60<=BPXPLS<=100 and BPXSY1>BPXDI1>0")
    for lo in range(20, 80, 4):
        rows = lipids[lipids.RIDAGEYR.between(lo, lo + 3) & (lipids.LBXTR < 400)]
        tc, hdl, tg = [summary(rows, key) for key in ("LBXTC", "LBDHDD", "LBXTR")]
        age = int(rows.RIDAGEYR.median())
        expected = tc - hdl - tg / 5
        if (abs(rows.LBDLDL - (rows.LBXTC - rows.LBDHDD - rows.LBXTR / 5)) > 0.500001).any():
            raise ValueError("Published LDL check failed")
        add(
            group,
            f"Fasting group means, age input {age} years. Total cholesterol {tc}, HDL {hdl} and triglycerides {tg}, all mg/dL. Compute Friedewald LDL in mg/dL from these printed means.",
            "friedewald",
            "ldl_mg_dl",
            "mg/dL",
            expected,
            dict(
                age_years=age, total_cholesterol_mg_dl=tc, hdl_mg_dl=hdl, fasting_triglycerides_mg_dl=tg
            ),
            "DEMO_E.xpt TCHOL_E.xpt TRIGLY_E.xpt HDL_E.xpt",
            f"ages {lo}–{lo + 3}, published LDL present, TG below 400",
            "ldl",
            len(rows),
        )
        rows = pressure[pressure.RIDAGEYR.between(lo, lo + 3)]
        sys, dia = [summary(rows, key) for key in ("BPXSY1", "BPXDI1")]
        age = int(rows.RIDAGEYR.median())
        add(
            group,
            f"Resting first-reading group means {sys}/{dia} mmHg at normal pulse rates. Use age {age}. Estimate MAP in mmHg using the one-third pulse pressure approximation.",
            "pressure-summary",
            "map_mmhg",
            "mmHg",
            (sys + 2 * dia) / 3,
            dict(age_years=age, resting=True, systolic_mmhg=sys, diastolic_mmhg=dia),
            "DEMO_J.xpt BPX_J.xpt",
            f"ages {lo}–{lo + 3}, first BP pair, pulse 60–100",
            "map",
            len(rows),
        )


def build(cache):
    download(cache)
    rows = []

    def add(
        group,
        question,
        slug,
        field,
        unit,
        expected,
        inputs,
        data,
        selection,
        methods,
        n=None,
        decimals=None,
    ):
        if type(expected) in (float, np.float64):
            expected = float(f"{expected:.14g}")
        rows.append(
            dict(
                row=len(rows) + 1,
                group=group,
                question=question,
                calculator=slug,
                inputs=inputs,
                field=field,
                unit=unit,
                expected=expected,
                evidence="status"
                if isinstance(expected, str)
                else "published_pair"
                if decimals is not None
                else "derived",
                data=data.split(),
                selection=selection,
                sources=methods.split(),
                sample_count=n,
                decimals=decimals,
            )
        )

    food(cache, add)
    diets(survey(cache, "DEMO_J", "DR1TOT_J", "DR2TOT_J"), add)
    supplements(survey(cache, "DEMO_J", "DR1TOT_J", "DS1TOT_J", "BMX_J"), add)
    body(survey(cache, "DEMO_J", "BMX_J"), add)
    exercise(survey(cache, "DEMO_J", "PAQ_J", "BMX_J"), add)
    clocks(survey(cache, "SLQ_J"), add)
    tracked(cache, add)
    labs(cache, add)
    if len(rows) != 500 or len(set(r["question"] for r in rows)) != 500:
        raise ValueError("Question count or duplicates")
    return (json.dumps(rows, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    options = parser.parse_args()
    payload = build(options.cache)
    if options.write:
        DEST.write_bytes(payload)
    elif payload != DEST.read_bytes():
        raise ValueError("Rebuilt questions differ")
    print("500 cases", hashlib.sha256(payload).hexdigest())
