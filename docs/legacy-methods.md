# Evidence review of legacy health calculators

Reviewed 28 December 2026. This covers the 31 legacy MCP metric names still requested after the first migration, plus the separate wrist-based body-frame endpoint. The old names identify requests only. They are not aliases for the new APIs.

**Three additions qualify, each for a specific purpose.** The review compared the actual equations and inputs with primary publications, independent evaluations and worked examples. For a prediction we looked for evaluation against measured outcomes. For a table or transformation we checked the published convention against another source. Such a check establishes reproducibility of the number only. It cannot establish individual benefit or clinical validity of this software.

## New calculations

### Resting energy from fat-free mass

`katch_mcardle_bmr` → [`resting-energy-ffm`](api/energy.md#resting-energy-ffm). The legacy coefficients match [Cunningham 1991](https://doi.org/10.1093/ajcn/54.6.963). The result estimates **resting** expenditure in adults. Require fat-free mass in kg or paired weight and body fat percentage. Keep full precision. Do not equate this output to measured basal metabolism or total daily energy needs.

- [Iraki et al.](https://pubmed.ncbi.nlm.nih.gov/34931931/) compared this equation with indirect calorimetry in 26 healthy young adults. A measured-to-predicted ratio of 1.00 ± 0.12 shows why agreement of the group mean leaves uncertainty for an individual. [An athlete meta-analysis](https://pubmed.ncbi.nlm.nih.gov/37632665/) also distinguishes group accuracy from individual precision.
- The [ACE example](https://www.acefitness.org/certifiednewsarticle/2882/resting-metabolic-rate-best-ways-to-measure-it-and-raise-it-too/) gives 1,925 kcal/day at 72 kg fat-free mass. The tests reproduce that value after rounding, both directly and from 80 kg and 10% body fat. The unrounded value is 1,925.2 kcal/day.

### Cardiovascular risk expressed in years

`heart_age` → [`framingham-heart-age`](api/cardiovascular.md#framingham-heart-age). Discard the old shortcut of adding a difference in coronary risk points to chronological age. [D’Agostino et al.](https://pubmed.ncbi.nlm.nih.gov/18212285/) define a same-sex reference profile for **general cardiovascular disease**. [Marma and Lloyd-Jones](https://doi.org/10.1161/CIRCULATIONAHA.108.835470) independently solved the continuous model for age. Matching linear predictors avoids rounding the risk before inversion.

For ages 30–74 without prior CVD, show absolute ten-year risk alongside the equivalent age. The reference profile has untreated systolic pressure 125 mmHg, total cholesterol 180 and HDL 45 mg/dL, no smoking and no diabetes. The published communication scale extends through 80. The API warns when the displayed age exceeds 74 and gives a bound alone outside 30–80.

| Independent example | Risk at published precision | Equivalent age |
|---|---:|---:|
| Male, 45, total 160, HDL 58, untreated SBP 110, no smoking or diabetes | 3.1% | 37 |
| Female, 55, total 160, HDL 68, untreated SBP 110, no smoking or diabetes | 2.4% | 39 |
| Male, 45, total 240, HDL 38, treated SBP 150, smoking and diabetes | 46.8% | Over 80 |
| Female, 55, total 240, HDL 48, treated SBP 150, smoking and diabetes | 42.7% | Over 80 |

**One published rounding discrepancy.** With the same low-risk male profile at age 74, page 388 reports 60 years. The [Framingham primary model coefficients](https://www.framinghamheartstudy.org/fhs-for-researchers/fhs-risk-functions/cardiovascular-disease-10-year-risk/) give 60.50878 years, or 61 to the nearest year. The code uses those coefficients and retains the same rounding rule for every profile. The reason for the difference is unknown.

The [separate comparison](../scripts/verify_heart_age.py) fetched the publisher’s tables and calculated forward risks using 42-digit decimal arithmetic. It compared each risk with reference risks at the half-year boundaries. Across 2,880 synthetic profiles all age bands and reported ages matched. The largest absolute difference in risk was below 0.000000000001 percentage points.

This is a way to present modeled risk. It cannot measure arterial aging. [External validation](https://pmc.ncbi.nlm.nih.gov/articles/PMC10326687/) found poor calibration in a Malaysian population. [A systematic review](https://pmc.ncbi.nlm.nih.gov/articles/PMC8663444/) found limited evidence for an advantage over communicating absolute risk. Do not use this scale to select treatment.

### Total water reference

`daily_water_intake` → [`efsa-water`](api/nutrition.md#efsa-water). Reject the old weight, activity, climate and exercise multipliers. [Water turnover research](https://doi.org/10.1126/science.abm8668) measures a different quantity. The [EFSA opinion](https://doi.org/10.2903/j.efsa.2010.1459) gives population adequate intakes for moderate temperature and activity. Total water includes food moisture and all drinks. This value cannot tell someone how much plain water to drink.

[NNR 2023](https://pub.norden.org/nord2023-003/fluid-and-water-balance.html) adopts the EFSA values. We use its independently published table as a numerical cross-check, with both sexes tested at every completed month from age 2 through 124. Infant ranges are excluded. [Zhou et al.](https://doi.org/10.1186/s12884-019-2301-z) report the EFSA pregnancy and lactation totals and discuss their theoretical basis. Their survey did not validate those increments. The API restricts these stages to females aged 18–50 and marks the assumption. For US/Canada use the total water row of [`dietary-reference`](api/nutrition.md#dietary-reference).

## Existing coverage and exclusions

The table covers the other 28 MCP names. A related method requires its own inputs and has its own interpretation. There is no automatic conversion from a rejected score.

| Legacy name | Decision and evidence |
|---|---|
| `body_fat_percentage`, `us_navy_body_fat_updated`, `body_fat_percentage_updated` | Use [`body-fat`](api/anthropometry.md#body-fat) only for the specified Navy tape protocol. [External comparison](https://pubmed.ncbi.nlm.nih.gov/8437737/) found errors at the extremes. No separate verified updated formula or justification for clipping results. |
| `adjusted_body_weight` | The [40% correction](https://pubmed.ncbi.nlm.nih.gov/24023540/) was studied for a specific drug application. The existing opt-in [ESPEN nutrition calculation](api/specialist.md#adjusted-nutrition-weight) has different eligibility and coefficients. |
| `ponderal_index`, `geriatric_bmi`, `body_composition_index` | Exclude the suggested adult ponderal range, universal older-adult BMI bands and unverified composite. [Adolescent tri-ponderal evidence](https://pubmed.ncbi.nlm.nih.gov/28505241/) and an [older-adult mortality review](https://pubmed.ncbi.nlm.nih.gov/24452240/) do not validate universal adult categories. No independent validation found for the specific muscle, fat, height and weight formula. |
| `daily_caloric_needs` | Use the [2023 energy equations](api/energy.md#energy-requirement) or [explicit FAO PAL](api/energy.md#tdee) for the corresponding question. Keep the two activity scales separate. |
| `fiber_intake`, `carbohydrate_intake`, `fat_intake`, `daily_vitamins`, `micronutrient_requirements` | Use [`dietary-reference`](api/nutrition.md#dietary-reference) and [`nutrient-adequacy`](api/assessment.md#nutrient-adequacy) with the verified DRI data. The old age cutoffs and nutrient defaults can disagree with [Health Canada](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables.html) and the [National Academies summary](https://www.ncbi.nlm.nih.gov/books/NBK545442/). |
| `simple_sugar_intake`, `keto_macronutrients`, `net_carbs` | [WHO thresholds](https://www.who.int/tools/elena/interventions/free-sugars-adults-ncds) concern free sugars. Use [`macronutrients`](api/nutrition.md#macronutrients) for an explicit split. [Ketogenic protocols vary](https://pmc.ncbi.nlm.nih.gov/articles/PMC8610544/). [ADA guidance](https://diabetes.org/food-nutrition/understanding-carbs/get-to-know-carbs) cautions against subtracting all fiber and polyols. |
| `diabetes_risk`, `insulin_sensitivity_index` | Reject the simplified five-point screen and the fasting-only 10,000 divided by glucose times insulin shortcut. [FINDRISC performance varies](https://pmc.ncbi.nlm.nih.gov/articles/PMC6887494/). Use [named questionnaires or fasting indices](api/metabolism.md) with their required inputs. [Matsuda](https://doi.org/10.2337/diacare.22.9.1462) requires glucose challenge data. [Independent clamp comparisons](https://pubmed.ncbi.nlm.nih.gov/24891021/) cannot justify substitution. |
| `fitness_age`, `biological_age` | [Heart-rate research](https://pubmed.ncbi.nlm.nih.gov/14624296/) evaluated oxygen uptake. No validation found for the additional conversion into years. Keep the distinct [PhenoAge and KDM](api/longevity.md) methods separate. |
| `hale`, `life_gain`, `lifestyle_score` | [WHO HALE](https://cdn.who.int/media/docs/default-source/gho-documents/metadata/hale-metadata.pdf) uses population data. [US](https://pubmed.ncbi.nlm.nih.gov/29712712/) and [Chinese](https://pubmed.ncbi.nlm.nih.gov/35926549/) cohorts estimated population differences. They do not support assigning a fixed number of years to each habit or an individual health rating. |
| `sleep_quality`, `stress_level`, `recovery_score`, `wellness_index`, `sports_performance` | No independent validation found for the exact combined weights or cutoffs. The [Pittsburgh Sleep Quality Index](https://pubmed.ncbi.nlm.nih.gov/2748771/), [perceived stress scales](https://pmc.ncbi.nlm.nih.gov/articles/PMC8063511/) and [sport recovery research](https://pubmed.ncbi.nlm.nih.gov/29345524/) use distinct instruments or protocols. Report measured components separately. |

## Wrist-based frame size

Retire the separate `body_frame` call without a replacement category. A [comparison in 249 adults](https://pubmed.ncbi.nlm.nih.gov/10883299/) found substantial differences between wrist and elbow classifications. In [300 older adults](https://pubmed.ncbi.nlm.nih.gov/8417093/) the height-to-wrist method agreed with elbow breadth in fewer than half. Elbow breadth is another proxy. Neither comparison establishes a universal frame class or justifies adjusting nutrition or weight targets from wrist circumference.

## Reproduce the checks

Use the [independent examples and boundary tests](../tests/test_validated_methods.py) with `python -m pytest -q tests/test_validated_methods.py`. The [transport suite](../tests/test_transports.py) exercises the same inputs through Python, CLI, HTTP and MCP. Run `python -m scripts.verify_heart_age` to repeat the online table comparison. The new methods themselves run offline. The full catalog suite needs the [verified reference files](methods.md#optional-reference-files).
