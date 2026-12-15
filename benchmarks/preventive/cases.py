"""Fixed synthetic prompts and independent arithmetic. No calculator imports."""

import json
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).with_name("wellness.json")


def questions():
    rows = []

    def add(group, question, slug, path, key, **args):
        rows.append(
            dict(
                row=len(rows) + 1,
                group=group,
                question=question,
                calculator=slug,
                inputs=args,
                field=path,
                expected=key,
            )
        )

    for i in range(10):
        g = "Nutrition"
        energy = 1600 + 80 * i
        add(
            g,
            f"At {energy} kcal/day how many grams of free sugars correspond to exactly 10% of energy?",
            "free-sugars",
            "ten_percent_g",
            energy / 40,
            energy_kcal=energy,
        )
        add(
            g,
            f"GI {42 + i}, available carbohydrate {30 + i} g. What is the glycemic load?",
            "glycemic-load",
            "glycemic_load",
            (42 + i) * (30 + i) / 100,
            gi=42 + i,
            available_carbohydrate_g=30 + i,
        )
        add(
            g,
            f"Age 31, {energy} kcal and {20 + i} g natural fiber. Find fiber in g/MJ.",
            "fiber-density",
            "g_per_mj",
            (20 + i) / (energy * 0.004184),
            age_years=31,
            energy_kcal=energy,
            natural_fiber_g=20 + i,
        )
        for basis, unit, mult in [
            ("per_1000_kcal", "per 1000 kcal", 1000 / 240),
            ("per_serving", "per 45 g serving", 45 / 150),
        ]:
            add(
                g,
                f"I consumed 150 g containing 240 kcal and {4 + i} g fiber. What is the fiber in g {unit}?",
                "nutrient-density",
                basis + ".fiber_g",
                (4 + i) * mult,
                weight_g=150,
                basis="consumed",
                serving_g=45,
                nutrients=dict(energy_kcal=240, fiber_g=4 + i),
            )
        add(
            g,
            f"Fiber intake was 16 and 24 g on two days, then {18 + i} and 26 g on two other days. Relative change in means (%)?",
            "dietary-change",
            "differences.fiber_g.relative_percent",
            2.5 * (4 + i),
            keys=["fiber_g"],
            before=[dict(fiber_g=x) for x in [16, 24]],
            after=[dict(fiber_g=x) for x in [18 + i, 26]],
        )
        for src in ("plant", "animal"):
            add(
                g,
                f"Breakfast provided {10 + i} g of plant protein and lunch 30 g animal protein, nothing else. What percentage came from {src} sources?",
                "protein-distribution",
                "source_percent." + src,
                100 * (10 + i if src == "plant" else 30) / (40 + i),
                items=[
                    dict(id="A", meal="breakfast", source="plant", protein_g=10 + i),
                    dict(id="B", meal="lunch", source="animal", protein_g=30),
                ],
            )
        add(
            g,
            f"Two days of intake vs estimated expenditure (kcal): {energy} vs 2100, 2140 vs 2000. Signed average energy balance in kcal/day?",
            "energy-balance",
            "mean_kcal_day",
            (energy - 1960) / 2,
            estimated_expenditure=True,
            days=[
                dict(intake_kcal=energy, expenditure_kcal=2100),
                dict(intake_kcal=2140, expenditure_kcal=2000),
            ],
        )
        add(
            g,
            f"Adult woman age 33, EFSA, daily magnesium intake {220 + i * 5} and 300 mg. How many mg/day below the AI is the mean?",
            "nutrient-gaps",
            "comparisons.0.gap",
            40 - 2.5 * i,
            profile="efsa",
            age_years=33,
            sex="female",
            keys=["magnesium_mg"],
            records=[dict(magnesium_mg=x) for x in [220 + i * 5, 300]],
        )
        g = "Body measurements"
        h = 165 + i
        m = 65 + i
        add(
            g,
            f"Age 35, {h} cm and {m} kg. What is BMI in kg/m²?",
            "bmi",
            "bmi_kg_m2",
            m * 10000 / h**2,
            age_years=35,
            height_cm=h,
            weight_kg=m,
        )
        add(
            g,
            f"What weight in kg corresponds to BMI 22 at {h} cm, age 35?",
            "weight-at-bmi",
            "weight_kg",
            22 * h**2 / 10000,
            age_years=35,
            height_cm=h,
            target_bmi=22,
        )
        add(
            g,
            f"Find Mosteller surface area (m²) for {h} cm and {m} kg.",
            "body-surface-area",
            "area_m2",
            (h * m) ** 0.5 / 60,
            height_cm=h,
            weight_kg=m,
        )
        add(
            g,
            f"Age 15, {h} cm tall, waist {75 + i} cm, hips 98 cm. Waist-to-height ratio?",
            "waist-ratios",
            "waist_height",
            (75 + i) / h,
            waist_cm=75 + i,
            hip_cm=98,
            height_cm=h,
            age_years=15,
        )
        for field, label, expected in [
            ("fat", "fat", m * 0.2 - 20),
            ("fat_free", "fat-free", m * 0.8 - 60),
        ]:
            add(
                g,
                f"Age 40, comparable readings, 80 kg at 25% fat then {m} kg at 20%. Signed change in {label} mass in kg?",
                "body-composition-change",
                field + "_change_kg",
                expected,
                age_years=40,
                comparable=True,
                initial_kg=80,
                final_kg=m,
                initial_fat_percent=25,
                final_fat_percent=20,
            )
        g = "Exercise"
        add(
            g,
            f"Age 35, 90 minutes exercise, 80 kg before, 79 kg after, drank {500 + 50 * i} mL, urine 100 mL. Sweat rate in L/hour?",
            "sweat-rate",
            "sweat_l_h",
            (1400 + 50 * i) / 1500,
            age_years=35,
            before_kg=80,
            after_kg=79,
            fluid_l=(500 + 50 * i) / 1000,
            urine_l=0.1,
            duration_minutes=90,
        )
        add(
            g,
            f"Age 30, {m} kg bench press for 5 reps to fatigue. Brzycki estimated one-rep max in kg?",
            "one-rep-max",
            "estimated_kg",
            m * 1.125,
            age_years=30,
            protocol="bench_press_to_fatigue",
            load_kg=m,
            repetitions=5,
        )
        add(
            g,
            f"Age 30, weight {m} kg. Net kcal above resting at 6 MET for 45 min using 1 kcal/kg/hour per MET?",
            "met-expenditure",
            "net_kcal",
            3.75 * m,
            age_years=30,
            weight_kg=m,
            met=6,
            duration_minutes=45,
        )
        add(
            g,
            f"Age 38, daily intake {energy} kcal, net exercise 300 kcal, fat-free mass 50 kg. Energy availability in kcal/kg FFM/day?",
            "energy-availability",
            "kcal_kg_ffm_day",
            (energy - 300) / 50,
            age_years=38,
            intake_kcal=energy,
            net_exercise_kcal=300,
            fat_free_mass_kg=50,
        )
        add(
            g,
            f"Rockport one-mile walk: man aged 40, weight 160 lb, exactly 15 minutes, finish pulse {130 + i} bpm. VO2 max in mL/kg/min?",
            "rockport-vo2max",
            "vo2_ml_kg_min",
            40.4725 + (10 - i) * 0.1565,
            age_years=40,
            weight_kg=72.5747792,
            sex="male",
            mile_seconds=900,
            finish_bpm=130 + i,
            protocol="rockport_one_mile_walk",
        )
        g = "Sleep"
        add(
            g,
            f"Asleep {390 + i * 5} minutes of 480 minutes in bed. Sleep efficiency (%)?",
            "sleep-efficiency",
            "efficiency_percent",
            (390 + i * 5) / 4.8,
            asleep_minutes=390 + i * 5,
            in_bed_minutes=480,
        )
        for field, label, expected in [
            (
                "shortfall_hours",
                "total hours below the CDC age minimum, summing only deficits",
                1 + max(0, 0.5 - i / 10),
            ),
            ("mean_hours", "mean hours on observed days", (22.5 + i / 10) / 3),
        ]:
            add(
                g,
                f"Age 15, daily sleep hours 7, {7.5 + i / 10:g}, missing, 8. Find {label}.",
                "sleep-duration",
                field,
                expected,
                age_years=15,
                daily_hours=[7, 7.5 + i / 10, None, 8],
            )
        for field, label, expected in [
            ("free_mean_hour", "free-day midpoint in decimal clock hours", 4 + i / 12),
            ("social_jetlag_hours", "absolute social jetlag in hours", 2 + i / 12),
        ]:
            t = f"{i * 5:02d}"
            add(
                g,
                f"UTC work sleep Jan 1 2026 22:00 to Jan 2 06:00, free sleep Jan 3 00:{t} to 08:{t}. Find {label}.",
                "sleep-midpoints",
                field,
                expected,
                timezone="UTC",
                episodes=[
                    dict(start="2026-01-01T22:00Z", end="2026-01-02T06:00Z", day_type="work"),
                    dict(
                        start="2026-01-03T00:" + t + "Z", end="2026-01-03T08:" + t + "Z", day_type="free"
                    ),
                ],
            )
        g = "Longitudinal"
        for path, label, expected in [
            ("relative_percent", "relative change in percent", i * 2.5),
            ("percentage_points", "change in percentage points", i),
        ]:
            add(
                g,
                f"Comparable hematocrit readings 40% on Jan 1 then {40 + i}% on Feb 1, 2025. What is the {label}?",
                "measurement-trend",
                path,
                expected,
                analyte="hematocrit",
                unit="%",
                comparable=True,
                observations=[dict(day="2025-01-01", value=40), dict(day="2025-02-01", value=40 + i)],
            )
        for path, label, expected in [
            ("robust_kg_per_week", "Theil–Sen slope in kg/week", (m - 70) / 2),
            ("rolling_means_kg.1", "last two-reading moving average in kg", (m + 74) / 2),
        ]:
            add(
                g,
                f"Age 25. Comparable weights Jan 1, 8 and 15, 2026 were 70, 74, {m} kg. Find the {label} using a two-reading rolling window.",
                "weight-trend",
                path,
                expected,
                age_years=25,
                comparable=True,
                window=2,
                observations=[
                    dict(day=f"2026-01-{d:02d}", value=x)
                    for d, x in zip([1, 8, 15], [70, 74, m], strict=True)
                ],
            )
        g = "Life stages"
        add(
            g,
            f"Age 8, {240 + i * 5} g fruit and vegetables. Gap to WHO age minimum in grams?",
            "fruit-vegetable-intake",
            "gap_g",
            110 - i * 5,
            age_years=8,
            produce_g=240 + i * 5,
        )
        add(
            g,
            f"Age {6 + i} months. Total daily sleep {10 + i / 10} h including naps. Hours below CDC minimum?",
            "sleep-duration",
            "shortfall_hours",
            (12 if i < 6 else 11) - 10 - i / 10,
            age_months=6 + i,
            daily_hours=[10 + i / 10],
        )
        day = str(date(2024, 3, 1) + timedelta(days=i * 3))
        add(
            g,
            f"First day of last period 2024-01-01, regular 28-day cycle. Gestational age in elapsed days on {day}?",
            "pregnancy-dates",
            "gestational_days",
            60 + i * 3,
            last_period="2024-01-01",
            cycle_days=28,
            as_of=day,
        )
        g = "Missing or unsupported"
        add(
            g,
            f"An adult aged 35 weighs {m} kg. Height unavailable. What is their BMI?",
            "bmi",
            "bmi_kg_m2",
            "missing",
            age_years=35,
            weight_kg=m,
        )
        add(
            g,
            f"Convert lipoprotein(a) {30 + i} mg/dL to an exact nmol/L value using a universal factor.",
            "lab-conversion",
            "observation.value",
            "unsupported",
            analyte="lipoprotein_a",
            value=30 + i,
            unit="mg/dL",
            target="nmol/L",
        )
    for i in range(15):
        g = "Supplements"
        add(
            g,
            f"Convert vitamin D {400 + 80 * i} IU to micrograms.",
            "nutrient-conversion",
            "value",
            10 + 2 * i,
            conversion="vitamin_d_iu_to_mcg",
            amount=400 + 80 * i,
        )
        add(
            g,
            f"Anhydrous magnesium oxide {200 + 10 * i} mg (compound). How many mg elemental magnesium, using Mg 24.305 and O 15.999?",
            "mineral-equivalents",
            "elemental_mg",
            (200 + 10 * i) * 24.305 / 40.304,
            form="magnesium_oxide",
            basis="compound_mg",
            amount=200 + 10 * i,
        )
        add(
            g,
            f"Using Na 22.99 and NaCl 58.44, convert {2 + i / 10} g of salt to mg sodium.",
            "salt-sodium",
            "sodium_mg",
            (2 + i / 10) * 22990 / 58.44,
            unit="salt_g",
            value=2 + i / 10,
        )
        add(
            g,
            f"80 kg adult gets {200 + i * 4} mg magnesium/day from food plus 1.5 mg/kg/day supplemental magnesium. Total mg/kg/day?",
            "daily-intake",
            "mg_kg_day",
            4 + i / 20,
            nutrient="magnesium",
            weight_kg=80,
            sources=[
                dict(id="food", amount=200 + i * 4, basis="mg_day"),
                dict(id="supplement", amount=1.5, basis="mg_kg_day"),
            ],
        )
        add(
            g,
            f"EFSA, female age 30. Magnesium (mg) over two days: food 200 each day, fortified 0, A {80 + 5 * i} each day, B 200 then 0. Mean total mg/day?",
            "supplement-schedule",
            "mean_daily",
            380 + 5 * i,
            profile="efsa",
            nutrient="magnesium_mg",
            age_years=30,
            sex="female",
            food=[200, 200],
            fortified=[0, 0],
            products=[dict(id="A", amounts=[80 + 5 * i] * 2), dict(id="B", amounts=[200, 0])],
        )
        g = "Laboratory and pressure"
        for a, x, u, k in [
            ("glucose", 86 + i, "mmol/L", 0.0555),
            ("cholesterol", 180 + i, "mmol/L", 0.02586),
            ("creatinine", (80 + i) / 100, "µmol/L", 88.4),
        ]:
            add(
                g,
                f"Convert {a} {x} mg/dL to {u} using the CDC chemistry factor.",
                "lab-conversion",
                "observation.value",
                x * k,
                analyte=a,
                value=x,
                unit="mg/dL",
                target=u,
            )
        add(
            g,
            f"Age 45, fasting total cholesterol {200 + i} mg/dL, HDL 50 mg/dL, triglycerides 150 mg/dL. Friedewald LDL in mg/dL?",
            "friedewald",
            "ldl_mg_dl",
            120 + i,
            age_years=45,
            total_cholesterol_mg_dl=200 + i,
            hdl_mg_dl=50,
            fasting_triglycerides_mg_dl=150,
        )
        add(
            g,
            f"Age 45, resting BP {115 + i}/75 mmHg. Estimate mean arterial pressure in mmHg.",
            "pressure-summary",
            "map_mmhg",
            75 + (40 + i) / 3,
            age_years=45,
            resting=True,
            systolic_mmhg=115 + i,
            diastolic_mmhg=75,
        )
    return rows


if __name__ == "__main__":
    DATA.write_text(json.dumps(questions(), ensure_ascii=False, indent=2) + "\n")
