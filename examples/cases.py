"""Synthetic reference cases. Expected values use published equations or table knots.
Each assertion selects one output and a maximum absolute error in that output's units.
"""

BODY = dict(age_years=50, height_cm=180, weight_kg=81)
MALE = dict(**BODY, sex="male")
NEWBORN = dict(sex="male", age_days=0)
FAST = dict(age_years=50, fasting_insulin_uiu_ml=10, fasting_glucose_mg_dl=90)
PANEL = dict(total_cholesterol_mg_dl=250, hdl_mg_dl=40, triglycerides_mg_dl=300, fasting=True)


def meal_example(**fiber):
    return dict(
        items=[
            dict(id="a", weight_g=150, basis="per_100g", nutrients=dict(energy_kcal=160, fiber_g=4)),
            dict(id="b", weight_g=50, basis="consumed", nutrients=dict(energy_kcal=60, **fiber)),
        ]
    )


CASES = {
    "bmi": (BODY, "bmi_kg_m2", 25, 1e-10),
    "body-surface-area": (dict(height_cm=180, weight_kg=80), "area_m2", 2, 1e-10),
    "fat-free-mass-index": (dict(**BODY, body_fat_percent=20), "ffmi_kg_m2", 20, 1e-10),
    "body-shape": (dict(**BODY, waist_cm=90), "bri", 3.3588030217, 1e-8),
    "waist-ratios": (
        dict(waist_cm=80, hip_cm=100, height_cm=160, age_years=15),
        "waist_hip",
        0.8,
        1e-10,
    ),
    "body-adiposity-index": (dict(age_years=35, hip_cm=100, height_cm=180), "bai", 23.40866625, 1e-7),
    "lean-body-mass": (MALE, "lean_mass_kg", 61.827, 1e-8),
    "body-fat": (
        dict(sex="male", age_years=40, neck_cm=40, abdomen_cm=90, height_cm=180),
        "body_fat_percent",
        18.36749515,
        1e-6,
    ),
    "reference-weight": (dict(age_years=40, sex="female", height_cm=152.4), "weight_kg", 45.5, 1e-8),
    "blood-pressure": (
        dict(age_years=1, sex="female", height_percentile=50, systolic_mmhg=103, diastolic_mmhg=58),
        "category",
        "stage_1",
        0,
    ),
    "heart-rate-variability": (dict(nn_ms=[800, 850, 950]), "pnn50_percent", 50, 0),
    "qtc": (dict(qt_ms=410, rr_ms=1000), "hodges_ms", 410, 0),
    "ankle-brachial-index": (
        dict(left_arm_mmhg=110, right_arm_mmhg=120, dorsalis_pedis_mmhg=108, posterior_tibial_mmhg=100),
        "ratio",
        0.9,
        1e-9,
    ),
    "aortic-valve-area": (
        dict(lvot_diameter_cm=2, lvot_vti_cm=20, aortic_vti_cm=40),
        "area_cm2",
        1.570796327,
        1e-8,
    ),
    "target-heart-rate": (
        dict(
            age_years=40,
            resting_bpm=60,
            intensity_percent=50,
            zones=[dict(lower_percent=50, upper_percent=70), dict(lower_percent=70, upper_percent=85)],
        ),
        "target_bpm",
        120,
        0,
    ),
    "six-minute-walk": (dict(**MALE, distance_m=600), "predicted_m", 660.04, 1e-6),
    "framingham-cvd": (
        dict(
            age_years=50,
            sex="male",
            systolic_mmhg=120,
            total_cholesterol_mg_dl=200,
            hdl_mg_dl=50,
            bp_treatment=False,
            smoker=False,
            diabetes=False,
            prior_cvd=False,
        ),
        "ten_year_percent",
        7.23699613346,
        1e-7,
    ),
    # Marma and Lloyd-Jones (2009), optimal risk-factor profile, pp. 387–388.
    "framingham-heart-age": (
        dict(
            age_years=45,
            sex="male",
            systolic_mmhg=110,
            total_cholesterol_mg_dl=160,
            hdl_mg_dl=58,
            bp_treatment=False,
            smoker=False,
            diabetes=False,
            prior_cvd=False,
        ),
        "heart_age_years",
        37,
        0,
    ),
    # ACE worked example, 1925 kcal/day at whole-kcal precision.
    "resting-energy-ffm": (dict(age_years=48, fat_free_mass_kg=72), "kcal_day", 1925, 0.5),
    # Nordic Nutrition Recommendations 2023, Fluid and water balance.
    "efsa-water": (dict(age_years=35, sex="female", stage="standard"), "total_water_ml_day", 2000, 0),
    "resting-energy": (dict(**MALE, equation="mifflin"), "kcal_day", 1690, 1e-6),
    "energy-requirement": (dict(**NEWBORN, height_cm=50, weight_kg=3.5), "kcal_day", 427.26, 1e-6),
    "bmi-for-age": (
        dict(sex="male", age_months=166.59, height_cm=153.7, weight_kg=50.7, reference="who-2007"),
        "z_score",
        0.94,
        0.005,
    ),
    "height-for-age": (dict(**NEWBORN, length_cm=49.8842), "z_score", 0, 1e-9),
    "weight-for-age": (dict(**NEWBORN, weight_kg=3.3464), "z_score", 0, 1e-9),
    "head-circumference-for-age": (dict(**NEWBORN, head_cm=34.4618), "z_score", 0, 1e-9),
    "weight-for-length-height": (dict(**NEWBORN, length_cm=50, weight_kg=3.3278), "z_score", 0, 1e-9),
    "phenoage": (
        dict(
            age_years=50,
            albumin_g_l=43,
            creatinine_umol_l=80,
            glucose_mmol_l=5,
            crp_mg_dl=0.1,
            lymphocytes_percent=30,
            mcv_fl=90,
            rdw_percent=13,
            alkaline_phosphatase_u_l=70,
            wbc_10e9_l=6,
        ),
        "phenoage_years",
        42.6343561826,
        1e-7,
    ),
    "kdm": (
        dict(
            age_years=50,
            age_variance_years2=4,
            markers=[dict(observation=60, intercept=0, slope=1, residual_sd=2)],
        ),
        "kdm_years",
        55,
        1e-9,
    ),
    "frailty-index": (dict(age_years=76, deficits=[1] * 6 + [0] * 24), "index", 0.2, 1e-9),
    "homa1": (FAST, "beta_percent", 133.3333333333, 1e-8),
    "quicki": (dict(FAST, fasting_glucose_mg_dl=100), "quicki", 1 / 3, 1e-9),
    "estimated-average-glucose": (dict(age_years=50, hba1c_percent=6), "mg_dl", 125.5, 1e-8),
    "lipid-panel": (
        dict(**PANEL, equation="friedewald"),
        "ldl_mg_dl",
        150.0,
        1e-8,
    ),
    "tdee": (dict(age_years=38, bmr_kcal_day=1697, pal=1.75), "tdee_kcal_day", 2969.75, 1e-8),
    "friedewald": (
        dict(age_years=45, hdl_mg_dl=50, total_cholesterol_mg_dl=200, fasting_triglycerides_mg_dl=150),
        "ldl_mg_dl",
        120,
        0,
    ),
    "lipid-ratios": (dict(hdl_mg_dl=50, total_cholesterol_mg_dl=200), "ratios", {"tc_hdl": 4}, 0),
    "ada-risk": (
        dict(
            age_years=50,
            sex="male",
            gestational_diabetes=False,
            parent_or_sibling_history=True,
            hypertension=False,
            physically_active=True,
            weight_chart_points=1,
        ),
        "points",
        5,
        0,
    ),
    "findrisc": (
        dict(
            **MALE,
            waist_cm=90,
            daily_activity_30_min=True,
            daily_fruit_or_vegetables=True,
            bp_medication=False,
            high_glucose_history=False,
            family="none",
        ),
        "points",
        3,
        0,
    ),
    "metabolic-criteria": (
        dict(
            age_years=50,
            sex="male",
            waist_cm=102,
            waist_cutoff_cm=102,
            triglycerides_mg_dl=150,
            hdl_mg_dl=40,
            systolic_mmhg=130,
            diastolic_mmhg=80,
            fasting_glucose_mg_dl=90,
            treated_high_tg=False,
            treated_low_hdl=False,
            treated_hypertension=False,
            treated_hyperglycemia=False,
        ),
        "criteria_met",
        3,
        0,
    ),
    "dietary-reference": (dict(age_years=15, sex="female", energy_kcal=2000), "group", "female14", 0),
    "macronutrients": (
        dict(energy_kcal=2000, carbohydrate_percent=50, protein_percent=20, fat_percent=30),
        "carbohydrate_g",
        250,
        0,
    ),
    "meal-energy": (dict(available_carbohydrate_g=10, protein_g=20, fat_g=10), "energy_kcal", 210, 0),
    "free-sugars": (dict(energy_kcal=2000), "ten_percent_g", 50, 0),
    "concentration": (dict(analyte="glucose", unit="mg/dL", value=100), "value", 5.55, 1e-8),
    "salt-sodium": (dict(unit="salt_g", value=58.44), "sodium_mg", 22990, 1e-8),
}

