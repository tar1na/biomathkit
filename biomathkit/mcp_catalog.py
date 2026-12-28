"""MCP discovery vocabulary. Calculation schemas and numerical rules stay in REGISTRY."""

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from functools import cache
from math import log
from typing import Literal

from .core import Data
from .quantities import NUTRIENTS
from .registry import Method, catalog

Mode = Literal["grouped", "full", "compact", "search"]


@dataclass(frozen=True)
class Group:
    name: str
    description: str
    methods: dict[str, str]


GROUPS = (
    Group(
        "convert_lab_units",
        (
            "Convert one laboratory measurement. For several readings or a mixed-unit draw use analyze_lab_panel. For supplement amounts use calculate_supplements.\n"
            "• lab_conversion accepts a target unit, si or conventional. Keep the original comparator, specimen and reference interval.\n"
            "• concentration switches between mg/dL and mmol/L for an exact glucose, cholesterol or triglyceride value.\n"
            "Check observation.issue before using a converted value. Missing results stay missing. A bound cannot supply an exact input. There is no universal Lp(a) mass-to-particle conversion."
        ),
        {
            "lab-conversion": "Convert lab units for a single biomarker, including glucose, cholesterol, triglycerides, creatinine, vitamin D and HbA1c NGSP/IFCC. Supply analyte, value, unit, target and any comparator.",
            "concentration": "Simple two-way mg/dL and mmol/L conversion for exact glucose, cholesterol or triglyceride values when the opposite unit is implied.",
        },
    ),
    Group(
        "analyze_lab_panel",
        (
            "Prepare one draw for a calculation. For a single conversion use convert_lab_units. For a change across dates use calculate_biomarker_trends.\n"
            "• lab_panel normalizes mixed units or prepares inputs for a target calculator. Preserve the same sample_id or collection timestamp and fasting status for each reading.\n"
            "• fhir_observation imports a single de-identified numeric FHIR R4 observation using a trusted local LOINC and UCUM binding.\n"
            "Inspect individual issues. An unconfirmed draw is different from an arithmetic conflict. Only pass a non-null prepared object to the target tool. Never invent a sample ID."
        ),
        {
            "lab-panel": "Normalize a blood test panel, check conflicts and prepare inputs for a specific calculator. Preserve the sample ID.",
            "fhir-observation": "Import one numeric FHIR R4 observation using a trusted LOINC and UCUM binding.",
        },
    ),
    Group(
        "calculate_lipids",
        (
            "Work with cholesterol in mg/dL. Use analyze_lab_panel first if the draw mixes units.\n"
            "• lipid_panel gives non-HDL without an equation. To estimate LDL, specify the equation and triglycerides. Read martin_factor for the divisor.\n"
            "• martin_hopkins, sampson and non_hdl select the corresponding panel calculation directly. Omit equation with these shortcuts.\n"
            "• friedewald is the standalone fasting adult calculation. Use lipid_ratios for measured lipids or apolipoprotein_ratio for ApoB/ApoA1.\n"
            "Martin–Hopkins requires triglycerides from 7 to below 400. Friedewald requires fasting and below 400. Sampson accepts up to 800 and requires confirmed fasting from 400."
        ),
        {
            "lipid-panel": "Estimate LDL cholesterol using an explicit equation (martin-hopkins, sampson or friedewald). Omit equation for non-HDL. Returns the Martin–Hopkins divisor.",
            "friedewald": "Standalone Friedewald LDL and VLDL estimate for a fasting adult with fasting triglycerides below 400 mg/dL.",
            "lipid-ratios": "Ratios using measured total cholesterol, LDL or triglycerides divided by HDL. No LDL estimation.",
            "apolipoprotein-ratio": "Apolipoprotein B to A1 ratio (ApoB/ApoA1).",
        },
    ),
    Group(
        "calculate_kidney_function",
        (
            "Estimate indexed kidney filtration or calculate a spot urine ratio. Use convert_lab_units to prepare concentrations.\n"
            "• egfr uses adult CKD-EPI from age 18 with standardized serum creatinine and optional cystatin C.\n"
            "• egfr_u25 uses CKiD equations for ages 1 through 25 with CKD. Supply height with creatinine, cystatin C alone, or both markers. Consider both applicable estimates at 18–25.\n"
            "• urine_acr requires albumin and creatinine from the same urine sample.\n"
            "Do not substitute serum and urine values or infer a diagnosis or drug dose."
        ),
        {
            "egfr": "Adult kidney function, glomerular filtration rate (eGFR) using CKD-EPI 2021 from serum creatinine, optionally with cystatin C. Ages 18 and up.",
            "egfr-u25": "Pediatric kidney function, glomerular filtration rate using CKiD U25 eGFR for ages 1 through 25 with CKD, using creatinine and height, cystatin C or both.",
            "urine-acr": "Spot urine albumin to creatinine ratio (UACR). Use the same urine sample.",
        },
    ),
    Group(
        "calculate_blood_markers",
        (
            "Calculate indices from a single draw. Use analyze_lab_panel for mixed units, calculate_lipids for cholesterol and calculate_kidney_function for filtration.\n"
            "• iron_panel needs serum iron plus either UIBC or TIBC. protein_panel estimates globulin.\n"
            "• red_cell_indices uses hematocrit in percent. white_cell_differential needs disjoint cell percentages.\n"
            "• anion_gap excludes potassium. serum_osmolality requires explicit ethanol, including a confirmed zero.\n"
            "• fib_4 is for stable adults with chronic HCV or MASLD. apri uses the reporting lab’s AST upper limit in chronic HCV.\n"
            "Follow the field units. These calculations do not establish disease stage."
        ),
        {
            "iron-panel": "Calculate transferrin saturation and total iron binding capacity (TIBC) from serum iron and TIBC or UIBC.",
            "protein-panel": "Serum globulin and albumin to globulin ratio.",
            "red-cell-indices": "Red blood cell indices MCV, MCH and MCHC from hemoglobin, hematocrit and RBC count.",
            "white-cell-differential": "Absolute white cell counts and neutrophil to lymphocyte ratio (NLR) from WBC and differential percentages.",
            "anion-gap": "Serum anion gap excluding potassium.",
            "serum-osmolality": "Calculated serum osmolality and optional osmolal gap. Confirm ethanol explicitly.",
            "fib-4": "FIB-4 liver fibrosis score for stable adults with chronic HCV or MASLD.",
            "apri": "AST to platelet ratio index for chronic hepatitis C using the lab AST upper limit.",
        },
    ),
    Group(
        "calculate_glucose_metabolism",
        (
            "Choose by glucose source and question. For HbA1c unit conversion use convert_lab_units. For cholesterol or blood pressure use calculate_lipids or calculate_cardiovascular.\n"
            "• homa1 estimates insulin resistance and beta cell function. quicki measures insulin sensitivity. Both need fasting glucose in mg/dL and insulin in µIU/mL.\n"
            "• estimated_average_glucose starts from measured HbA1c percent. glucose_management_indicator starts from mean sensor glucose. glucose_monitoring summarizes timestamped CGM readings.\n"
            "• ada_risk and findrisc are distinct questionnaire scores. metabolic_criteria checks specified components.\n"
            "Confirm the requested scale. A sensor estimate is not a measured HbA1c or a diagnosis."
        ),
        {
            "homa1": "Homeostasis model assessment (HOMA-IR, HOMA1) for insulin resistance, sensitivity and beta cell function from fasting glucose and insulin.",
            "quicki": "Quantitative insulin sensitivity check index (QUICKI) from fasting glucose and insulin.",
            "estimated-average-glucose": "Estimate average glucose (eAG) from measured HbA1c percent using ADAG.",
            "glucose-management-indicator": "Glucose management indicator (GMI) from mean CGM sensor glucose and coverage.",
            "glucose-monitoring": "Time in range and glucose variability from a continuous glucose monitoring (CGM) series.",
            "ada-risk": "American Diabetes Association diabetes risk questionnaire score.",
            "findrisc": "Finnish diabetes risk score (FINDRISC).",
            "metabolic-criteria": "Metabolic syndrome components using harmonized criteria.",
        },
    ),
    Group(
        "calculate_body_composition",
        (
            "Choose a body measurement or composition estimate. For growth percentiles and pediatric BMI use calculate_child_growth.\n"
            "• bmi requires age 20 or older. body_surface_area uses height and weight.\n"
            "• waist_ratios and body_shape use circumference measurements. body_adiposity_index uses hip circumference and height.\n"
            "• body_fat estimates a percentage. fat_free_mass_index requires an existing percentage. lean_body_mass and reference_weight use different equations.\n"
            "Confirm centimetres, kilograms and the measurement protocol. Never assume a missing age or use a reference weight as an individual target."
        ),
        {
            "bmi": "Body mass index (BMI) for ages 20 and up from height and weight.",
            "body-surface-area": "Body surface area (BSA) using Mosteller.",
            "fat-free-mass-index": "Fat-free mass index (FFMI).",
            "body-shape": "Body shape indices ABSI, BRI and conicity.",
            "waist-ratios": "Waist to hip or waist to height ratio.",
            "body-adiposity-index": "Body adiposity index (BAI).",
            "lean-body-mass": "Lean body mass using Boer.",
            "body-fat": "Body fat percentage from circumference measurements.",
            "reference-weight": "Devine reference body weight.",
        },
    ),
    Group(
        "calculate_energy",
        (
            "Estimate energy needs in kcal/day. For calories supplied by a meal use calculate_food_and_recipes.\n"
            "• resting_energy requires a named regression. mifflin accepts ages 19–78. roza selects revised Harris–Benedict.\n"
            "• resting_energy_ffm uses Cunningham 1991 with fat-free mass, or weight plus measured body fat. It estimates resting expenditure.\n"
            "• tdee multiplies supplied basal energy by FAO physical activity level (PAL). It excludes growth, pregnancy and lactation costs.\n"
            "• energy_requirement uses DRI equations. From age 3 supply either activity or pal, never both. Before 3 omit both. Supply pre_pregnancy_bmi only from gestational week 14. Pregnancy and breastfeeding cannot be combined."
        ),
        {
            "resting-energy-ffm": "Cunningham 1991 resting energy from fat-free mass, also called Katch-McArdle.",
            "resting-energy": "Resting metabolic rate (RMR) or basal energy estimate. Specify the equation.",
            "tdee": "Total daily energy expenditure (TDEE) using basal metabolic rate and physical activity level (BMR × PAL).",
            "energy-requirement": "Estimated energy requirement (EER) by age and life stage using DRI 2023.",
        },
    ),
    Group(
        "calculate_nutrition",
        (
            "For meal totals use calculate_food_and_recipes. For supplement limits use calculate_supplements.\n"
            "• dietary_reference and nutrient_adequacy use local US/Canada DRI tables. Check life stage and nutrient form.\n"
            "• efsa_water covers total water from food and drinks at age 2+. Do not infer needs from weight.\n"
            "• Use protein_requirement, macronutrients, free_sugars, fiber_density or fruit_vegetable_intake for specific nutrients or foods.\n"
            "• dietary_intake_summary preserves gaps. caffeine_exposure starts at age 3. For timing use calculate_sleep.\n"
            "• Choose nordic_diet_adherence, who_diet_adherence or HEI with food equivalents. Use healthy_eating_index from 24 months and healthy_eating_index_toddler at 12 to under 24 months. Do not prescribe a diet."
        ),
        {
            "efsa-water": "EFSA adequate intake of total water by age, sex and life stage under moderate conditions.",
            "dietary-reference": "Dietary reference intake (DRI) lookup by nutrient, age and sex.",
            "nutrient-adequacy": "Compare daily nutrient intake with the dietary reference.",
            "macronutrients": "Convert calorie targets into carbohydrate, fat and protein grams from macro percentages.",
            "free-sugars": "Free sugar intake limits as a fraction of energy.",
            "protein-requirement": "EFSA daily protein requirement using reference weight and life stage.",
            "fiber-density": "Dietary fiber density per unit of energy.",
            "fruit-vegetable-intake": "Compare fruit and vegetable intake with the WHO age-specific minimum.",
            "healthy-eating-index": "Healthy Eating Index (HEI-2020) for ages 2 years and older (24 months and up).",
            "healthy-eating-index-toddler": "Healthy Eating Index for toddlers (HEI-Toddlers-2020) aged 12 to under 24 months.",
            "nordic-diet-adherence": "Nordic diet adherence using recorded food groups.",
            "who-diet-adherence": "WHO diet adherence across dietary components.",
            "dietary-intake-summary": "Summarize multiple days of recorded dietary intake.",
            "caffeine-exposure": "Daily caffeine exposure and single occasion intake compared with EFSA limits. Combine simultaneous doses.",
        },
    ),
    Group(
        "calculate_food_and_recipes",
        (
            "Compute amounts from supplied food composition. Use calculate_nutrition for daily targets and optimize_diet to choose amounts.\n"
            "• Scale a portion with food_portion, edible_portion or portion_conversion. Compare alternatives with food_substitution.\n"
            "• Sum meal_nutrients, check nutrient_coverage or calculate nutrient_density. Use meal_energy for general Atwater, food_label_energy for EU labels and glycemic_load for carbohydrate response.\n"
            "• Use cooking_yield for weight changes, nutrient_retention for cooking losses and recipe_nutrients for servings.\n"
            "Check the per-100-g or consumed basis. Preserve nulls. A known subtotal may exclude missing foods."
        ),
        {
            "food-portion": "Scale nutrient values to one edible food portion.",
            "edible-portion": "Convert purchased weight into edible portion weight.",
            "portion-conversion": "Convert quantities to gram weight or servings using supplied density or serving size.",
            "meal-nutrients": "Sum nutrients across meal ingredients while preserving missing values.",
            "meal-energy": "Meal calories from carbohydrate, protein and fat using general Atwater factors.",
            "glycemic-load": "Glycemic load from food glycemic index and available carbohydrate.",
            "nutrient-coverage": "Fraction of meal weight with known nutrient values.",
            "nutrient-density": "Nutrient density per weight or energy.",
            "food-label-energy": "EU food label energy from nutrient amounts.",
            "cooking-yield": "Cooking yield from raw and cooked weights.",
            "nutrient-retention": "Nutrient amounts after cooking using retention factors.",
            "recipe-nutrients": "Recipe nutrients per serving after cooking.",
            "food-substitution": "Compare original and alternative foods for a substitution.",
        },
    ),
    Group(
        "calculate_supplements",
        (
            "Convert supplement units, sum daily intake and check upper limits.\n"
            "• daily_intake totals one nutrient per day and per kg. A missing amount leaves both totals unknown.\n"
            "• supplement_exposure checks only sources the limit covers. No limit means no comparison.\n"
            "• mineral_equivalents converts between compound and elemental amounts. Confirm the compound’s hydration state.\n"
            "• Use nutrient_conversion for vitamin IU, nutrient equivalents, energy or EU label salt. Use salt_sodium for pure NaCl.\n"
            "Use convert_lab_units for blood levels and calculate_nutrition for dietary targets. No method recommends a dose."
        ),
        {
            "supplement-exposure": "Compare combined supplement, fortified food and dietary exposure with an applicable upper limit.",
            "daily-intake": "Total daily intake per kilogram of body weight across sources.",
            "mineral-equivalents": "Convert mineral compound mass to elemental mass, mmol or mEq with explicit hydration.",
            "nutrient-conversion": "Convert nutrition and supplement units including vitamin A, D and E IU, folate DFE, niacin, energy and EU label salt.",
            "salt-sodium": "Convert pure sodium chloride mass and elemental sodium by molecular weight.",
        },
    ),
    Group(
        "calculate_cardiovascular",
        (
            "Assess recorded pressures, intervals or activity. Use calculate_lipids for a lipid panel and calculate_energy for calorie expenditure.\n"
            "• blood_pressure uses age-specific criteria. ankle_brachial_index compares limb pressures. aortic_valve_area uses the continuity equation.\n"
            "• qtc corrects QT using RR in milliseconds. heart_rate_variability uses NN intervals. target_heart_rate calculates exercise zones.\n"
            "• six_minute_walk compares walking distance with a reference. physical_activity_adherence summarizes a week. framingham_cvd estimates first-event risk.\n"
            "• framingham_heart_age expresses the same general risk as an equivalent age. Always include absolute risk and respect age bounds.\n"
            "Check age and measurement conditions. Do not infer a diagnosis from a category or score."
        ),
        {
            "blood-pressure": "Blood pressure categories by age and pediatric reference where applicable.",
            "heart-rate-variability": "Heart rate variability (HRV) time-domain metrics from NN intervals.",
            "qtc": "Corrected QT interval (QTc) from ECG QT and RR intervals.",
            "ankle-brachial-index": "Ankle brachial index (ABI) from arm and ankle pressures.",
            "aortic-valve-area": "Aortic valve area from the continuity equation.",
            "target-heart-rate": "Target heart rate and exercise intensity zones.",
            "six-minute-walk": "Six minute walk test distance compared with a reference estimate.",
            "framingham-heart-age": "Risk-equivalent heart age with ten-year Framingham general cardiovascular risk.",
            "framingham-cvd": "Framingham ten-year cardiovascular disease risk.",
            "physical-activity-adherence": "Weekly physical activity and strength training compared with WHO recommendations.",
        },
    ),
    Group(
        "calculate_sleep",
        (
            "Compare sleep schedules or measure caffeine intake near bedtime. For daily caffeine limits use calculate_nutrition with caffeine_exposure.\n"
            "• sleep_variability takes chronological start/end pairs with UTC offsets and an IANA time zone. Clock variation accounts for midnight.\n"
            "• sleep_regularity_index takes equally spaced states (1 asleep, 0 awake, ? unknown) and compares valid pairs 24 hours apart.\n"
            "• caffeine_timing uses timestamped mg doses within the preceding day and a window ending at bedtime. It does not estimate metabolic clearance.\n"
            "Check missing intervals before comparing results."
        ),
        {
            "sleep-variability": "Variation in bedtime, wake time and sleep duration across nights using circular clock statistics.",
            "sleep-regularity-index": "Sleep regularity index (SRI) from epoch-level sleep and wake states.",
            "caffeine-timing": "Evening caffeine before bed, using dose timestamps and the pre-bedtime window. No daily limit comparison.",
        },
    ),
    Group(
        "calculate_child_growth",
        (
            "Calculate pediatric percentiles or z-scores. For adult BMI from age 20 use calculate_body_composition.\n"
            "• bmi_for_age requires a reference. Match the requested chart. Use who-2006 through day 1826, who-2007 after that through completed month 228, or cdc-2022 at 24 to under 240 months. Ask if the chart is ambiguous.\n"
            "• height_for_age and weight_for_age use WHO series. Weight ends at completed month 120. head_circumference_for_age and weight_for_length_height use the younger WHO standard.\n"
            "Provide one age or the date pair. Use length_cm before 24 months and height_cm thereafter for stature. WHO requires installed files. Age or chart conflicts fail validation."
        ),
        {
            "bmi-for-age": "Child and adolescent body mass index (BMI) for age and sex, under 20 years. Check reference eligibility.",
            "height-for-age": "Child length or height for age.",
            "weight-for-age": "Child weight for age.",
            "head-circumference-for-age": "Pediatric head circumference for age.",
            "weight-for-length-height": "Child weight for length or height.",
        },
    ),
    Group(
        "calculate_biomarker_trends",
        (
            "Compare measurements over time or calculate a specified aging index. For a single draw use analyze_lab_panel.\n"
            "• measurement_trend requires distinct increasing dates, comparable samples and known endpoints. Missing interior values invalidate affected rolling windows.\n"
            "• reference_change needs sourced analytical and within-person variation coefficients. Its threshold assumes symmetric variation.\n"
            "• phenoage uses blood chemistry. kdm requires external Klemera–Doubal calibration parameters. frailty_index summarizes deficits.\n"
            "Check units, assays and missingness before interpreting any difference. A change alone cannot establish disease or causality."
        ),
        {
            "measurement-trend": "Changes over time in comparable measurements, rolling statistics, relative change, slopes and variability.",
            "reference-change": "Reference change value (RCV) using analytical and biological variation coefficients.",
            "phenoage": "Phenotypic age (PhenoAge) from blood chemistry.",
            "kdm": "Klemera–Doubal method (KDM) biological age using externally fitted markers.",
            "frailty-index": "Frailty index from recorded deficits.",
        },
    ),
    Group(
        "optimize_diet",
        (
            "Choose food quantities under explicit constraints. Use calculate_food_and_recipes to total an existing meal or calculate_nutrition for intake targets.\n"
            "• diet_optimization solves one daily allocation. meal_plan_optimization adds days, meal slots and optional per-meal limits.\n"
            "Supply a complete per-100-g composition for constrained nutrients. The default objective is minimum_cost. For minimum_change supply current_g (defaults to zero). Set exclusions explicitly. No allergy or dietary suitability is inferred.\n"
            "Requires the optimization extra. One solve at a time. Only status optimal has an allocation. For infeasible, limit, unbounded or solver_error report the status and do not invent a plan or relax constraints."
        ),
        {
            "diet-optimization": "Choose the cheapest food portions meeting nutrition targets for one meal or one day, or minimize changes to portions.",
            "meal-plan-optimization": "Plan meals for a week or multiple days with meal slots and serving constraints.",
        },
    ),
    Group(
        "calculate_prevention",
        "Summarize body measurements and resting blood pressure in adults. For pediatric growth use calculate_child_growth.\n"
        "• weight_at_bmi is a scenario from age 20. body_composition_change separates fat and fat-free mass. weight_trend uses dated kilograms.\n"
        "• pressure_summary estimates mean arterial and pulse pressure. home_blood_pressure requires four to seven consecutive days of seated morning and evening pairs.\n"
        "• pregnancy_dates uses a known due date or last menstrual period and confirmed regular cycle length. Calendar estimates cannot confirm conception.",
        {
            "weight-at-bmi": "Weight in kg at a supplied adult BMI and height.",
            "body-composition-change": "Separate weight change into fat and fat-free mass.",
            "weight-trend": "Dated body weight trends, weekly changes, variability and rolling means.",
            "pressure-summary": "Resting mean arterial pressure (MAP) and pulse pressure.",
            "home-blood-pressure": "Average a standardized home blood pressure diary (HBPM).",
            "pregnancy-dates": "Estimated due date, conception date and gestational age in weeks and days.",
        },
    ),
    Group(
        "calculate_recovery",
        "Use recorded sleep or exercise data. For sleep regularity and timing variance use calculate_sleep.\n"
        "• sleep_efficiency uses actual sleep and time in bed. sleep_midpoints compares work and free nights in local time. sleep_duration compares daily totals including naps with age-specific ranges.\n"
        "• rockport_vo2max requires a one-mile walk at ages 30–69. one_rep_max estimates adult bench press strength from 1–10 reps.\n"
        "• sweat_rate accounts for drinks and urine. met_expenditure uses supplied METs. energy_availability subtracts net exercise energy per day before dividing by fat-free mass.",
        {
            "sleep-efficiency": "Sleep efficiency from recorded minutes asleep and in bed.",
            "sleep-midpoints": "Midpoint timestamps and social jetlag across work days and free days.",
            "sleep-duration": "Age-specific sleep duration, observed shortfall and mean sleep.",
            "rockport-vo2max": "Estimate relative VO2max from a Rockport one-mile walk.",
            "one-rep-max": "Estimate bench press one repetition maximum (1RM) using Brzycki.",
            "sweat-rate": "Estimate exercise sweat rate and percentage mass change.",
            "met-expenditure": "Estimate gross and net exercise energy from a MET value.",
            "energy-availability": "Calculate daily exercise energy availability per kg of fat-free mass.",
        },
    ),
    Group(
        "analyze_diet_diary",
        "Compare supplied dietary totals. Use calculate_food_and_recipes for portions or substitutions.\n"
        "• nutrient_gaps ranks complete day series by relative shortfall. dietary_change compares two logged periods. Unknown amounts must stay null.\n"
        "• protein_distribution groups protein by meal and supplied source category. energy_balance compares matched daily intake and total expenditure.\n"
        "• supplement_schedule checks one nutrient form across products by day. Exclude product IDs for a what-if comparison. Distinguish zero intake from unknown intake. Never infer deficiency or prescribe doses.",
        {
            "nutrient-gaps": "Rank recorded dietary gaps against age and life-stage references.",
            "dietary-change": "Compare nutrient means and changes between two food diary periods.",
            "protein-distribution": "Calculate protein contributions by source and meal.",
            "energy-balance": "Daily energy intake versus expenditure.",
            "supplement-schedule": "Check overlapping supplements and upper limits across irregular schedules.",
        },
    ),
)
SPECIALIST_GROUPS = (
    Group(
        "calculate_specialist_labs",
        "Opt-in laboratory research calculations. Use convert_lab_units for mixed units.\n"
        "• fena uses paired sodium and creatinine. absolute_egfr removes BSA indexing from an indexed eGFR. Neither is measured clearance.\n"
        "• acid_base_gaps requires explicit baselines. Supply both albumins to obtain corrected fields. Invalid ratios are null. hillier_sodium applies the named hyperglycemia correction.\n"
        "• adjusted_nutrition_weight is the ESPEN OMM convention only. No medication or treatment advice.",
        {
            "fena": "Fractional excretion of sodium (FENa).",
            "absolute-egfr": "Convert indexed eGFR to absolute mL/min.",
            "acid-base-gaps": "Albumin-corrected anion gap, delta gap and delta ratio with explicit reference values.",
            "hillier-sodium": "Correct sodium for hyperglycemia under the Hillier convention.",
            "adjusted-nutrition-weight": "Adjusted adult body weight under the ESPEN OMM nutrition convention.",
        },
    ),
    Group(
        "calculate_specialist_cardiovascular",
        "Opt-in heart research calculations. No treatment decisions.\n"
        "• qtc_rautaharju uses heart rate. Other QT corrections use calculate_cardiovascular.\n"
        "• framingham_hard_chd estimates MI or coronary death only. Do not substitute general cardiovascular risk.\n"
        "• For confirmed adult atrial fibrillation choose the specified stroke score cha2ds2_va or cha2ds2_vasc. has_bled uses separate bleeding risk criteria.",
        {
            "qtc-rautaharju": "Rautaharju QTc from QT and heart rate.",
            "framingham-hard-chd": "Framingham ten-year risk of hard coronary heart disease.",
            "cha2ds2-va": "CHA2DS2-VA stroke risk score for atrial fibrillation without sex category.",
            "cha2ds2-vasc": "CHA2DS2-VASc stroke risk score with sex category.",
            "has-bled": "HAS-BLED bleeding risk score in confirmed atrial fibrillation.",
        },
    ),
)

