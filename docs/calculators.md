# Calculator index

Generated for BioMathKit 3.1.0 from the registered methods and [OpenAPI](openapi.json).

The ten [specialist calculations](api/specialist.md) require explicit opt-in. The default OpenAPI schema and offline explorer cover the standard catalog.

[HTTP guide](api.md) · [Scientific conventions](methods.md) · [Bibliography](references.md)

## Agents

| Calculator | Method | Population |
|---|---|---|
| [fhir-observation](api/agents.md#fhir-observation) | r4-lab-import | all |
| [verify-answer](api/agents.md#verify-answer) | structured-replay | all |

## Anthropometry

| Calculator | Method | Population |
|---|---|---|
| [bmi](api/anthropometry.md#bmi) | quetelet | adult |
| [body-adiposity-index](api/anthropometry.md#body-adiposity-index) | bergman | adult |
| [body-fat](api/anthropometry.md#body-fat) | hodgdon-beckett-siri | adult |
| [body-shape](api/anthropometry.md#body-shape) | absi-bri-conicity | adult |
| [body-surface-area](api/anthropometry.md#body-surface-area) | mosteller | all |
| [fat-free-mass-index](api/anthropometry.md#fat-free-mass-index) | ffmi | adult |
| [lean-body-mass](api/anthropometry.md#lean-body-mass) | boer | adult |
| [reference-weight](api/anthropometry.md#reference-weight) | devine | adult |
| [waist-ratios](api/anthropometry.md#waist-ratios) | circumference-ratios | all |

## Assessment

| Calculator | Method | Population |
|---|---|---|
| [nutrient-adequacy](api/assessment.md#nutrient-adequacy) | recorded-intake | all |
| [supplement-exposure](api/assessment.md#supplement-exposure) | daily-exposure | all |

## Cardiovascular

| Calculator | Method | Population |
|---|---|---|
| [ankle-brachial-index](api/cardiovascular.md#ankle-brachial-index) | aha-abi | all |
| [aortic-valve-area](api/cardiovascular.md#aortic-valve-area) | continuity | all |
| [blood-pressure](api/cardiovascular.md#blood-pressure) | bp-category | all |
| [framingham-cvd](api/cardiovascular.md#framingham-cvd) | general-cvd-2008 | adult |
| [framingham-heart-age](api/cardiovascular.md#framingham-heart-age) | framingham-risk-age-2008 | adult |
| [heart-rate-variability](api/cardiovascular.md#heart-rate-variability) | time-domain | all |
| [qtc](api/cardiovascular.md#qtc) | qt-correction | all |
| [six-minute-walk](api/cardiovascular.md#six-minute-walk) | enright-sherrill | adult |
| [target-heart-rate](api/cardiovascular.md#target-heart-rate) | heart-rate-intensity | adult |

## Chemistry

| Calculator | Method | Population |
|---|---|---|
| [anion-gap](api/chemistry.md#anion-gap) | sodium-only | all |
| [apolipoprotein-ratio](api/chemistry.md#apolipoprotein-ratio) | apo-b-a1 | all |
| [apri](api/chemistry.md#apri) | ast-platelet-ratio | adult |
| [fib-4](api/chemistry.md#fib-4) | fibrosis-4 | adult |
| [glucose-management-indicator](api/chemistry.md#glucose-management-indicator) | bergenstal-2018 | adult |
| [iron-panel](api/chemistry.md#iron-panel) | transferrin-saturation | all |
| [protein-panel](api/chemistry.md#protein-panel) | albumin-globulin | all |
| [red-cell-indices](api/chemistry.md#red-cell-indices) | wintrobe-indices | all |
| [serum-osmolality](api/chemistry.md#serum-osmolality) | ucsf-osmolality | all |
| [white-cell-differential](api/chemistry.md#white-cell-differential) | absolute-differential | all |

## Conversion

| Calculator | Method | Population |
|---|---|---|
| [concentration](api/conversion.md#concentration) | si-conversion | all |
| [salt-sodium](api/conversion.md#salt-sodium) | nacl | all |

## Diaries

| Calculator | Method | Population |
|---|---|---|
| [dietary-change](api/diaries.md#dietary-change) | daily-mean-change | all |
| [energy-balance](api/diaries.md#energy-balance) | recorded-energy | all |
| [nutrient-gaps](api/diaries.md#nutrient-gaps) | recorded-gaps | all |
| [protein-distribution](api/diaries.md#protein-distribution) | protein-shares | all |
| [supplement-schedule](api/diaries.md#supplement-schedule) | scheduled-exposure | all |

## Diet

| Calculator | Method | Population |
|---|---|---|
| [caffeine-exposure](api/diet.md#caffeine-exposure) | efsa-2015 | all |
| [fiber-density](api/diet.md#fiber-density) | nnr-2023 | all |
| [fruit-vegetable-intake](api/diet.md#fruit-vegetable-intake) | who-2023 | all |
| [glycemic-load](api/diet.md#glycemic-load) | glucose-scale | all |
| [healthy-eating-index](api/diet.md#healthy-eating-index) | hei-2020 | all |
| [healthy-eating-index-toddler](api/diet.md#healthy-eating-index-toddler) | hei-toddlers-2020 | pediatric |
| [nordic-diet-adherence](api/diet.md#nordic-diet-adherence) | nnr-2023 | adult |
| [protein-requirement](api/diet.md#protein-requirement) | efsa-pri | all |
| [who-diet-adherence](api/diet.md#who-diet-adherence) | who-components | all |

## Energy

| Calculator | Method | Population |
|---|---|---|
| [energy-requirement](api/energy.md#energy-requirement) | dri-2023 | all |
| [resting-energy](api/energy.md#resting-energy) | resting-energy-regression | adult |
| [resting-energy-ffm](api/energy.md#resting-energy-ffm) | cunningham-1991 | adult |
| [tdee](api/energy.md#tdee) | fao-pal | adult |

## Food

| Calculator | Method | Population |
|---|---|---|
| [cooking-yield](api/food.md#cooking-yield) | mass-yield | all |
| [edible-portion](api/food.md#edible-portion) | edible-fraction | all |
| [food-label-energy](api/food.md#food-label-energy) | eu-annex-xiv | all |
| [food-portion](api/food.md#food-portion) | edible-weight | all |
| [food-substitution](api/food.md#food-substitution) | portion-delta | all |
| [meal-nutrients](api/food.md#meal-nutrients) | edible-meal | all |
| [nutrient-conversion](api/food.md#nutrient-conversion) | nutrient-equivalents | all |
| [nutrient-coverage](api/food.md#nutrient-coverage) | mass-coverage | all |
| [nutrient-density](api/food.md#nutrient-density) | edible-density | all |
| [nutrient-retention](api/food.md#nutrient-retention) | true-retention | all |
| [portion-conversion](api/food.md#portion-conversion) | mass-equivalents | all |
| [recipe-nutrients](api/food.md#recipe-nutrients) | recipe-yield | all |

## Growth

| Calculator | Method | Population |
|---|---|---|
| [bmi-for-age](api/growth.md#bmi-for-age) | bmi-lms | pediatric |
| [head-circumference-for-age](api/growth.md#head-circumference-for-age) | who-lms | pediatric |
| [height-for-age](api/growth.md#height-for-age) | who-lms | pediatric |
| [weight-for-age](api/growth.md#weight-for-age) | who-lms | pediatric |
| [weight-for-length-height](api/growth.md#weight-for-length-height) | who-lms | pediatric |

## Laboratory

| Calculator | Method | Population |
|---|---|---|
| [lab-conversion](api/laboratory.md#lab-conversion) | analyte-units | all |
| [lab-panel](api/laboratory.md#lab-panel) | panel-units | all |

## Lifestyle

| Calculator | Method | Population |
|---|---|---|
| [caffeine-timing](api/lifestyle.md#caffeine-timing) | pre-bed-window | all |
| [dietary-intake-summary](api/lifestyle.md#dietary-intake-summary) | recorded-days | all |
| [glucose-monitoring](api/lifestyle.md#glucose-monitoring) | duration-weighted | all |
| [physical-activity-adherence](api/lifestyle.md#physical-activity-adherence) | who-2020 | all |
| [sleep-regularity-index](api/lifestyle.md#sleep-regularity-index) | sri | all |
| [sleep-variability](api/lifestyle.md#sleep-variability) | circular-clock | all |

## Longevity

| Calculator | Method | Population |
|---|---|---|
| [frailty-index](api/longevity.md#frailty-index) | deficit-accumulation | adult |
| [kdm](api/longevity.md#kdm) | klemera-doubal | adult |
| [phenoage](api/longevity.md#phenoage) | phenoage-090165 | adult |

## Metabolism

| Calculator | Method | Population |
|---|---|---|
| [ada-risk](api/metabolism.md#ada-risk) | ada-seven-item | adult |
| [estimated-average-glucose](api/metabolism.md#estimated-average-glucose) | adag | adult |
| [findrisc](api/metabolism.md#findrisc) | finnish-eight-item | adult |
| [friedewald](api/metabolism.md#friedewald) | friedewald-1972 | adult |
| [homa1](api/metabolism.md#homa1) | matthews-homa1 | adult |
| [lipid-panel](api/metabolism.md#lipid-panel) | lipid-panel | all |
| [lipid-ratios](api/metabolism.md#lipid-ratios) | lipid-ratios | all |
| [metabolic-criteria](api/metabolism.md#metabolic-criteria) | harmonized-2009 | adult |
| [quicki](api/metabolism.md#quicki) | katz | adult |

## Nutrition

| Calculator | Method | Population |
|---|---|---|
| [dietary-reference](api/nutrition.md#dietary-reference) | dri-tables | all |
| [efsa-water](api/nutrition.md#efsa-water) | efsa-total-water-2010 | all |
| [free-sugars](api/nutrition.md#free-sugars) | who-free-sugars | all |
| [macronutrients](api/nutrition.md#macronutrients) | general-atwater | all |
| [meal-energy](api/nutrition.md#meal-energy) | general-atwater | all |

## Optimization

| Calculator | Method | Population |
|---|---|---|
| [diet-optimization](api/optimization.md#diet-optimization) | bounded-diet | all |
| [meal-plan-optimization](api/optimization.md#meal-plan-optimization) | bounded-meals | all |

## Prevention

| Calculator | Method | Population |
|---|---|---|
| [body-composition-change](api/prevention.md#body-composition-change) | two-compartment-change | adult |
| [home-blood-pressure](api/prevention.md#home-blood-pressure) | nice-ng136-1.2.7 | adult |
| [pregnancy-dates](api/prevention.md#pregnancy-dates) | obstetric-calendar | all |
| [pressure-summary](api/prevention.md#pressure-summary) | resting-map | adult |
| [weight-at-bmi](api/prevention.md#weight-at-bmi) | inverse-bmi | adult |
| [weight-trend](api/prevention.md#weight-trend) | dated-weight | adult |

## Recovery

| Calculator | Method | Population |
|---|---|---|
| [energy-availability](api/recovery.md#energy-availability) | ioc-ea | adult |
| [met-expenditure](api/recovery.md#met-expenditure) | conventional-met | adult |
| [one-rep-max](api/recovery.md#one-rep-max) | brzycki | adult |
| [rockport-vo2max](api/recovery.md#rockport-vo2max) | rockport-relative | adult |
| [sleep-duration](api/recovery.md#sleep-duration) | cdc-sleep | all |
| [sleep-efficiency](api/recovery.md#sleep-efficiency) | time-in-bed | all |
| [sleep-midpoints](api/recovery.md#sleep-midpoints) | social-jetlag | all |
| [sweat-rate](api/recovery.md#sweat-rate) | exercise-fluid-balance | adult |

## Renal

| Calculator | Method | Population |
|---|---|---|
| [egfr](api/renal.md#egfr) | ckd-epi-2021 | adult |
| [egfr-u25](api/renal.md#egfr-u25) | ckid-u25 | all |
| [urine-acr](api/renal.md#urine-acr) | spot-uacr | all |

## Specialist

| Calculator | Method | Population |
|---|---|---|
| [absolute-egfr](api/specialist.md#absolute-egfr) | deindex-mosteller | adult |
| [acid-base-gaps](api/specialist.md#acid-base-gaps) | figge-delta | adult |
| [adjusted-nutrition-weight](api/specialist.md#adjusted-nutrition-weight) | espen-omm-2026 | adult |
| [cha2ds2-va](api/specialist.md#cha2ds2-va) | esc-af-2024 | adult |
| [cha2ds2-vasc](api/specialist.md#cha2ds2-vasc) | cha2ds2-vasc | adult |
| [fena](api/specialist.md#fena) | fractional-sodium | adult |
| [framingham-hard-chd](api/specialist.md#framingham-hard-chd) | fhs-hard-chd | adult |
| [has-bled](api/specialist.md#has-bled) | acc-af-2023 | adult |
| [hillier-sodium](api/specialist.md#hillier-sodium) | hillier-1999 | adult |
| [qtc-rautaharju](api/specialist.md#qtc-rautaharju) | rautaharju-2014 | adult |

## Supplements

| Calculator | Method | Population |
|---|---|---|
| [daily-intake](api/supplements.md#daily-intake) | mass-per-body-weight | all |
| [mineral-equivalents](api/supplements.md#mineral-equivalents) | stoichiometric-mass | all |

## Trends

| Calculator | Method | Population |
|---|---|---|
| [measurement-trend](api/trends.md#measurement-trend) | dated-observations | all |
| [reference-change](api/trends.md#reference-change) | symmetric-rcv-95 | all |