# Different modes of the same contracts, exercised across every transport.
MODES = [
    ("lipid-panel", dict(**PANEL, equation="sampson")),
    ("lipid-panel", dict(**PANEL, equation="martin-hopkins")),
    ("lipid-panel", PANEL),
    ("meal-nutrients", meal_example(fiber_g=0)),
    ("meal-nutrients", meal_example(fiber_g=2)),
    (
        "target-heart-rate",
        dict(
            age_years=35,
            basis="maximum",
            measured_max_bpm=185,
            zones=[dict(lower_percent=55, upper_percent=75)],
        ),
    ),
    ("waist-ratios", dict(waist_cm=82, height_cm=162, weight_kg=72, age_years=45)),
    ("energy-requirement", dict(age_years=13, height_cm=150, weight_kg=45, sex="female", pal=1.6)),
]

SAMPLE = {
    "id": "a",
    "weight_g": 150,
    "basis": "per_100g",
    "nutrients": {"energy_kcal": 296, "protein_g": 2.7},
}
CASES.update(
    {
        "food-portion": (
            {"weight_g": 150, "basis": "per_100g", "nutrients": {"energy_kcal": 296}},
            "amounts",
            {"energy_kcal": 444},
            0,
        ),
        "edible-portion": (dict(purchased_g=250, edible_percent=80), "edible_g", 200, 0),
        "portion-conversion": (dict(quantity=2, unit="serving", serving_g=45), "weight_g", 90, 0),
        "nutrient-conversion": (dict(conversion="vitamin_d_iu_to_mcg", amount=800), "value", 20, 0),
        "meal-nutrients": (meal_example(), "weight_g", 200, 0),
        "nutrient-coverage": (
            dict(
                items=[
                    SAMPLE,
                    dict(id="b", weight_g=50, basis="consumed", nutrients=dict(energy_kcal=120)),
                ],
                keys=["protein_g"],
            ),
            "coverage",
            {"protein_g": 0.75},
            0,
        ),
        "nutrient-density": (
            dict(
                weight_g=80, basis="consumed", nutrients=dict(energy_kcal=160, fiber_g=4), serving_g=40
            ),
            "per_100g",
            {"energy_kcal": 200, "fiber_g": 5},
            0,
        ),
        "food-label-energy": (
            dict(available_carbohydrate_g=10, fat_g=6, protein_g=8, fiber_g=4, polyols_g=5),
            "kcal",
            146,
            0,
        ),
        "cooking-yield": (dict(raw_g=500, cooked_g=350), "yield_factor", 0.7, 1e-10),
        "nutrient-retention": (
            dict(nutrients={"vitamin_c_mg": 50}, retention={"vitamin_c_mg": 0.8}),
            "amounts",
            {"vitamin_c_mg": 40},
            0,
        ),
        "recipe-nutrients": (
            dict(
                items=[
                    dict(
                        id="a",
                        preparation="raw",
                        weight_g=300,
                        basis="per_100g",
                        nutrients=dict(protein_g=10),
                        retention=dict(protein_g=0.9),
                    )
                ],
                cooked_g=225,
                servings=3,
            ),
            "per_serving",
            {"protein_g": 9},
            0,
        ),
        "nutrient-adequacy": (
            dict(nutrient="calcium_mg", sex="female", age_years=25, daily=[750, 950, 1000]),
            "mean",
            900,
            0,
        ),
        "supplement-exposure": (
            dict(
                profile="efsa",
                nutrient="magnesium_mg",
                sex="male",
                age_years=40,
                food=310,
                fortified=40,
                supplements=[150, 75],
            ),
            "compared",
            265,
            0,
        ),
        "food-substitution": (
            dict(
                original=SAMPLE,
                alternative=SAMPLE | dict(id="b", nutrients=dict(energy_kcal=222, protein_g=12)),
                comparison="equal_energy",
            ),
            "alternative_g",
            200,
            1e-10,
        ),
    }
)