HINTS = {
    "verify-answer": "Recompute an original calculation and verify a proposed number, unit and qualifier."
}
ROUTES = {"verify-answer": "verify_answer"}
for group in GROUPS + SPECIALIST_GROUPS:
    for slug, hint in group.methods.items():
        if slug in ROUTES:
            raise RuntimeError(f"Duplicate MCP route for {slug}")
        ROUTES[slug] = group.name
        HINTS[slug] = hint


# Distinguish similar methods by the requested output rather than the shared analyte.
INTENTS = {
    "diet-optimization": "choose cheapest food quantities for one meal or day within price, serving and nutrient limits",
    "meal-plan-optimization": "optimize multiple meals or days with per-meal constraints",
    "meal-nutrients": "total a meal with known ingredient weights",
    "recipe-nutrients": "calculate nutrients per serving from known ingredient weights and cooked yield",
    "sleep-efficiency": "percent of minutes in bed spent asleep",
    "daily-intake": "sum daily amounts from foods and supplements, total mg/day or mg/kg/day",
    "nutrient-conversion": "dietary and supplement units, vitamins IU, DFE, RAE, NE",
    "mineral-equivalents": "compound mass to elemental mass, mmol or mEq",
    "nutrient-density": "nutrient per 100 g, serving, 1000 kcal or MJ",
    "fiber-density": "natural fiber per MJ against age guidance",
    "food-portion": "scale per-100-g nutrients or calories to a portion",
    "dietary-change": "change or percentage change between dietary periods",
    "dietary-intake-summary": "mean and variability of daily nutrient amounts",
    "nutrient-gaps": "intake gap below RDA or AI across days",
    "nutrient-adequacy": "compare intake against daily references",
    "measurement-trend": "any dated numeric series, change, rolling mean, Theil-Sen or regression slope",
    "weight-trend": "weight in kg over time, change per week",
    "met-expenditure": "exercise calories, gross or net from MET and duration",
    "tdee": "full-day expenditure using resting energy and activity factor",
    "weight-at-bmi": "solve for kg given BMI and height",
    "bmi": "solve for adult BMI given kg and height",
    "sleep-variability": "mean duration, SD or variability from sleep onset and wake timestamps",
    "sleep-duration": "age-based guidance for daily hours only, not timestamps",
    "sleep-midpoints": "midpoint and work vs free social jetlag",
    "lab-conversion": "single lab measurement unit conversion, never dietary intake",
    "pressure-summary": "resting mean arterial pressure (MAP) and pulse pressure",
    "protein-requirement": "EFSA protein PRI by reference mass and age",
}


