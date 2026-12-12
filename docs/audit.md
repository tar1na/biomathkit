# Migration and audit register

Each row maps the old interface to a calculator ID or records why it was removed. A mapping does not imply identical inputs or outputs. GET /v1/activity-levels replaces the legacy activity list with separate FAO and DRI categories. See the [method catalog](index.html) and [implementation](../biomathkit/calculators).

## REST (78)

| Original | BioMathKit | Decision |
|---|---|---|
| `/anthropometric/bmi` | bmi | CDC adult bands on full precision. Remove unsourced geriatric thresholds. |
| `/anthropometric/body-fat-percentage` | body-fat | One Navy density calculation with explicit measurement landmarks and no clamping. |
| `/anthropometric/fat-free-mass-index` | fat-free-mass-index | Report raw FFMI with independently supplied body fat. |
| `/anthropometric/ideal-body-weight` | reference-weight | Devine above five feet. No dosing advice. |
| `/anthropometric/waist-to-hip-ratio` | waist-ratios | Explicit cm. Optional age-specific NICE waist-to-height bands. |
| `/anthropometric/adjusted-body-weight` | retired | Fixed correction inappropriate without a specific indication and cohort. |
| `/anthropometric/body-adiposity-index` | body-adiposity-index | Bergman hip in cm and stature in metres. |
| `/anthropometric/body-frame-size-index` | retired | Approximate universal wrist thresholds. |
| `/anthropometric/a-body-shape-index` | body-shape | Return the three distinct indices once. Fix units and geometry. |
| `/anthropometric/body-roundness-index` | body-shape | Return the three distinct indices once. Fix units and geometry. |
| `/anthropometric/ponderal-index` | retired | Ambiguous adult versus neonatal scaling. Use age-specific growth references. |
| `/anthropometric/lean-body-mass` | lean-body-mass | Boer equation with physical domain check. |
| `/anthropometric/body-surface-area` | body-surface-area | Mosteller, centimetres and kilograms. |
| `/anthropometric/waist-to-height-ratio` | waist-ratios | Explicit cm. Optional age-specific NICE waist-to-height bands. |
| `/anthropometric/body-shape-index` | body-shape | Return the three distinct indices once. Fix units and geometry. |
| `/anthropometric/conicity-index` | body-shape | Return the three distinct indices once. Fix units and geometry. |
| `/anthropometric/body-composition-index` | retired | No source for combined muscle, fat and size scaling. |
| `/anthropometric/geriatric-bmi` | bmi | CDC adult bands on full precision. Remove unsourced geriatric thresholds. |
| `/cardiovascular/target-heart-rate` | target-heart-rate | Use measured or predicted maximum and explicit reserve or maximum intensity ranges. |
| `/cardiovascular/corrected-qt-interval` | qtc | Single RR input and explicit ms for four equations. |
| `/cardiovascular/heart-age` | framingham-cvd | Primary prevention risk only. The published reference profile was verified. Vascular age remains outside this release. |
| `/cardiovascular/ankle-brachial-index` | ankle-brachial-index | Higher arterial pressure in the specified leg and higher arm. |
| `/cardiovascular/aortic-valve-area` | aortic-valve-area | Continuity equation with explicit dimensions. |
| `/cardiovascular/blood-pressure-classification` | blood-pressure | Separate pediatric and adult standards. Classify readings only. |
| `/cardiovascular/heart-rate-variability` | heart-rate-variability | Keep three indices with distinct units. Remove universal categories. |
| `/cardiovascular/six-minute-walk-test` | six-minute-walk | Apply Enright equations within reference ages. |
| `/endocrine/diabetes-risk` | ada-risk | Arithmetic scoring only, using structured inputs. See the original form for collection. |
| `/endocrine/diabetes-risk-findrisc` | findrisc | Arithmetic scoring only, using structured inputs. See the original form for collection. |
| `/endocrine/estimated-average-glucose` | estimated-average-glucose | ADAG, separate published regressions. |
| `/endocrine/quicki-index` | quicki | Base 10 logarithms and fasting units. |
| `/endocrine/homa-ir` | homa1 | Unrounded shared IR. Undefined beta below or at the denominator threshold. |
| `/endocrine/insulin-sensitivity-index` | homa1 | Unrounded shared IR. Undefined beta below or at the denominator threshold. |
| `/endocrine/homa-beta` | homa1 | Unrounded shared IR. Undefined beta below or at the denominator threshold. |
| `/endocrine/metabolic-syndrome-criteria` | metabolic-criteria | Require population waist threshold and treatment data. |
| `/lipids/ldl-calculator` | lipid-panel | Explicit Martin–Hopkins, Sampson or fasting Friedewald. Remove the unsupported Wilson factor. |
| `/lipids/cholesterol-converter` | concentration | Shared reciprocal conversion factors. |
| `/lipids/cholesterol-ratio` | lipid-ratios | Return non-HDL from measured total and HDL independently of LDL estimation. |
| `/lipids/vldl-calculator` | lipid-panel | Explicit Martin–Hopkins, Sampson or fasting Friedewald. Remove the unsupported Wilson factor. |
| `/lipids/triglycerides-converter` | concentration | Shared reciprocal conversion factors. |
| `/lipids/triglycerides-ratio` | lipid-ratios | Return non-HDL from measured total and HDL independently of LDL estimation. |
| `/longevity/life-gain` | retired | No extrapolation of Li cohort averages to individual years gained. |
| `/longevity/fitness-age` | retired | Unsupported chain of estimates and interpolated percentiles. |
| `/longevity/phenotypic-age` | phenoage | Explicit blood biomarker units and versioned log-domain transformation. |
| `/longevity/frailty-index` | frailty-index | Observed deficit scores only. Remove generic cutoffs. |
| `/longevity/health-adjusted-life-expectancy` | retired | Self-rating multiplier is not a Sullivan life table. |
| `/longevity/kdm-biological-age` | kdm | Require actual fitted coefficients. Remove the PhenoAge alias. |
| `/longevity/biological-age` | phenoage | Explicit blood biomarker units and versioned log-domain transformation. |
| `/longevity/hale` | retired | Self-rating multiplier is not a Sullivan life table. |
| `/longevity/lifestyle-score` | retired | No extrapolation of Li cohort averages to individual years gained. |
| `/longevity/kdm-age` | kdm | Require actual fitted coefficients. Remove the PhenoAge alias. |
| `/metabolic/bmr` | resting-energy | Name the equation and return one resting estimate. |
| `/metabolic/daily-caloric-needs` | energy-requirement | Replace ad hoc multipliers with DRI 2023 age and activity equations. |
| `/metabolic/daily-water-intake` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `/metabolic/tdee` | tdee | Adult BMR and explicit FAO PAL. Use energy-requirement for age-specific DRI models. |
| `/metabolic/estimated-energy-requirement` | energy-requirement | Replace ad hoc multipliers with DRI 2023 age and activity equations. |
| `/metabolic/basal-energy-expenditure` | resting-energy | Name the equation and return one resting estimate. |
| `/metabolic/resting-metabolic-rate` | resting-energy | Name the equation and return one resting estimate. |
| `/metabolic/katch-mcardle-bmr` | retired | Coefficients identified in Cunningham 1991. An FFM equation remains outside this release. |
| `/metabolic/maintenance-calories` | energy-requirement | Replace ad hoc multipliers with DRI 2023 age and activity equations. |
| `/nutrition/macronutrient-distribution` | macronutrients | Caller-specified split only. No universal ketogenic prescription. |
| `/nutrition/keto-macronutrients` | macronutrients | Caller-specified split only. No universal ketogenic prescription. |
| `/nutrition/fiber-intake` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `/nutrition/daily-vitamins` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `/nutrition/carbohydrate-intake` | dietary-reference | DRI reference ranges in percentages and grams with WHO fat limits where applicable. |
| `/nutrition/fat-intake` | dietary-reference | DRI reference ranges in percentages and grams with WHO fat limits where applicable. |
| `/nutrition/protein-intake` | dietary-reference | DRI reference ranges in percentages and grams with WHO fat limits where applicable. |
| `/nutrition/net-carbs` | retired | Universal sugar alcohol subtraction unsupported. |
| `/nutrition/meal-calories` | meal-energy | General Atwater factors. |
| `/nutrition/simple-sugar-intake` | free-sugars | WHO thresholds specifically concern free sugars. |
| `/nutrition/weight-watchers-points` | retired | Unofficial proprietary score approximation. |
| `/nutrition/micronutrient-requirements` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `/conversion/blood-sugar-converter` | concentration | Shared reciprocal conversion factors. |
| `/conversion/sodium-salt-conversion` | salt-sodium | Use sodium chloride mass ratio. |
| `/specialized/sleep-quality` | retired | No defensible source for the scoring weights. |
| `/specialized/stress-level` | retired | No defensible source for the scoring weights. |
| `/specialized/recovery-score` | retired | No defensible source for the scoring weights. |
| `/specialized/wellness-index` | retired | No defensible source for the scoring weights. |
| `/specialized/sports-performance` | retired | No defensible source for the scoring weights. |