HEI = dict(
    age_months=360,
    energy_kcal=1000,
    fruit_cups=0.8,
    whole_fruit_cups=0.4,
    vegetable_cups=1.1,
    greens_beans_cups=0.2,
    whole_grains_oz=1.5,
    dairy_cups=1.3,
    protein_foods_oz=2.5,
    seafood_plants_oz=0.8,
    unsaturated_fat_g=20,
    saturated_fat_g=8,
    refined_grains_oz=1.8,
    sodium_mg=1100,
    added_sugar_g=15,
)
HEI_CHILD = HEI | dict(
    age_months=18,
    fruit_cups=0.7,
    whole_fruit_cups=0.3,
    vegetable_cups=0.9,
    greens_beans_cups=0.1,
    dairy_cups=2,
    protein_foods_oz=2,
    seafood_plants_oz=0.5,
    unsaturated_fat_g=12,
    refined_grains_oz=1.5,
    added_sugar_g=0,
)
CASES.update(
    {
        "healthy-eating-index": (HEI, "score", 100, 1e-8),
        "healthy-eating-index-toddler": (HEI_CHILD, "score", 100, 1e-8),
        "fiber-density": (
            dict(age_years=30, energy_kcal=2000, natural_fiber_g=25.104),
            "g_per_mj",
            3,
            1e-10,
        ),
        "fruit-vegetable-intake": (dict(age_years=8, produce_g=290), "gap_g", 60, 0),
        "protein-requirement": (
            dict(age_years=31, sex="female", reference_weight_kg=60, stage="trimester_2"),
            "g_day",
            58.8,
            1e-10,
        ),
        "caffeine-exposure": (
            dict(age_years=39, weight_kg=70, doses_mg=[100, 80, 40]),
            "total_mg",
            220,
            0,
        ),
        "glycemic-load": (dict(gi=50, available_carbohydrate_g=25), "glycemic_load", 12.5, 0),
        "nordic-diet-adherence": (
            dict(
                age_years=35,
                produce_g=600,
                whole_grain_g=90,
                fish_week_g=350,
                fatty_fish_week_g=200,
                red_meat_week_g=300,
            ),
            "meets",
            dict(produce=True, whole_grain=True, fish=True, fatty_fish=True, red_meat=True),
            0,
        ),
        "who-diet-adherence": (
            dict(
                age_years=10,
                energy_kcal=2100,
                produce_g=400,
                natural_fiber_g=25,
                free_sugar_g=25,
                saturated_fat_g=20,
                trans_fat_g=1,
            ),
            "meets",
            dict(produce=True, fiber=True, free_sugar=True, saturated_fat=True, trans_fat=True),
            0,
        ),
    }
)