def compact_index(enabled: dict[str, Method]) -> str:
    """Expose the enabled choices to small clients even before their first search."""
    return "\n".join(
        slug + (" — " + INTENTS[slug] if slug in INTENTS else "") for slug in sorted(enabled)
    )


def method_name(spec: Method) -> str:
    return spec.slug.replace("-", "_")


# Convenient panel selectors all use the same validated lipid-panel implementation.
PANEL_CHOICES: dict[str, str | None] = {
    "martin_hopkins": "martin-hopkins",
    "sampson": "sampson",
    "non_hdl": None,
}


def signature(spec: Method) -> str:
    """A plain text signature keeps even clients with limited schema support usable."""
    fields = spec.request.model_fields
    args = []
    age = (
        {"age_years", "age_months", "age_days", "birth_date", "measurement_date"}
        if "age_days" in fields
        else set()
    )
    if age:
        args.append("one age: age_years|age_months|age_days|birth_date+measurement_date")
    for name, field in fields.items():
        if name in age:
            continue
        args.append(name + ("" if field.is_required() else "?"))
    return method_name(spec) + "(" + ", ".join(args) + ")"


def tool_name(spec: Method, mode: Mode) -> str:
    if mode == "full":
        return method_name(spec)
    if mode == "grouped" or (mode == "compact" and spec.slug in {"lab-conversion", "verify-answer"}):
        return ROUTES[spec.slug]
    return "calculate"


