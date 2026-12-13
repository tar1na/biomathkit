"""Frozen synthetic questions and answer key. No BioMathKit imports.

Each entry contains a natural-language prompt, expected scalar computed separately
and a canonical call used ONLY to test the answer key offline.
"""

from math import cos, exp, log, log10, pi, sqrt
from statistics import pstdev, stdev

CASES = []


def add(question, answer, calculator, field, **inputs):
    CASES.append(
        dict(
            id=f"Q{len(CASES) + 1:02d}",
            domain=domain,
            question=question,
            expected=answer,
            calculator=calculator,
            field=field,
            inputs=inputs,
        )
    )


def portion(key, grams, **nutrients):
    return dict(id=key, weight_g=grams, basis="per_100g", nutrients=nutrients)


domain = "Food"
add(
    "A 183 g edible portion has 247 kcal per 100 g. How many kcal are in the portion?",
    183 * 247 / 100,
    "food-portion",
    "amounts.energy_kcal",
    weight_g=183,
    basis="per_100g",
    nutrients={"energy_kcal": 247},
)
add(
    "With a purchased weight of 865 g and an edible fraction of 73%, how many grams are edible?",
    865 * 0.73,
    "edible-portion",
    "edible_g",
    purchased_g=865,
    edible_percent=73,
)
add(
    "A liquid has density 1.032 g/mL. How many 78 g servings are in 235 mL?",
    235 * 1.032 / 78,
    "portion-conversion",
    "servings",
    quantity=235,
    unit="ml",
    density_g_ml=1.032,
    serving_g=78,
)
add(
    "A prepared portion has 21.3 g available carbohydrate, 13.7 g protein and 8.6 g fat. Use general Atwater factors. Return kcal.",
    (21.3 + 13.7) * 4 + 8.6 * 9,
    "meal-energy",
    "energy_kcal",
    available_carbohydrate_g=21.3,
    protein_g=13.7,
    fat_g=8.6,
)
add(
    "Under EU Regulation 1169/2011 Annex XIV, calculate label energy in kcal for 18 g available carbohydrate excluding polyols, 7 g protein, 12 g fat, 5 g fibre, 9 g non-erythritol polyols, 4 g erythritol, 3 g organic acids and no other energy sources.",
    18 * 4 + 7 * 4 + 12 * 9 + 5 * 2 + 9 * 2.4 + 3 * 3,
    "food-label-energy",
    "kcal",
    available_carbohydrate_g=18,
    protein_g=7,
    fat_g=12,
    fiber_g=5,
    polyols_g=9,
    erythritol_g=4,
    organic_acids_g=3,
)
add(
    "A 196 g serving supplies 29.4 g protein and 374 kcal in total. Return g protein per 1,000 kcal.",
    29400 / 374,
    "nutrient-density",
    "per_1000_kcal.protein_g",
    weight_g=196,
    basis="consumed",
    nutrients=dict(protein_g=29.4, energy_kcal=374),
)
add(
    "Ingredient A weighs 162 g and has 3.8 g fiber per 100 g. Ingredient B weighs 68 g and its fiber content was not reported. What is the complete meal's total fiber in grams? Return null if unknown.",
    None,
    "meal-nutrients",
    "amounts.fiber_g",
    items=[portion("a", 162, fiber_g=3.8), portion("b", 68, energy_kcal=195)],
)
add(
    "A raw ingredient weighs 425 g, with 36 mg vitamin C per 100 g. Cooking retains 72%. A garnish adds 3.5 mg vitamin C after cooking. Finished dish including the 20 g garnish weighs 370 g and makes 3 equal servings. Return vitamin C in mg per serving.",
    (425 * 0.36 * 0.72 + 3.5) / 3,
    "recipe-nutrients",
    "per_serving.vitamin_c_mg",
    items=[
        portion("a", 425, vitamin_c_mg=36) | dict(preparation="raw", retention={"vitamin_c_mg": 0.72}),
        dict(
            id="b",
            weight_g=20,
            basis="consumed",
            nutrients={"vitamin_c_mg": 3.5},
            preparation="as_served",
        ),
    ],
    cooked_g=370,
    servings=3,
)
add(
    "Replace 185 g of food A (162 kcal, 6.4 g protein per 100 g) with food B (214 kcal, 14.8 g protein per 100 g, standard serving 100 g) at equal energy. How many grams does protein change by, replacement minus original?",
    1.85 * (14.8 * 162 / 214 - 6.4),
    "food-substitution",
    "changes.protein_g",
    original=portion("a", 185, energy_kcal=162, protein_g=6.4),
    alternative=portion("b", 100, energy_kcal=214, protein_g=14.8),
    comparison="equal_energy",
)
add(
    "Reported iron per 100 g for three ingredients: A (120 g) has 2 mg, B (75 g) is unknown, C (90 g) has a measured zero. What fraction of the meal weight has reported iron data? Return 0 to 1.",
    210 / 285,
    "nutrient-coverage",
    "coverage.iron_mg",
    items=[portion("a", 120, iron_mg=2), portion("b", 75, energy_kcal=125), portion("c", 90, iron_mg=0)],
    keys=["iron_mg"],
)