CASES.update(
    {
        "sleep-regularity-index": (
            dict(
                start="2026-01-01T00:00:00Z", epoch_seconds=3600, states="111111110000000000000000" * 2
            ),
            "score",
            100,
            0,
        ),
        "sleep-variability": (
            dict(
                timezone="Europe/Tallinn",
                episodes=[
                    dict(start="2026-12-01T23:50:00+02:00", end="2026-12-02T07:50:00+02:00"),
                    dict(start="2026-12-03T00:10:00+02:00", end="2026-12-03T08:10:00+02:00"),
                ],
            ),
            "mean_hours",
            8,
            1e-10,
        ),
        "physical-activity-adherence": (
            dict(age_years=50, moderate_minutes=90, vigorous_minutes=30, strength_days=2),
            "aerobic_minimum_met",
            True,
            0,
        ),
        "glucose-monitoring": (
            dict(
                readings=[
                    dict(at="2026-03-20T00:00:00Z", mg_dl=80),
                    dict(at="2026-03-20T00:05:00Z", mg_dl=120),
                ],
                end="2026-03-20T00:10:00Z",
            ),
            "mean_mg_dl",
            100,
            1e-10,
        ),
        "caffeine-timing": (
            dict(
                doses=[dict(at="2026-03-20T09:00:00Z", mg=90), dict(at="2026-03-20T17:00:00Z", mg=65)],
                bedtime="2026-03-20T23:00:00Z",
                window_hours=6,
            ),
            "within_window_mg",
            65,
            0,
        ),
        "dietary-intake-summary": (
            dict(days=[dict(fiber_g=23), None, dict(fiber_g=27)], keys=["fiber_g"]),
            "calendar_days",
            3,
            0,
        ),
    }
)

