"""Synthetic reference cases. Expected values use published equations or table knots.
Each assertion selects one output and a maximum absolute error in that output's units.
"""

BODY = dict(age_years=50, height_cm=180, weight_kg=81)
MALE = dict(**BODY, sex="male")
NEWBORN = dict(sex="male", age_days=0)
FAST = dict(age_years=50, fasting_insulin_uiu_ml=10, fasting_glucose_mg_dl=90)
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
        dict(
            total_cholesterol_mg_dl=250, hdl_mg_dl=40, triglycerides_mg_dl=300, equation="martin-hopkins"
        ),
        "ldl_mg_dl",
        163.84615384615384,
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
    ("lipid-panel", dict(total_cholesterol_mg_dl=250, hdl_mg_dl=40)),
    (
        "lipid-panel",
        dict(total_cholesterol_mg_dl=250, hdl_mg_dl=40, triglycerides_mg_dl=300, equation="sampson"),
    ),
    (
        "lipid-panel",
        dict(
            total_cholesterol_mg_dl=250,
            hdl_mg_dl=40,
            triglycerides_mg_dl=300,
            equation="friedewald",
            fasting=True,
        ),
    ),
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