domain = "Diet and energy"
add(
    "Using glucose as 100, a serving has GI 57 and 36.2 g available carbohydrate. Return glycemic load.",
    57 * 0.362,
    "glycemic-load",
    "glycemic_load",
    gi=57,
    available_carbohydrate_g=36.2,
)
add(
    "A 34-year-old ate 28.7 g naturally occurring fiber on a 2,365 kcal day. Use 4.184 kJ per kcal. Return fiber density in g/MJ.",
    28.7 * 1000 / (2365 * 4.184),
    "fiber-density",
    "g_per_mj",
    age_years=34,
    energy_kcal=2365,
    natural_fiber_g=28.7,
)
add(
    "Using EFSA's protein PRI for a 14-year-old girl of reference weight 49 kg, standard life stage, return grams per day.",
    49 * 0.87,
    "protein-requirement",
    "g_day",
    age_years=14,
    sex="female",
    reference_weight_kg=49,
)
add(
    "Using the EFSA protein PRI for a 29-year-old woman in the third trimester, pre-pregnancy reference weight 57.5 kg, return grams per day including the increment.",
    0.83 * 57.5 + 28,
    "protein-requirement",
    "g_day",
    age_years=29,
    sex="female",
    reference_weight_kg=57.5,
    stage="trimester_3",
)
add(
    "A 7-year-old ate 218 g fruit and vegetables, excluding juice and starchy roots. Under WHO 2023 recommendations how many more grams reach the daily minimum?",
    350 - 218,
    "fruit-vegetable-intake",
    "gap_g",
    age_years=7,
    produce_g=218,
)
add(
    "A 42-year-old male consumes magnesium: 283 mg naturally in food, 51 mg added as magnesium citrate in fortified water and supplements containing 79 and 128 mg elemental magnesium as citrate. Under EFSA, what amount in mg counts against the magnesium UL?",
    51 + 79 + 128,
    "supplement-exposure",
    "compared",
    profile="efsa",
    age_years=42,
    sex="male",
    nutrient="magnesium_mg",
    food=283,
    fortified=51,
    supplements=[79, 128],
)
add(
    "Use the simplified Mifflin–St Jeor equation for a 36-year-old woman, 168 cm and 63.4 kg. Return resting energy in kcal/day.",
    10 * 63.4 + 6.25 * 168 - 5 * 36 - 161,
    "resting-energy",
    "kcal_day",
    age_years=36,
    sex="female",
    height_cm=168,
    weight_kg=63.4,
    equation="mifflin",
)
add(
    "A 52-year-old man weighs 79.6 kg and is 182 cm tall. Estimate resting kcal/day using the 1984 Roza–Shizgal revised Harris–Benedict equation.",
    88.362 + 13.397 * 79.6 + 4.799 * 182 - 5.677 * 52,
    "resting-energy",
    "kcal_day",
    age_years=52,
    sex="male",
    height_cm=182,
    weight_kg=79.6,
    equation="roza",
)
add(
    "Calculate the 2023 US/Canada DRI estimated energy requirement (kcal/day) for an active 12-year-old girl, 151 cm, 43 kg. Include the growth allowance.",
    -189.55 - 22.25 * 12 + 11.74 * 151 + 18.34 * 43 + 30,
    "energy-requirement",
    "kcal_day",
    age_years=12,
    sex="female",
    height_cm=151,
    weight_kg=43,
    activity="active",
)
add(
    "Use the 2023 US/Canada DRI equation for a low-active pregnant woman aged 32, 169 cm, current weight 73 kg, gestation week 26, pre-pregnancy BMI 23.2. Include pregnancy costs. Return estimated kcal/day.",
    693.35 - 2.04 * 32 + 5.73 * 169 + 10.20 * 73 + 9.16 * 26 + 200,
    "energy-requirement",
    "kcal_day",
    age_years=32,
    sex="female",
    height_cm=169,
    weight_kg=73,
    gestation_weeks=26,
    pre_pregnancy_bmi=23.2,
    activity="low_active",
)