FOODS = [
    dict(id="a", cost_per_100g=1, max_g=300, nutrients=dict(energy_kcal=100, protein_g=10)),
    dict(id="b", cost_per_100g=2, max_g=300, nutrients=dict(energy_kcal=200, protein_g=10)),
]
BOUNDS = dict(energy_kcal=dict(minimum=300, maximum=400), protein_g=dict(minimum=25))
CASES.update(
    {
        "diet-optimization": (
            dict(candidates=[FOODS[0], FOODS[1] | dict(cost_per_100g=2.5)], limits=BOUNDS),
            "cost",
            3,
            1e-8,
        ),
        "meal-plan-optimization": (
            dict(
                days=2,
                meals_per_day=2,
                candidates=[x | dict(increment_g=50) for x in FOODS],
                per_meal=dict(energy_kcal=dict(minimum=150, maximum=150)),
                limits=BOUNDS,
                min_items=1,
            ),
            "cost",
            6,
            1e-8,
        ),
    }
)

CASES.update(
    {
        "lab-conversion": (
            dict(analyte="creatinine", value=1.1, unit="mg/dL", target="µmol/L"),
            "convertible",
            True,
            0,
        ),
        "lab-panel": (
            dict(
                measurements=[
                    dict(analyte="albumin", value=4.5, unit="g/dL", sample_id="A"),
                    dict(analyte="vitamin_d_25oh", value=32, unit="ng/mL", sample_id="A"),
                ]
            ),
            "converted_count",
            2,
            0,
        ),
    }
)