def describe(spec: Method, mode: Mode, *, include_schema: bool) -> Data:
    tool = tool_name(spec, mode)
    selectors = {}
    if tool == "calculate":
        selectors["calculator"] = spec.slug
    elif mode == "grouped" and spec.slug != "verify-answer":
        selectors["method"] = method_name(spec)
    result: Data = dict(
        calculator=spec.slug,
        tool=tool,
        selectors=selectors,
        purpose=HINTS[spec.slug],
        specialist=spec.specialist,
        aliases=list(spec.aliases),
        reference_files=spec.datasets,
        signature=signature(spec),
        method=spec.method,
        method_version=spec.version,
        min_years=spec.lower,
        max_years_exclusive=spec.upper,
        limitations=spec.limitation,
        references=spec.references,
    )
    if include_schema:
        if spec.slug == "lab-conversion":
            result["input_guidance"] = (
                "Check convertible and observation.issue. If the requested conversion is unsupported, "
                "preserve that status in the requested format. Do not supply a numeric estimate."
            )
        if spec.slug == "sleep-variability":
            result["input_guidance"] = (
                "For mean duration supply timezone and at least two episodes. Each episode has start and end timestamps with UTC offsets."
            )
        if spec.slug == "daily-intake":
            result["input_guidance"] = (
                "Each sources item needs its own id, amount and basis. Use distinct labels such as "
                "food and supplement. Use mg_day for a daily mass and mg_kg_day for mass per kg per day."
            )
        if spec.slug in INTENTS:
            result["use_for"] = INTENTS[spec.slug]
        if spec.request.model_fields.keys() & {
            "keys",
            "nutrients",
            "limits",
            "records",
            "candidates",
        } and spec.category in ("diaries", "food", "lifestyle", "optimization"):
            result["nutrient_ids"] = list(NUTRIENTS)
            result["input_guidance"] = (
                "Use the same unit-qualified IDs in keys and nutrient maps, e.g. energy_kcal, "
                "protein_g, fiber_g, sodium_mg, magnesium_mg, vitamin_d_mcg. Do not drop unit suffixes. "
            )
            if spec.slug in {"diet-optimization", "meal-plan-optimization"}:
                result["input_guidance"] += (
                    "For each candidate supply id, cost_per_100g, nutrients per 100 g and max_g. "
                    "Set min_g for required portions, increment_g for whole serving steps. "
                    "Use limits with minimum and/or maximum per nutrient. The default objective is minimum_cost. "
                    "Solve each alternative separately, omitting unavailable foods. "
                    "Only use allocation_g, daily_totals and cost when status is optimal. "
                    "Requires the optimization extra."
                )
            if spec.slug == "nutrient-density":
                result["input_guidance"] += "For density per unit of energy include energy_kcal."
            if "profile" in spec.request.model_fields:
                result["input_guidance"] += "Use profile=efsa for an explicit EFSA comparison."
        result["input_schema"] = spec.request.model_json_schema()
    return result