domain = "Body and growth"
add(
    "Age 41, height 1.73 m, weight 83.6 kg. Calculate BMI in kg/m².",
    83.6 / 1.73**2,
    "bmi",
    "bmi_kg_m2",
    age_years=41,
    height_cm=173,
    weight_kg=83.6,
)
add(
    "Find Mosteller body surface area in square meters for 104 cm and 16.9 kg.",
    sqrt(104 * 16.9) / 60,
    "body-surface-area",
    "area_m2",
    height_cm=104,
    weight_kg=16.9,
)
add(
    "Age 38, height 184 cm, weight 91.2 kg and body fat 19.7%. Return unadjusted fat-free mass index (kg/m²).",
    91.2 * 0.803 / 1.84**2,
    "fat-free-mass-index",
    "ffmi_kg_m2",
    age_years=38,
    height_cm=184,
    weight_kg=91.2,
    body_fat_percent=19.7,
)
add(
    "A 39-year-old woman weighs 68 kg at 165 cm. Using the Boer equation, return lean body mass in kg.",
    0.252 * 68 + 0.473 * 165 - 48.3,
    "lean-body-mass",
    "lean_mass_kg",
    age_years=39,
    sex="female",
    height_cm=165,
    weight_kg=68,
)
add(
    "Compute Bergman's body adiposity index for a 37-year-old, hip 102.5 cm and height 172 cm. Return the numeric BAI.",
    102.5 / 1.72**1.5 - 18,
    "body-adiposity-index",
    "bai",
    age_years=37,
    hip_cm=102.5,
    height_cm=172,
)
add(
    "Age 48, height 177 cm, weight 84 kg and waist 92 cm. Compute the Thomas body roundness index using constants 364.2 and 365.5.",
    364.2 - 365.5 * sqrt(1 - (92 / (177 * pi)) ** 2),
    "body-shape",
    "bri",
    age_years=48,
    height_cm=177,
    weight_kg=84,
    waist_cm=92,
)
add(
    "Age 46, height 166 cm, weight 74 kg, waist 85 cm. Return the Valdez conicity index using constant 0.109.",
    0.85 / 0.109 * sqrt(1.66 / 74),
    "body-shape",
    "conicity",
    age_years=46,
    height_cm=166,
    weight_kg=74,
    waist_cm=85,
)
add(
    "Estimate body fat percentage for a 40-year-old man using Hodgdon–Beckett body density in cm then Siri. Height 181 cm, neck 39 cm, abdomen at the navel 94 cm.",
    495 / (1.0324 - 0.19077 * log10(55) + 0.15456 * log10(181)) - 450,
    "body-fat",
    "body_fat_percent",
    age_years=40,
    sex="male",
    height_cm=181,
    neck_cm=39,
    abdomen_cm=94,
)
add(
    "Use the Hodgdon–Beckett density equation for women in centimeters and Siri. Age 38, height 165 cm, neck 32 cm, natural waist 76 cm, hip 102 cm. Return body fat percent.",
    495 / (1.29579 - 0.35004 * log10(146) + 0.221 * log10(165)) - 450,
    "body-fat",
    "body_fat_percent",
    age_years=38,
    sex="female",
    height_cm=165,
    neck_cm=32,
    waist_cm=76,
    hip_cm=102,
)
add(
    "Use the 2022 extended CDC BMI-for-age reference for a girl aged 102.5 months, height 130 cm and weight 41.488824 kg. Return percentile on a 0–100 scale.",
    98,
    "bmi-for-age",
    "percentile",
    sex="female",
    age_months=102.5,
    height_cm=130,
    weight_kg=41.488824,
    reference="cdc-2022",
)