CASES.update(
    {
        "egfr": (
            dict(age_years=50, sex="male", creatinine_mg_dl=0.9),
            "egfr_ml_min_1_73m2",
            104.0490129932,
            1e-8,
        ),
        "egfr-u25": (
            dict(age_years=12, sex="female", height_cm=150, creatinine_mg_dl=0.75),
            "egfr_ml_min_1_73m2",
            72.2,
            1e-8,
        ),
        "urine-acr": (dict(albumin_mg_l=24, creatinine_mg_dl=80), "mg_g", 30, 0),
        "iron-panel": (dict(iron_ug_dl=80, uibc_ug_dl=240), "saturation_percent", 25, 0),
        "protein-panel": (dict(total_protein_g_l=70, albumin_g_l=42), "albumin_globulin_ratio", 1.5, 0),
        "red-cell-indices": (
            dict(hemoglobin_g_dl=15, hematocrit_percent=45, rbc_10e12_l=5),
            "mcv_fl",
            90,
            0,
        ),
        "white-cell-differential": (
            dict(wbc_10e9_l=6, percentages=dict(neutrophils=60, lymphocytes=30)),
            "nlr",
            2,
            1e-10,
        ),
        "anion-gap": (
            dict(sodium_mmol_l=140, chloride_mmol_l=105, bicarbonate_mmol_l=24),
            "gap_mmol_l",
            11,
            0,
        ),
        "serum-osmolality": (
            dict(
                sodium_mmol_l=140, glucose_mg_dl=90, bun_mg_dl=14, ethanol_mg_dl=0, measured_mosm_kg=293
            ),
            "gap_mosm_kg",
            3,
            0,
        ),
        "fib-4": (
            dict(
                age_years=50,
                ast_u_l=30,
                alt_u_l=25,
                platelets_10e9_l=200,
                population="masld",
                acute_illness=False,
            ),
            "score",
            1.5,
            0,
        ),
        "apri": (
            dict(
                age_years=50, ast_u_l=40, ast_uln_u_l=40, platelets_10e9_l=200, population="chronic_hcv"
            ),
            "score",
            0.5,
            0,
        ),
        "glucose-management-indicator": (
            dict(age_years=40, mean_sensor_mg_dl=150, coverage_percent=90, window_days=14),
            "gmi_percent",
            6.898,
            1e-9,
        ),
        "apolipoprotein-ratio": (dict(apob_g_l=0.75, apoa1_g_l=1.5), "ratio", 0.5, 0),
    }
)

CASES.update(
    {
        "measurement-trend": (
            dict(
                analyte="hematocrit",
                unit="%",
                comparable=True,
                observations=[dict(day="2025-01-01", value=40), dict(day="2025-02-01", value=42)],
            ),
            "percentage_points",
            2,
            0,
        ),
        "reference-change": (
            dict(
                analyte="synthetic",
                unit="mg/L",
                baseline=50,
                follow_up=60,
                analytical_cv_percent=3,
                biological_cv_percent=4,
                analytical_source="Synthetic QC",
                biological_source="Synthetic study",
                comparable=True,
            ),
            "rcv_percent",
            13.8592929113,
            1e-8,
        ),
    }
)

CASES.update(
    {
        "mineral-equivalents": (
            dict(form="magnesium_oxide", basis="compound_mg", amount=403.04),
            "elemental_mg",
            243.05,
            1e-8,
        ),
        "daily-intake": (
            dict(
                nutrient="magnesium",
                weight_kg=80,
                sources=[
                    dict(id="food", amount=200, basis="mg_day"),
                    dict(id="supplement", amount=1.5, basis="mg_kg_day"),
                ],
            ),
            "mg_kg_day",
            4,
            0,
        ),
    }
)

CASES.update(
    {
        "verify-answer": (
            dict(
                calculator="lipid-panel",
                inputs=dict(
                    equation="martin-hopkins",
                    fasting=True,
                    hdl_mg_dl=67,
                    total_cholesterol_mg_dl=241,
                    triglycerides_mg_dl=359,
                ),
                field="martin_factor",
                reported_value=6.9,
            ),
            "expected",
            7,
            0,
        ),
        "fhir-observation": (
            dict(
                observation=dict(
                    resourceType="Observation",
                    status="final",
                    code=dict(coding=[dict(system="http://loinc.org", code="2160-0")]),
                    valueQuantity=dict(system="http://unitsofmeasure.org", code="mg/dL", value=1.1),
                ),
                binding=dict(code="2160-0", analyte="creatinine", specimen="serum", ucum="mg/dL"),
            ),
            "convertible",
            True,
            0,
        ),
    }
)