_STOP = frozenset(
    "a an and are as at by calculate calculation calculator check for from how i in is my of on or the to using what with years year age old month months function index estimate".split()
)


def explicit_age(query: str) -> set[float]:
    """Only explicit age phrases can narrow discovery. Never fill calculation inputs."""
    phrases = re.findall(r"(?<![.\d-])(\d{1,4}(?:\.\d+)?)[ -]+(year|month)s?[ -]+old\b", query, re.I)
    return {float(n) / (12 if unit.lower() == "month" else 1) for n, unit in phrases}


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - _STOP


def normalized(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKC", text).lower()))


# Close names with incompatible endpoints or conventions must never resolve by token overlap.
_UNAVAILABLE = (
    "cockcroft",
    "creatinine clearence",
    "renal dose",
    "egfr mdrd",
    "calcium corrected for albumin",
    "albumin corrected calcium",
    "calcium adjusted",
    "steroid equivalence",
    "corticosteroid conversion",
    "opioid",
    "mme",
    "rcri",
    "stroke volume",
    "shock index",
    "perc rule",
    "gcs",
    "creatinine clearance",
    "mdrd",
    "corrected calcium",
    "calcium correction",
    "albumin adjusted calcium",
    "adjusted calcium",
    "insulin dose",
    "medication dose",
    "free water deficit",
    "cunningham 1980",
    "body frame size",
    "wrist frame",
    "wrist circumference",
    "fitness age",
    "weight based water",
    "healthy life expectancy",
    "maintenance fluid",
    "steroid conversion",
    "morphine milligram",
    "meld",
    "apache",
    "wells",
    "caprini",
    "charlson",
    "heart score",
    "sofa score",
    "glasgow",
    "pneumonia severity",
    "pulmonary embolism",
    "centor",
    "child pugh",
    "feverpain",
    "curb 65",
    "curb65",
    "sirs",
    "perioperative risk",
    "revised cardiac risk",
    "drug dosage",
    "dosing",
    "conversion of steroids",
    "anemia diagnosis",
)


@cache
def index() -> tuple[dict[str, tuple[set[str], set[str], set[str]]], dict[str, float]]:
    from .lab_units import LABS

    docs = {}
    counts: Counter[str] = Counter()
    for slug, spec in catalog(include_specialist=True).items():
        name = tokens(slug)
        hints = tokens(" ".join((HINTS[slug], spec.method, *spec.aliases)))
        hints.update(tokens(INTENTS.get(slug, "")))
        fields = tokens(" ".join(spec.request.model_fields))
        if slug == "lab-conversion":
            fields.update(tokens(" ".join(LABS)))
        docs[slug] = (name, hints, fields)
        counts.update(name | hints | fields)
    return docs, {word: log(1 + len(docs) / n) for word, n in counts.items()}


def _operation(text: str, terms: set[str]) -> set[str]:
    """Only choose a family when the task and units disambiguate it."""
    units = terms & {"units", "convert", "conversion", "concentration"}
    lab = terms & {"serum", "plasma", "blood", "lab", "dl", "l", "ml", "liter", "litre", "concentration"}
    if units and ("lpa" in terms or "lipoprotein a" in text or " lp a " in f" {text} "):
        return {"lab-conversion"}
    if terms & {"met", "mets"} and terms & {
        "exercise",
        "activity",
        "expenditure",
        "energy",
        "kcal",
        "calories",
        "net",
        "gross",
    }:
        return {"met-expenditure"}
    if {"theil", "sen"} <= terms or (
        terms & {"rolling", "moving"} and terms & {"average", "mean", "median"}
    ):
        if "weight" in terms and "weekly" in terms:
            return {"weight-trend"}
        if not terms & {"weight", "glucose", "sleep", "heart"}:
            return {"measurement-trend"}
    if lab and units and terms & {"vitamin", "glucose", "cholesterol", "creatinine", "triglycerides"}:
        return {"lab-conversion"}
    if not lab and terms & {"iu", "mcg", "micrograms"} and terms & {"vitamin", "retinol", "folate"}:
        return {"nutrient-conversion"}
    if "bmi" in terms and any(t in text for t in ("weight at", "weight from bmi", "target weight")):
        return {"weight-at-bmi"}
    if (
        "bmi" in terms
        and {"height", "weight"} <= terms
        and not terms & {"child", "children", "pediatric", "infant", "adolescent"}
    ):
        return {"bmi"}
    intake = terms & {"food", "supplement", "supplements", "intake"}
    nutrient = terms & {"magnesium", "calcium", "iron", "zinc", "vitamin", "sodium", "nutrient"}
    comparison = terms & set(
        "target limit ul ai rda reference schedule weekly deficit gap recommended requirement adequacy adequate".split()
    )
    if not lab and intake and nutrient and not comparison:
        if "kg" in terms or (
            "total" in terms and "food" in terms and terms & {"supplement", "supplements"}
        ):
            return {"daily-intake"}
        if "intake" in terms:
            return {"daily-intake", "nutrient-adequacy", "supplement-exposure"}
    return set()


def discover(
    query: str,
    age_years: float | None,
    limit: int,
    population: str | None = None,
    *,
    include_specialist: bool = False,
) -> tuple[str, list[Method]]:
    text = normalized(query)
    phrase = " " + text + " "
    if not text or any(" " + n + " " in phrase for n in _UNAVAILABLE):
        return "unsupported", []
    terms = tokens(text)
    docs, weights = index()
    matches = []
    all_methods = catalog(include_specialist=True)
    enabled = catalog(include_specialist=include_specialist)
    exact = set()
    for slug, spec in all_methods.items():
        labels = [normalized(v) for v in (slug, *spec.aliases)]
        if text in labels or any(" " + name + " " in phrase for name in labels[1:]):
            exact.add(slug)
    if (
        text in ("healthy eating index", "hei")
        and query.strip().lower().replace("_", "-") != "healthy-eating-index"
    ):
        exact = {"healthy-eating-index", "healthy-eating-index-toddler"}
    if "ideal body weight" in text or text == "ibw":
        exact = {"reference-weight"}
    if "estimated date of conception" in text:
        exact = {"pregnancy-dates"}
    if (
        "ldl" in terms
        and terms.intersection({"calculated", "estimate", "calculation", "cholesterol"})
        and not terms.intersection(
            {"convert", "conversion", "ratio", "ratios", "friedewald", "sampson", "martin"}
        )
    ):
        exact = {"lipid-panel"}
    if ("qt" in terms or "qtc" in terms) and terms.intersection(
        {"framingham", "bazett", "fridericia", "hodges"}
    ):
        exact = {"qtc"}
    if "framingham" in terms and "coronary" in terms and "hard" not in terms:
        return "ambiguous", []
    if "anion" in terms and terms.intersection({"albumin", "adjusted", "corrected", "delta"}):
        exact = {"acid-base-gaps"}
    if terms & {
        "food",
        "foods",
        "meal",
        "meals",
        "lunch",
        "dinner",
        "breakfast",
        "diet",
        "menu",
        "bowl",
        "ingredients",
        "recipe",
    } and (
        "cheapest" in terms
        or "least expensive" in text
        or "lowest price" in text
        or ("cost" in terms and terms & {"minimum", "lowest", "least", "minimize", "minimise"})
    ):
        multiple = (
            terms & {"meals", "days", "week", "weekly", "slots"}
            or len(terms & {"breakfast", "lunch", "dinner"}) > 1
            or "per meal" in text
        )
        exact = {"meal-plan-optimization" if multiple else "diet-optimization"}
    elif (
        "protein" in terms
        and terms.intersection({"meal", "distribution", "sources", "plant"})
        and "requirement" not in terms
    ):
        exact = {"protein-distribution"}
    if not exact:
        # Distinguish the requested operation from the subject alone. Never
        # prefer a form conversion over a concentration or an intake limit.
        exact.update(_operation(text, terms))
    if "water" in terms and terms & {"dri", "us", "usa", "canada", "canadian"}:
        if "efsa" in terms:
            return "ambiguous", []
        exact = {"dietary-reference"}
    if "framingham-heart-age" in exact and terms & {"chd", "hard", "coronary"}:
        return "unsupported", []
    if "hard" in terms and "framingham" in terms:
        exact = {"framingham-hard-chd"}
    if "qtc" in terms and "rautaharju" in terms:
        exact = {"qtc-rautaharju"}
    if "adjusted body weight" in text and "espen" not in terms:
        return "ambiguous", []
    if (
        "framingham" in terms
        and "framingham-heart-age" not in exact
        and not terms.intersection({"hard", "general", "cvd", "cardiovascular", "qt", "qtc", "coronary"})
    ):
        return "ambiguous", []
    if exact and not exact.intersection(enabled):
        return "specialist_disabled", []
    if (exact == {"bmi"} or text in ("bmi", "body mass index", "body mass index bmi")) and (
        population in {"child", "infant", "adolescent", "pediatric"}
        or (age_years is not None and age_years < 20)
    ):
        exact = {"bmi-for-age"}
    for slug, spec in enabled.items():
        if exact and slug not in exact:
            continue
        if not spec.supports(population) or (
            age_years is not None and not spec.lower <= age_years < spec.upper
        ):
            continue
        name, hints, fields = docs[slug]
        strong = terms & (name | hints)
        if not exact and not strong - {
            "score",
            "risk",
            "calculator",
            "pressure",
            "ratio",
            "estimated",
            "patient",
            "clinical",
            "age",
            "corrected",
            "level",
            "rate",
            "weight",
            "predicted",
            "total",
            "blood",
            "calculated",
            "body",
            "mg",
            "g",
            "ml",
            "kg",
            "day",
            "value",
            "serum",
        }:
            continue
        score = sum(
            weights.get(t, 0) * (3 if t in name else 2 if t in hints else 1 if t in fields else 0)
            for t in sorted(terms)
        )
        if normalized(spec.method) == text:
            score += 20
        if name and name <= terms:
            score += 6
        if exact:
            score += 100
        if score > 0:
            matches.append((-score, slug))
    ranked = sorted(matches)
    if not ranked:
        return "unsupported", []
    top = ranked[0][0]
    choices = [enabled[slug] for negative, slug in ranked[:limit] if negative <= top / 3]
    ambiguous = len(ranked) > 1 and ranked[1][0] <= top * 0.85
    return ("ambiguous" if ambiguous else "matched"), choices


def search(
    query: str,
    age_years: float | None,
    limit: int,
    population: str | None = None,
    *,
    include_specialist: bool = False,
) -> list[Method]:
    return discover(query, age_years, limit, population, include_specialist=include_specialist)[1]