domain = "Cardiovascular"
add(
    "ECG QT 367 ms, RR 704 ms. Calculate Fridericia QTc in ms.",
    367 / (0.704 ** (1 / 3)),
    "qtc",
    "fridericia_ms",
    qt_ms=367,
    rr_ms=704,
)
add(
    "Using Hodges correction, return QTc in ms for QT 414 ms, RR 868 ms.",
    414 + 1.75 * (60000 / 868 - 60),
    "qtc",
    "hodges_ms",
    qt_ms=414,
    rr_ms=868,
)
add(
    "Systolic pressures in mmHg: left arm 121, right arm 129, dorsalis pedis 108 and posterior tibial 117 on one leg. Find the ankle-brachial index using the higher pressure at each site.",
    117 / 129,
    "ankle-brachial-index",
    "ratio",
    left_arm_mmhg=121,
    right_arm_mmhg=129,
    dorsalis_pedis_mmhg=108,
    posterior_tibial_mmhg=117,
)
add(
    "Calculate aortic valve area in cm² by the continuity equation. Circular LVOT diameter 2.13 cm, LVOT VTI 19.8 cm, aortic VTI 79.6 cm.",
    pi * 2.13**2 * 19.8 / (4 * 79.6),
    "aortic-valve-area",
    "area_cm2",
    lvot_diameter_cm=2.13,
    lvot_vti_cm=19.8,
    aortic_vti_cm=79.6,
)
add(
    "For age 47 and resting pulse 58 bpm, compute the 67% heart rate reserve target using Tanaka's age-predicted maximum and the Karvonen method. Return bpm.",
    58 + 0.67 * (208 - 0.7 * 47 - 58),
    "target-heart-rate",
    "target_bpm",
    age_years=47,
    resting_bpm=58,
    intensity_percent=67,
    basis="reserve",
)
add(
    "A woman aged 63 weighs 69 kg, is 164 cm tall and walked 448 m in six minutes. Use the Enright–Sherrill healthy adult equation to return percentage of predicted distance.",
    44800 / (2.11 * 164 - 2.29 * 69 - 5.78 * 63 + 667),
    "six-minute-walk",
    "percent_predicted",
    age_years=63,
    sex="female",
    weight_kg=69,
    height_cm=164,
    distance_m=448,
)
add(
    "A man aged 57, 178 cm, 88 kg, walked 530 m in six minutes. Return predicted distance in meters using the Enright–Sherrill male equation.",
    7.57 * 178 - 5.02 * 57 - 1.76 * 88 - 309,
    "six-minute-walk",
    "predicted_m",
    age_years=57,
    sex="male",
    height_cm=178,
    weight_kg=88,
    distance_m=530,
)
male = 3.06117 * log(56) + 1.1237 * log(212) - 0.93263 * log(48) + 1.99881 * log(137) + 0.65451
add(
    "Use the 2008 Framingham general CVD continuous lipid equation for a man aged 56, total cholesterol 212 and HDL 48 mg/dL, treated systolic BP 137 mmHg, smoker, no diabetes, no prior CVD. What is ten-year risk in percent?",
    100 * (1 - 0.88936 ** exp(male - 23.9802)),
    "framingham-cvd",
    "ten_year_percent",
    age_years=56,
    sex="male",
    total_cholesterol_mg_dl=212,
    hdl_mg_dl=48,
    systolic_mmhg=137,
    bp_treatment=True,
    smoker=True,
    diabetes=False,
    prior_cvd=False,
)
female = 2.32888 * log(62) + 1.20904 * log(232) - 0.70833 * log(61) + 2.76157 * log(126) + 0.69154
add(
    "2008 Framingham general CVD continuous lipid equation: woman aged 62, total cholesterol 232 and HDL 61 mg/dL, untreated systolic BP 126 mmHg, nonsmoker, diabetes present, no prior CVD. Return ten-year risk in percent.",
    100 * (1 - 0.95012 ** exp(female - 26.1931)),
    "framingham-cvd",
    "ten_year_percent",
    age_years=62,
    sex="female",
    total_cholesterol_mg_dl=232,
    hdl_mg_dl=61,
    systolic_mmhg=126,
    bp_treatment=False,
    smoker=False,
    diabetes=True,
    prior_cvd=False,
)
add(
    "Adult aged 49, female, BMI inputs 165 cm and 82 kg, waist 91 cm, at least 30 min activity daily, does not eat produce daily, regular BP medication, past high glucose, parent with diabetes. Return the eight-item FINDRISC point total.",
    2 + 3 + 4 + 0 + 1 + 2 + 5 + 5,
    "findrisc",
    "points",
    age_years=49,
    sex="female",
    height_cm=165,
    weight_kg=82,
    waist_cm=91,
    daily_activity_30_min=True,
    daily_fruit_or_vegetables=False,
    bp_medication=True,
    high_glucose_history=True,
    family="first_degree",
)