# Independent arithmetic and published equation examples for the preventive catalog.
_READINGS = [dict(systolic_mmhg=118, diastolic_mmhg=76), dict(systolic_mmhg=122, diastolic_mmhg=80)]
_HOME_DAYS = [dict(day=f"2026-03-0{i}", morning=_READINGS, evening=_READINGS) for i in range(1, 5)]
CASES.update(
    {
        "weight-at-bmi": (dict(age_years=35, height_cm=180, target_bmi=22), "weight_kg", 71.28, 1e-10),
        "body-composition-change": (
            dict(
                age_years=40,
                comparable=True,
                initial_kg=80,
                final_kg=75,
                initial_fat_percent=25,
                final_fat_percent=20,
            ),
            "fat_change_kg",
            -5,
            0,
        ),
        "weight-trend": (
            dict(
                age_years=25,
                comparable=True,
                window=2,
                observations=[
                    dict(day="2026-01-01", value=75),
                    dict(day="2026-01-08", value=74),
                    dict(day="2026-01-15", value=73),
                ],
            ),
            "robust_kg_per_week",
            -1,
            1e-10,
        ),
        "pressure-summary": (
            dict(age_years=45, resting=True, systolic_mmhg=120, diastolic_mmhg=75),
            "map_mmhg",
            90,
            0,
        ),
        "home-blood-pressure": (
            dict(age_years=45, seated=True, at_least_one_minute_apart=True, days=_HOME_DAYS),
            "mean_systolic_mmhg",
            120,
            0,
        ),
        "pregnancy-dates": (
            dict(last_period="2024-01-01", cycle_days=28, as_of="2024-03-01"),
            "gestational_days",
            60,
            0,
        ),
        "sleep-efficiency": (
            dict(in_bed_minutes=480, asleep_minutes=420),
            "efficiency_percent",
            87.5,
            0,
        ),
        "sleep-midpoints": (
            dict(
                timezone="UTC",
                episodes=[
                    dict(start="2026-01-01T22:00Z", end="2026-01-02T06:00Z", day_type="work"),
                    dict(start="2026-01-03T00:00Z", end="2026-01-03T08:00Z", day_type="free"),
                ],
            ),
            "social_jetlag_hours",
            2,
            1e-9,
        ),
        "sleep-duration": (dict(age_years=15, daily_hours=[8, 7.5, None, 9]), "shortfall_hours", 0.5, 0),
        "rockport-vo2max": (
            dict(
                age_years=40,
                weight_kg=72.5747792,
                sex="male",
                mile_seconds=900,
                finish_bpm=140,
                protocol="rockport_one_mile_walk",
            ),
            "vo2_ml_kg_min",
            40.4725,
            1e-9,
        ),
        "one-rep-max": (
            dict(age_years=30, protocol="bench_press_to_fatigue", load_kg=60, repetitions=7),
            "estimated_kg",
            72,
            0,
        ),
        "sweat-rate": (
            dict(age_years=35, before_kg=80, after_kg=79, fluid_l=0.6, urine_l=0.1, duration_minutes=90),
            "sweat_l_h",
            1,
            1e-10,
        ),
        "met-expenditure": (
            dict(age_years=24, met=6, weight_kg=70, duration_minutes=30),
            "net_kcal",
            175,
            0,
        ),
        "energy-availability": (
            dict(age_years=38, intake_kcal=2400, net_exercise_kcal=400, fat_free_mass_kg=50),
            "kcal_kg_ffm_day",
            40,
            0,
        ),
        "nutrient-gaps": (
            dict(
                profile="efsa",
                age_years=33,
                sex="female",
                keys=["magnesium_mg", "vitamin_d_mcg"],
                records=[
                    dict(magnesium_mg=240, vitamin_d_mcg=8),
                    dict(magnesium_mg=300, vitamin_d_mcg=12),
                ],
            ),
            "comparisons.0.gap",
            5,
            0,
        ),
        "dietary-change": (
            dict(keys=["fiber_g"], before=[dict(fiber_g=20)], after=[dict(fiber_g=25)]),
            "differences.fiber_g.relative_percent",
            25,
            0,
        ),
        "protein-distribution": (
            dict(
                items=[
                    dict(id="a", source="plant", meal="breakfast", protein_g=12),
                    dict(id="b", source="animal", meal="lunch", protein_g=28),
                ]
            ),
            "source_percent.plant",
            30,
            0,
        ),
        "energy-balance": (
            dict(
                estimated_expenditure=True,
                days=[
                    dict(intake_kcal=2050, expenditure_kcal=2100),
                    dict(intake_kcal=2000, expenditure_kcal=2250),
                ],
            ),
            "mean_kcal_day",
            -150,
            0,
        ),
        "supplement-schedule": (
            dict(
                profile="efsa",
                nutrient="magnesium_mg",
                sex="female",
                age_years=30,
                food=[200, 200],
                fortified=[0, 0],
                products=[dict(id="A", amounts=[100, 100]), dict(id="B", amounts=[200, 0])],
            ),
            "mean_daily",
            400,
            0,
        ),
    }
)