## MCP (66)

| Original | BioMathKit | Decision |
|---|---|---|
| `calculate_bmi` | bmi | CDC adult bands on full precision. Remove unsourced geriatric thresholds. |
| `calculate_body_fat_percentage` | body-fat | One Navy density calculation with explicit measurement landmarks and no clamping. |
| `calculate_fat_free_mass_index` | fat-free-mass-index | Report raw FFMI with independently supplied body fat. |
| `calculate_ideal_body_weight` | reference-weight | Devine above five feet. No dosing advice. |
| `calculate_adjusted_body_weight` | retired | Fixed correction inappropriate without a specific indication and cohort. |
| `calculate_body_adiposity_index` | body-adiposity-index | Bergman hip in cm and stature in metres. |
| `calculate_body_frame_size_index` | retired | Approximate universal wrist thresholds. |
| `calculate_a_body_shape_index` | body-shape | Return the three distinct indices once. Fix units and geometry. |
| `calculate_body_roundness_index` | body-shape | Return the three distinct indices once. Fix units and geometry. |
| `calculate_ponderal_index` | retired | Ambiguous adult versus neonatal scaling. Use age-specific growth references. |
| `calculate_lean_body_mass` | lean-body-mass | Boer equation with physical domain check. |
| `calculate_body_surface_area` | body-surface-area | Mosteller, centimetres and kilograms. |
| `calculate_geriatric_bmi` | bmi | CDC adult bands on full precision. Remove unsourced geriatric thresholds. |
| `calculate_bmr` | resting-energy | Name the equation and return one resting estimate. |
| `calculate_daily_caloric_needs` | energy-requirement | Replace ad hoc multipliers with DRI 2023 age and activity equations. |
| `calculate_daily_water_intake` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `calculate_estimated_energy_requirement` | energy-requirement | Replace ad hoc multipliers with DRI 2023 age and activity equations. |
| `calculate_total_daily_energy_expenditure` | tdee | Adult BMR and explicit FAO PAL. Use energy-requirement for age-specific DRI models. |
| `calculate_basal_energy_expenditure` | resting-energy | Name the equation and return one resting estimate. |
| `calculate_total_energy_expenditure` | tdee | Adult BMR and explicit FAO PAL. Use energy-requirement for age-specific DRI models. |
| `calculate_katch_mcardle_bmr` | retired | Coefficients identified in Cunningham 1991. An FFM equation remains outside this release. |
| `calculate_resting_metabolic_rate` | resting-energy | Name the equation and return one resting estimate. |
| `calculate_maintenance_calories` | energy-requirement | Replace ad hoc multipliers with DRI 2023 age and activity equations. |
| `calculate_macronutrient_distribution` | macronutrients | Caller-specified split only. No universal ketogenic prescription. |
| `calculate_keto_macronutrients` | macronutrients | Caller-specified split only. No universal ketogenic prescription. |
| `calculate_carbohydrate_intake` | dietary-reference | DRI reference ranges in percentages and grams with WHO fat limits where applicable. |
| `calculate_fat_intake` | dietary-reference | DRI reference ranges in percentages and grams with WHO fat limits where applicable. |
| `calculate_protein_intake` | dietary-reference | DRI reference ranges in percentages and grams with WHO fat limits where applicable. |
| `calculate_fiber_intake` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `calculate_net_carbs` | retired | Universal sugar alcohol subtraction unsupported. |
| `calculate_meal_calories` | meal-energy | General Atwater factors. |
| `calculate_simple_sugar_intake` | free-sugars | WHO thresholds specifically concern free sugars. |
| `calculate_weight_watchers_points` | retired | Unofficial proprietary score approximation. |
| `calculate_daily_vitamins` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `calculate_micronutrient_requirements` | dietary-reference | Official age and life-stage tables replace custom activity and climate multipliers. |
| `calculate_target_heart_rate` | target-heart-rate | Use measured or predicted maximum and explicit reserve or maximum intensity ranges. |
| `calculate_corrected_qt_interval` | qtc | Single RR input and explicit ms for four equations. |
| `calculate_ankle_brachial_index` | ankle-brachial-index | Higher arterial pressure in the specified leg and higher arm. |
| `calculate_aortic_valve_area` | aortic-valve-area | Continuity equation with explicit dimensions. |
| `calculate_six_minute_walk_test` | six-minute-walk | Apply Enright equations within reference ages. |
| `calculate_heart_age` | framingham-cvd | Primary prevention risk only. The published reference profile was verified. Vascular age remains outside this release. |
| `calculate_diabetes_risk` | ada-risk | Arithmetic scoring only, using structured inputs. See the original form for collection. |
| `calculate_diabetes_risk_findrisc` | findrisc | Arithmetic scoring only, using structured inputs. See the original form for collection. |
| `calculate_quicki_index` | quicki | Base 10 logarithms and fasting units. |
| `calculate_homa_ir` | homa1 | Unrounded shared IR. Undefined beta below or at the denominator threshold. |
| `calculate_estimated_average_glucose` | estimated-average-glucose | ADAG, separate published regressions. |
| `calculate_ldl_calculator` | lipid-panel | Explicit Martin–Hopkins, Sampson or fasting Friedewald. Remove the unsupported Wilson factor. |
| `calculate_vldl_calculator` | lipid-panel | Explicit Martin–Hopkins, Sampson or fasting Friedewald. Remove the unsupported Wilson factor. |
| `calculate_triglycerides_converter` | concentration | Shared reciprocal conversion factors. |
| `calculate_cholesterol_converter` | concentration | Shared reciprocal conversion factors. |
| `calculate_cholesterol_ratio` | lipid-ratios | Return non-HDL from measured total and HDL independently of LDL estimation. |
| `calculate_life_gain` | retired | No extrapolation of Li cohort averages to individual years gained. |
| `calculate_fitness_age` | retired | Unsupported chain of estimates and interpolated percentiles. |
| `calculate_phenotypic_age` | phenoage | Explicit blood biomarker units and versioned log-domain transformation. |
| `calculate_hale` | retired | Self-rating multiplier is not a Sullivan life table. |
| `calculate_lifestyle_score` | retired | No extrapolation of Li cohort averages to individual years gained. |
| `calculate_kdm_age` | kdm | Require actual fitted coefficients. Remove the PhenoAge alias. |
| `calculate_frailty_index` | frailty-index | Observed deficit scores only. Remove generic cutoffs. |
| `calculate_blood_sugar_converter` | concentration | Shared reciprocal conversion factors. |
| `calculate_sodium_salt_conversion` | salt-sodium | Use sodium chloride mass ratio. |
| `calculate_us_navy_body_fat` | body-fat | One Navy density calculation with explicit measurement landmarks and no clamping. |
| `calculate_us_army_body_fat` | retired | Mislabelled alias of Navy method. |
| `list_tools` | retired | Use native tool discovery and single calls. Remove simulations. |
| `stream_bmi` | retired | Use native tool discovery and single calls. Remove simulations. |
| `stream_target_heart_rate` | retired | Use native tool discovery and single calls. Remove simulations. |
| `ping_stream` | retired | Use native tool discovery and single calls. Remove simulations. |