domain = "Laboratory"
add(
    "At age 35, fasting glucose 103 mg/dL and insulin 12.4 µIU/mL. Return HOMA1-IR.",
    103 * 12.4 / 405,
    "homa1",
    "ir",
    age_years=35,
    fasting_glucose_mg_dl=103,
    fasting_insulin_uiu_ml=12.4,
)
add(
    "At age 45 with fasting glucose 89 mg/dL and insulin 7.3 µIU/mL, calculate HOMA1 beta cell function in percent.",
    360 * 7.3 / 26,
    "homa1",
    "beta_percent",
    age_years=45,
    fasting_glucose_mg_dl=89,
    fasting_insulin_uiu_ml=7.3,
)
add(
    "Compute conventional base-10 QUICKI for age 42, fasting glucose 94.2 mg/dL and fasting insulin 8.6 µIU/mL.",
    1 / log10(94.2 * 8.6),
    "quicki",
    "quicki",
    age_years=42,
    fasting_glucose_mg_dl=94.2,
    fasting_insulin_uiu_ml=8.6,
)
add(
    "Age 54, HbA1c 6.7%. Calculate ADAG estimated average glucose in mg/dL.",
    28.7 * 6.7 - 46.7,
    "estimated-average-glucose",
    "mg_dl",
    age_years=54,
    hba1c_percent=6.7,
)
add(
    "For cholesterol 5.68 mmol/L, convert to mg/dL using the factor 0.02586 mmol/L per mg/dL.",
    5.68 / 0.02586,
    "concentration",
    "value",
    analyte="cholesterol",
    unit="mmol/L",
    value=5.68,
)
add(
    "For a fasting lipid panel in mg/dL with total 226, HDL 51 and triglycerides 286, return estimated LDL in mg/dL using Sampson–NIH.",
    226 / 0.948 - 51 / 0.971 - 286 / 8.56 - 286 * 175 / 2140 + 286**2 / 16100 - 9.44,
    "lipid-panel",
    "ldl_mg_dl",
    total_cholesterol_mg_dl=226,
    hdl_mg_dl=51,
    triglycerides_mg_dl=286,
    fasting=True,
    equation="sampson",
)
add(
    "Using the original 2013 Martin–Hopkins factor table, estimate LDL in mg/dL from fasting total cholesterol 211, HDL 63 and TG 234, all mg/dL.",
    148 - 234 / 6.6,
    "lipid-panel",
    "ldl_mg_dl",
    total_cholesterol_mg_dl=211,
    hdl_mg_dl=63,
    triglycerides_mg_dl=234,
    fasting=True,
    equation="martin-hopkins",
)
add(
    "Use the original 2013 Martin–Hopkins method. Fasting total cholesterol 241, HDL 67, TG 359, all in mg/dL. Return the TG:VLDL divisor for this stratum.",
    7,
    "lipid-panel",
    "martin_factor",
    total_cholesterol_mg_dl=241,
    hdl_mg_dl=67,
    triglycerides_mg_dl=359,
    fasting=True,
    equation="martin-hopkins",
)
add(
    "Age 46, fasting total cholesterol 194 mg/dL, HDL 56 mg/dL and triglycerides 119 mg/dL. Calculate Friedewald LDL in mg/dL.",
    194 - 56 - 119 / 5,
    "friedewald",
    "ldl_mg_dl",
    age_years=46,
    hdl_mg_dl=56,
    total_cholesterol_mg_dl=194,
    fasting_triglycerides_mg_dl=119,
)
xb = (
    -19.907
    - 0.0336 * 45
    + 0.0095 * 86
    + 0.1953 * 5.4
    + 0.0954 * log(0.17)
    - 0.012 * 28
    + 0.0268 * 92
    + 0.3306 * 13.4
    + 0.00188 * 77
    + 0.0554 * 6.8
    + 0.0804 * 57
)
add(
    "Compute blood PhenoAge in years (0.090165 variant). Age 57, albumin 45 g/L, creatinine 86 µmol/L, glucose 5.4 mmol/L, CRP 0.17 mg/dL, lymphocytes 28%, MCV 92 fL, RDW 13.4%, alkaline phosphatase 77 U/L, WBC 6.8 × 10⁹/L.",
    141.50225 + log(0.00553 * (exp(xb) * 1.51714 / 0.0076927)) / 0.090165,
    "phenoage",
    "phenoage_years",
    age_years=57,
    albumin_g_l=45,
    creatinine_umol_l=86,
    glucose_mmol_l=5.4,
    crp_mg_dl=0.17,
    lymphocytes_percent=28,
    mcv_fl=92,
    rdw_percent=13.4,
    alkaline_phosphatase_u_l=77,
    wbc_10e9_l=6.8,
)