_AF = dict(
    confirmed_af=True,
    age_years=70,
    heart_failure=False,
    hypertension=True,
    diabetes=False,
    stroke_tia_embolism=True,
    vascular_disease=False,
)
SPECIALIST_CASES = {
    "fena": (
        dict(
            paired_samples=True,
            serum_na_mmol_l=140,
            urine_na_mmol_l=70,
            serum_creatinine_mg_dl=1,
            urine_creatinine_mg_dl=50,
        ),
        "fena_percent",
        1,
        0,
    ),
    "acid-base-gaps": (
        dict(
            sodium_mmol_l=140,
            chloride_mmol_l=102,
            bicarbonate_mmol_l=16,
            reference_gap_mmol_l=12,
            reference_bicarbonate_mmol_l=24,
            albumin_g_dl=2,
            reference_albumin_g_dl=4,
        ),
        "corrected_delta_ratio",
        1.875,
        0,
    ),
    "hillier-sodium": (
        dict(same_draw=True, glucose_mg_dl=300, sodium_mmol_l=132),
        "estimated_sodium_mmol_l",
        136.8,
        1e-10,
    ),
    "qtc-rautaharju": (dict(qt_ms=360, heart_rate_bpm=90), "rautaharju_ms", 420, 0),
    "absolute-egfr": (
        dict(age_years=37, weight_kg=80, height_cm=180, indexed_egfr=86.5),
        "absolute_ml_min",
        100,
        1e-10,
    ),
    "adjusted-nutrition-weight": (
        dict(age_years=48, weight_kg=140, height_cm=200, protocol="espen_omm_nutrition"),
        "adjusted_kg",
        110,
        0,
    ),
    "framingham-hard-chd": (
        dict(
            age_years=55,
            sex="male",
            total_cholesterol_mg_dl=205,
            hdl_mg_dl=49,
            systolic_mmhg=139,
            bp_treatment=True,
            smoker=True,
            prior_chd=False,
            diabetes=False,
            intermittent_claudication=False,
        ),
        "risk_percent",
        18.18718272132595,
        1e-9,
    ),
    "cha2ds2-va": (_AF, "score", 4, 0),
    "cha2ds2-vasc": (dict(**_AF, sex="female"), "score", 5, 0),
    "has-bled": (
        dict(
            confirmed_af=True,
            age_years=65,
            uncontrolled_hypertension=False,
            abnormal_renal=True,
            abnormal_liver=False,
            stroke_history=False,
            bleeding_history_or_predisposition=False,
            labile_inr=False,
            bleeding_risk_drugs=False,
            excess_alcohol=False,
        ),
        "score",
        2,
        0,
    ),
}
