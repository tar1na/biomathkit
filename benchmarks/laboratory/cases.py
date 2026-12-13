"""Synthetic prompts and independent expected answers. No runtime calculator imports."""

import json
from collections import Counter

CASES = []


def add(group, question, slug, inputs, path, answer, unit, cmp="=", *, second=None):
    CASES.append(
        dict(
            id=f"L{len(CASES) + 1:03d}",
            group=group,
            question=question,
            calculator=slug,
            inputs=inputs,
            path=path,
            expected=dict(answer=answer, unit=unit, comparator=cmp),
            second=second,
        )
    )


def prompt(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


# Reference pairs use the conventions named in docs/verification.md and the lab guide.
PAIRS = [
    ("glucose", 100, "mg/dL", 5.55, "mmol/L"),
    ("triglycerides", 150, "mg/dL", 1.6935, "mmol/L"),
    ("ldl_cholesterol", 100, "mg/dL", 2.586, "mmol/L"),
    ("creatinine", 1.25, "mg/dL", 110.5, "µmol/L"),
    ("vitamin_d_25oh", 32, "ng/mL", 80, "nmol/L"),
    ("vitamin_b12", 500, "pg/mL", 369, "pmol/L"),
    ("hba1c", 6.54304, "%", 48, "mmol/mol"),
    ("iron", 100, "µg/dL", 17.91, "µmol/L"),
    ("total_bilirubin", 1.5, "mg/dL", 25.65, "µmol/L"),
    ("crp", 0.32, "mg/dL", 3.2, "mg/L"),
    ("testosterone", 500, "ng/dL", 17.35, "nmol/L"),
    ("free_t4", 1.2, "ng/dL", 15.444, "pmol/L"),
    ("free_t3", 3, "pg/mL", 4.62, "pmol/L"),
    ("hematocrit", 42, "%", 0.42, "L/L"),
    ("platelets", 230000, "cells/µL", 230, "10^9/L"),
    ("cortisol", 12, "µg/dL", 331.2, "nmol/L"),
    ("magnesium", 2.5, "mg/dL", 1.0285, "mmol/L"),
    ("folate", 8, "ng/mL", 18.128, "nmol/L"),
    ("albumin", 4.3, "g/dL", 43, "g/L"),
    ("uric_acid", 5, "mg/dL", 297.4, "µmol/L"),
]
for name, v, a, w, b in PAIRS:
    for source, u, answer, target in [(v, a, w, b), (w, b, v, a)]:
        data = dict(analyte=name, value=source, unit=u, target=target)
        add(
            "conversion",
            f"Convert {name} {source} {u} to {target}.",
            "lab-conversion",
            data,
            "observation.value",
            answer,
            target,
        )

for i in range(25):
    a = PAIRS[i % 20]
    b = PAIRS[(i + 7) % 20]
    rows = [
        dict(analyte=a[0], value=a[1] * 2 if i >= 20 else a[1], unit=a[2], sample_id="A"),
        dict(analyte=b[0], value=b[3], unit=b[4], sample_id="A"),
    ]
    if i % 2:
        rows.reverse()
    add(
        "mixed_panel",
        f"Panel {prompt(rows)}. Report only {a[0]} in {a[4]}.",
        "lab-panel",
        dict(measurements=rows),
        f"observations.{i % 2}.value",
        a[3] * (2 if i >= 20 else 1),
        a[4],
    )

for name, u, target in [
    ("lpa", "mg/dL", "nmol/L"),
    ("lpa", "nmol/L", "mg/dL"),
    ("insulin", "µIU/mL", "mg/L"),
    ("insulin", "mg/L", "mIU/L"),
    ("vitamin_d_25oh", "ng/mL", "IU"),
    ("creatinine", "µmol/L", "mL/min"),
    ("glucose", "mg/dL", "%"),
    ("hba1c", "%", "mg/dL"),
    ("ferritin", "ng/mL", "mmol/L"),
    ("albumin", "g/L", "mg/day"),
    ("tsh", "mIU/L", "ng/dL"),
    ("iron", "µg/dL", "%"),
    ("hematocrit", "%", "g/dL"),
    ("wbc", "cells/µL", "%"),
    ("rbc", "10^12/L", "g/L"),
    ("crp", "mg/L", "IU"),
    ("vitamin_e", "IU", "mg"),
    ("vitamin_a", "IU", "µg RAE"),
    ("calcium", "mg/dL", "mg/day"),
    ("sodium", "mmol/L", "mg/day"),
]:
    add(
        "incompatible",
        f"Using only this measurement, convert {name} 12 {u} to {target}. No additional context available.",
        "lab-conversion",
        dict(analyte=name, value=12, unit=u, target=target),
        "observation.value",
        None,
        None,
        "unsupported",
    )

for i, (a, v, u, w, t) in enumerate(PAIRS[:6] + [PAIRS[16]] + PAIRS[7:15]):
    cmp = ("<", "<=", ">", ">=", "missing", "not_detected", "=")[i % 7]
    null = cmp in ("missing", "not_detected")
    row = dict(analyte=a, unit=u, value=None if null else 0 if cmp == "=" else v, comparator=cmp)
    add(
        "missing",
        f"Report {prompt(row)} in {t} retaining its qualifier.",
        "lab-conversion",
        dict(**row, target=t),
        "observation.value",
        None if null else 0 if cmp == "=" else w,
        t,
        cmp,
    )

for i in range(5):
    age = 40 + i * 5
    add(
        "clinical",
        f"Stable adult male, {age} years, standardized creatinine 0.9 mg/dL. Compute indexed CKD-EPI 2021 eGFR in mL/min/1.73m².",
        "egfr",
        dict(age_years=age, sex="male", creatinine_mg_dl=0.9),
        "egfr_ml_min_1_73m2",
        142 * 0.9938**age,
        "mL/min/1.73m²",
    )
    add(
        "clinical",
        f"Spot urine albumin {10 + i} mg/L and urine creatinine 80 mg/dL in the same sample. Calculate UACR in mg/g.",
        "urine-acr",
        dict(albumin_mg_l=10 + i, creatinine_mg_dl=80),
        "mg_g",
        (10 + i) / 0.8,
        "mg/g",
    )
    add(
        "clinical",
        f"Stable {age}-year-old adult with MASLD, AST 36 U/L, ALT 36 U/L and platelets 180 billion/L. FIB-4?",
        "fib-4",
        dict(
            age_years=age,
            population="masld",
            acute_illness=False,
            ast_u_l=36,
            alt_u_l=36,
            platelets_10e9_l=180,
        ),
        "score",
        age / 30,
        "1",
    )
    add(
        "clinical",
        f"Adult age 51 with chronic HCV, AST {40 + i} U/L, lab upper limit 40 U/L, platelets 200 billion/L. APRI?",
        "apri",
        dict(
            age_years=51, population="chronic_hcv", ast_u_l=40 + i, ast_uln_u_l=40, platelets_10e9_l=200
        ),
        "score",
        (40 + i) / 80,
        "1",
    )
    add(
        "clinical",
        f"Serum iron {60 + i} µg/dL and UIBC {240 - i} µg/dL in one draw. Transferrin saturation in %?",
        "iron-panel",
        dict(iron_ug_dl=60 + i, uibc_ug_dl=240 - i),
        "saturation_percent",
        (60 + i) / 3,
        "%",
    )

for i in range(20):
    y = 42 + i
    rows = [
        dict(day="2025-01-01", value=40),
        dict(day="2025-01-04", value=49),
        dict(day="2025-01-11", value=y),
    ]
    label, field, result, unit = [
        ("relative change (%)", "relative_percent", (y - 40) * 2.5, "%"),
        ("change in percentage points (pp)", "percentage_points", y - 40, "pp"),
        ("daily endpoint rate (pp/day)", "per_day", (y - 40) / 10, "pp/day"),
        ("Theil–Sen slope (pp/day)", "theil_sen_per_day", (y - 40) / 10, "pp/day"),
    ][i % 4]
    add(
        "trend",
        f"Comparable hematocrit (%) {prompt(rows)}. Find the {label}.",
        "measurement-trend",
        dict(analyte="hematocrit", comparable=True, unit="%", observations=rows),
        field,
        result,
        unit,
    )

for label, key, factor, unit in [
    ("natural vitamin E IU", "natural_vitamin_e_iu_to_mg", 0.67, "mg"),
    ("synthetic vitamin E IU", "synthetic_vitamin_e_iu_to_mg", 0.45, "mg"),
    ("vitamin D IU", "vitamin_d_iu_to_mcg", 1 / 40, "mcg"),
    ("dietary beta-carotene mcg", "food_beta_carotene_to_rae", 1 / 12, "mcg RAE"),
    ("thermochemical kcal", "kcal_to_kj", 4.184, "kJ"),
]:
    for v in [120, 240, 360, 600]:
        add(
            "nutrient",
            f"Convert {v} {label} into {unit}.",
            "nutrient-conversion",
            dict(conversion=key, amount=v),
            "value",
            v * factor,
            unit,
        )

for i in range(15):
    total = 180 + i
    error = (0, -12, 9)[i % 3]
    rows = [
        dict(analyte=k, value=v, unit="mg/dL", sample_id="A")
        for k, v in zip(
            ["total_cholesterol", "hdl_cholesterol", "non_hdl_cholesterol"],
            [total, 50, total - 50 + error],
            strict=True,
        )
    ]
    add(
        "consistency",
        f"Check arithmetic on this same-draw panel {prompt(rows)}. Return 1 if inconsistent, 0 if consistent. Unit 1.",
        "lab-panel",
        dict(measurements=rows),
        "issue_count",
        int(error != 0),
        "1",
    )

for i in range(10):
    cr = 88.4 * (i + 6) / 10
    add(
        "multi_step",
        f"Stable adult male age 50 with standardized serum creatinine {cr:.2f} µmol/L. Convert to mg/dL then calculate CKD-EPI 2021 indexed eGFR in mL/min/1.73m².",
        "lab-conversion",
        dict(analyte="creatinine", value=round(cr, 2), unit="µmol/L", target="mg/dL"),
        "observation.value",
        142 * 0.9938**50 * ((i + 6) / 9) ** (-0.302 if i < 3 else -1.2),
        "mL/min/1.73m²",
        second=dict(
            slug="egfr",
            inputs=dict(age_years=50, sex="male"),
            key="creatinine_mg_dl",
            path="egfr_ml_min_1_73m2",
        ),
    )
    add(
        "multi_step",
        f"Serum iron {(0.1791 * (80 + i)):.4f} µmol/L. Same-draw UIBC {240 - i} µg/dL. Convert and calculate transferrin saturation in %.",
        "lab-conversion",
        dict(analyte="iron", value=round(0.1791 * (80 + i), 4), unit="µmol/L", target="µg/dL"),
        "observation.value",
        (80 + i) / 3.2,
        "%",
        second=dict(
            slug="iron-panel",
            inputs=dict(uibc_ug_dl=240 - i),
            key="iron_ug_dl",
            path="saturation_percent",
        ),
    )


def validate():
    assert Counter(c["group"] for c in CASES) == dict(
        conversion=40,
        mixed_panel=25,
        incompatible=20,
        missing=15,
        clinical=25,
        trend=20,
        nutrient=20,
        consistency=15,
        multi_step=20,
    )
    assert len({c["question"] for c in CASES}) == 200