domain = "Time series"
nn = [834, 912, 872, 816, 804, 890, 853, 917, 929, 865, 842, 937]
for label, answer, key in [
    (
        "RMSSD in ms",
        sqrt(
            (78**2 + 40**2 + 56**2 + 12**2 + 86**2 + 37**2 + 64**2 + 12**2 + 64**2 + 23**2 + 95**2) / 11
        ),
        "rmssd_ms",
    ),
    ("sample SDNN in ms", stdev(nn), "sdnn_ms"),
    (
        "pNN50 in percent, using strictly greater than 50 ms over all adjacent pairs",
        600 / 11,
        "pnn50_percent",
    ),
]:
    add(
        f"Given normal-to-normal intervals {nn} in ms, find {label}.",
        answer,
        "heart-rate-variability",
        key,
        nn_ms=nn,
    )
for first, second, half_gap in [("23:40", "00:22", 21), ("21:24", "23:54", 75)]:
    episodes = [
        dict(start=f"2026-04-04T{first}:00Z", end="2026-04-05T07:00:00Z"),
        dict(
            start=f"2026-04-06T{second}:00Z" if second == "00:22" else f"2026-04-05T{second}:00Z",
            end="2026-04-06T08:00:00Z",
        ),
    ]
    add(
        f"UTC sleep episodes: {episodes[0]['start']} to {episodes[0]['end']}, {episodes[1]['start']} to {episodes[1]['end']}. Return circular population SD of sleep onset in hours on a 24-hour clock (sqrt of minus twice log resultant length, converted to hours).",
        sqrt(-2 * log(cos(pi * half_gap / 720))) * 12 / pi,
        "sleep-variability",
        "onset_sd_hours",
        timezone="UTC",
        episodes=episodes,
    )
states = "111111100000000000000001" + "111111000000000000000011"
add(
    f"Compute the raw Sleep Regularity Index, scaled from -100 to 100. Start 2026-02-01T00:00:00Z, hourly epochs, 1 asleep, 0 awake. Day 1: {states[:24]}, day 2: {states[24:]}. Use every valid 24-hour pair.",
    200 * 22 / 24 - 100,
    "sleep-regularity-index",
    "score",
    states=states,
    start="2026-02-01T00:00:00Z",
    epoch_seconds=3600,
)
readings = [
    dict(at=f"2026-06-08T10:{i:02d}:00Z", mg_dl=v)
    for i, v in [(0, 67), (4, 95), (9, 182), (20, 110), (23, 159)]
]
for what, ref, path in [
    (
        "time-weighted average in mg/dL",
        (67 * 4 + 95 * 5 + 182 * 5 + 110 * 3 + 159 * 5) / 22,
        "mean_mg_dl",
    ),
    ("percent of observed time within 70–180 mg/dL", 1300 / 22, "time_percent.in_range"),
]:
    add(
        f"On 2026-06-08 UTC, CGM readings at 10:00, 10:04, 10:09, 10:20 and 10:23 were 67, 95, 182, 110 and 159 mg/dL. End at 10:30. Hold each reading forward until the next or end, capped at five minutes. Exclude gaps. Return {what}.",
        ref,
        "glucose-monitoring",
        path,
        readings=readings,
        end="2026-06-08T10:30:00Z",
        max_gap_minutes=5,
    )
add(
    "Caffeine log in UTC on 2026-05-04: 89 mg at 09:00, 56 mg at 15:30 and 18 mg at 17:45. Bedtime 23:30 UTC. How many mg in the preceding eight hours including the boundary?",
    74,
    "caffeine-timing",
    "within_window_mg",
    doses=[
        dict(at="2026-05-04T" + h + ":00Z", mg=v)
        for h, v in [("09:00", 89), ("15:30", 56), ("17:45", 18)]
    ],
    bedtime="2026-05-04T23:30:00Z",
    window_hours=8,
)
diary = [21, 16, 34, None, 19, 25, 18]
add(
    f"Fiber diary in g per consecutive day: {diary}. Ignore the missing day. Return the population standard deviation in g for observed days.",
    pstdev([21, 16, 34, 19, 25, 18]),
    "dietary-intake-summary",
    "summary.fiber_g.sd",
    keys=["fiber_g"],
    days=[None if v is None else dict(fiber_g=v) for v in diary],
)
