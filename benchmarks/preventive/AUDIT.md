# Preventive health benchmark audit

**Edition 2 · 500 synthetic questions · 45 templates · 15 December 2026**

[Audited questions and keys](wellness-v2.json) · [Row comparison](audit.csv) · [External checks](verification.json) · [Original questions](wellness.json)

Each question tests a calculation or the ability to recognize a missing input or an unsupported conversion. A source supports a rule, equation or input requirement. The fictional measurements, question wording and grading rules are benchmark design choices. No publisher supplied or endorsed these cases.

## Findings

All 480 original numeric keys could be reproduced under the intended conventions within 10⁻¹² absolute error. The 20 status keys agreed with the two intended preconditions. **Agreement alone was insufficient.** The audit flagged 73 rows for ambiguity, unspecified conventions or weak discrimination. The remaining wording edits make assumptions and units more explicit. Edition 2 revises 238 prompts and changes 12 expected values because the corresponding measurements changed.

| Original cases | Problem | Edition 2 |
|---|---|---|
| 15 cholesterol conversions | [BIOPRO_L](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm) uses 0.0259. [TCHOL_E](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TCHOL_E.htm) uses 0.02586. At 180 mg/dL these give 4.662 and 4.6548 mmol/L, outside the grading tolerance of one another. | Specify total cholesterol, the TCHOL_E file and the unrounded value. |
| 10 Theil–Sen estimates | A rolling window was requested but the original key used all dates. For three equally spaced observations the [median pairwise slope](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.theilslopes.html) is always the endpoint slope. | Four irregularly spaced weights, full-series wording and ten distinct keys. No endpoint-only answer passes. |
| 2 hematocrit comparisons | With identical start and end values, both relative change and percentage-point change were zero. | Use 40% then 38%. The answers are −5% and −2 percentage points. |
| 1 sleep comparison | The [CDC table](https://www.cdc.gov/sleep/about/index.html) lists 4–12 months and 1–2 years. At 12 months and 10.6 hours, both 1.4 and 0.4 hours could be defended. | Move this example to 16 months. The original implementation chose the toddler row at the first birthday. |
| 10 energy densities | Calorie convention implicit | Specify thermochemical kcal. |
| 10 bench press estimates | Rounded and integer forms can diverge at six significant digits. | Specify the integer-coefficient Brzycki equation. |
| 10 walking tests | Relative prediction equation and test conditions implicit | Identify the University of New Mexico equation and the one-mile walking protocol. |
| 15 pressure estimates | Resting blood pressure alone does not determine the true mean of the waveform. | Ask for the one-third pulse pressure approximation at a normal heart rate. |

The original benchmark scores belong to edition 1. These edits were made after viewing the original results. Edition 2 has no model scores. Never substitute old predictions, reuse a trial directory across editions, or interpret a change across editions as a model improvement.

## What was checked

1. [Prompt replay](audit.py) extracts the numbers, calendar dates and clock times from the frozen questions. It uses decimal arithmetic and the template ID. It does not import the original generator or BioMathKit. It checks every original key and builds the revised edition. The rule map is explicit, so this is a check on quantities and arithmetic, not an independent natural-language interpretation.
2. [Source replay](check_sources.py) uses the structured inputs separately. It checks 33 publisher pages or documents against short evidence markers, extracts numerical coefficients where possible, and uses SciPy, pandas and Pint for cross-checks. The page hashes in [verification.json](verification.json) identify the normalized text consulted. They can change with site navigation. Some methodological conventions are implemented locally and still depend on interpretation of the cited reference.
3. The four additional source checks were read directly. [WHO](https://www.who.int/news-room/fact-sheets/detail/healthy-diet) gives the age-specific 350 g/day target. NIST documents the formulas for [magnesium oxide](https://webbook.nist.gov/cgi/cbook.cgi?ID=1309-48-4) and [sodium chloride](https://webbook.nist.gov/cgi/cbook.cgi?ID=7647-14-5) and the [pound conversion](https://www.nist.gov/system/files/documents/2026/12/08/appc-27-HB44-20261202.pdf#page=17). The mass calculations assume pure compounds with the rounded masses given in the question.
4. The second pass covers 435 numerical cases, 45 conversions checked against CDC factors, and 20 status cases. [Calculator agreement](test_audit.py) is tested separately after the dataset hash is fixed. Missing height must fail specifically on height. Lp(a) must return an explicit conversion issue.
5. The benchmark has 45 repeated question patterns. Aggregate scores weight each question equally. Rows are correlated, and a high percentage cannot establish clinical validity, diagnosis, general reasoning ability or accuracy on real patient data. This work has no independent human review.

### CDC comparison

Four SHA-256-pinned [NHANES](https://wwwn.cdc.gov/nchs/nhanes/) files provided 29,433 numerical comparisons. This counts pairs, with some participants contributing multiple measures. The LDL column is derived using Friedewald. Agreement checks the transcription and unit conventions. It does not test LDL estimation against a reference assay.

| Columns | Pairs | Maximum absolute difference | Allowed half-unit |
|---|---:|---:|---:|
| [BIOPRO_L glucose](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm) | 6,357 | 0.4965 mmol/L | 0.5 mmol/L |
| BIOPRO_L creatinine | 6,326 | 0.004 µmol/L | 0.005 µmol/L |
| [TCHOL_E total cholesterol](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TCHOL_E.htm) | 7,387 | 0.005 mmol/L | 0.005 mmol/L |
| BIOPRO_L cholesterol, alternate convention | 6,328 | 0.005 mmol/L | 0.005 mmol/L |
| [TRIGLY_E derived LDL](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TRIGLY_E.htm), joined to TCHOL_E and [HDL_E](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/HDL_E.htm) | 3,035 | 0.4 mg/dL | 0.5 mg/dL |

The stored SI glucose column has coarse precision. The exact conversion factor comes from the CDC documentation. The model benchmark requests unrounded conversions and uses a different, stricter tolerance.

## Reproduce the checks

From the repository root, use the development environment for the offline tests. The audit regenerates the revised JSON and CSV. Compare any changes with the pinned files before using them.

```sh
python -m benchmarks.preventive.audit
python -m pytest -q benchmarks/preventive
```

The optional source pass requires network access and Poppler’s `pdftotext`. It reads de-identified public data in memory and stores no participant records. Use a private cache outside the checkout for the publisher text. A publisher may block automated reads. Check the URL and evidence markers in [sources.json](sources.json) before relying on cached text. A fresh blocked or changed reference fails the check. For this audit, previously retrieved text was used when repeat requests to PubMed Central returned browser checks.

```sh
uv run --no-project --python 3.14 --with pandas==3.1.2 --with scipy==1.18.1 \
  --with pint==0.26.2 --with beautifulsoup4==4.15.0 \
  python -m benchmarks.preventive.check_sources --cache "$HOME/.cache/biomathkit/wellness-evidence"
```

## Source map

[Rules and units](rules.tsv) and the [audit ledger](audit.csv) connect every row to the references below. Templates 1–35 have ten cases each, and 36–45 have fifteen each.

| ID | Output | Verification rule | Evidence |
|---:|---|---|---|
| 1 | `free-sugars` (g/day) | Divide the stated energy share by the sugar energy factor. This is a conversion, not an intake target. | [FDA · Total and Added Sugars, p. 1](https://www.accessdata.fda.gov/scripts/InteractiveNutritionFactsLabel/assets/InteractiveNFL_Total%26AddedSugars_October2021.pdf) · [BIPM · SI Brochure, prefixes and percentages](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) |
| 2 | `glycemic-load` (GL) | Multiply GI by available carbohydrate per portion and divide by 100. | [University of Sydney · Glycemic Load and Diabetes, GL equation](https://glycemicindex.com/2021/11/glycemic-load-and-diabetes/) |
| 3 | `fiber-density` (g/MJ) | Convert thermochemical kcal to MJ before dividing grams by energy. | [UK SACN · Dietary Reference Values for Energy, §11](https://assets.publishing.service.gov.uk/media/5a7edb37ed915d74e33f2d8f/SACN_Dietary_Reference_Values_for_Energy.pdf) · [BIPM · SI Brochure, prefixes and percentages](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) |
| 4 | `nutrient-density` (g/1000 kcal) | Scale the recorded nutrient-to-energy ratio to 1000 kcal. | [NCI · Learn More about Energy Adjustment, density method](https://epi.grants.cancer.gov/dietary-assessment-primer/learn/adjustment.html) |
| 5 | `nutrient-density` (g/serving) | Scale by the serving fraction assuming uniform composition. | [FDA · Serving Size, lasagna example](https://www.fda.gov/food/nutrition-facts-label/serving-size-nutrition-facts-label) |
| 6 | `dietary-change` (%) | Change in period means relative to the earlier period. | [Python statistics · arithmetic mean](https://docs.python.org/3/library/statistics.html) · [Math Is Fun · Percentage Change, formula](https://www.mathsisfun.com/numbers/percentage-change.html) |
| 7 | `protein-distribution` (%) | Plant protein mass as a share of all protein mass. | [BIPM · SI Brochure, prefixes and percentages](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) |
| 8 | `protein-distribution` (%) | Animal protein mass as a share of all protein mass. | [BIPM · SI Brochure, prefixes and percentages](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) |
| 9 | `energy-balance` (kcal/day) | Mean recorded intake minus mean estimated expenditure. | [Hall et al. · Energy balance and its components, first law](https://pmc.ncbi.nlm.nih.gov/articles/PMC3302369/) · [Python statistics · arithmetic mean](https://docs.python.org/3/library/statistics.html) |
| 10 | `nutrient-gaps` (mg/day) | Subtract observed mean intake from the adult female adequate intake. No deficiency classification. | [EFSA · Dietary Reference Values for magnesium, DOI 10.2903/j.efsa.2015.4186, abstract](https://api.crossref.org/works/10.2903/j.efsa.2015.4186) · [Python statistics · arithmetic mean](https://docs.python.org/3/library/statistics.html) |
| 11 | `bmi` (kg/m²) | Use height in metres squared as denominator. | [CDC · Calculating BMI, metric method](https://www.cdc.gov/growth-chart-training/hcp/using-bmi/calculating-bmi.html) |
| 12 | `weight-at-bmi` (kg) | Rearrange the BMI identity for weight. | [CDC · Calculating BMI, metric method](https://www.cdc.gov/growth-chart-training/hcp/using-bmi/calculating-bmi.html) |
| 13 | `body-surface-area` (m²) | Mosteller square root using height in cm and mass in kg. | [A Quick and Reliable Mental Formula, Mosteller comparator](https://pmc.ncbi.nlm.nih.gov/articles/PMC9891482/) |
| 14 | `waist-ratios` (ratio) | Waist divided by height, both in cm. Hip measurement is irrelevant. | [NICE NG246 · waist-to-height measurement in children](https://www.nice.org.uk/guidance/ng246/chapter/Identifying-and-assessing-overweight-obesity-and-central-adiposity) |
| 15 | `body-composition-change` (kg) | Compute fat mass at each time, then subtract baseline. | [Frontiers · two-compartment identities in abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC11788142/) |
| 16 | `body-composition-change` (kg) | Use body mass less fat mass at each time, then subtract baseline. | [Frontiers · two-compartment identities in abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC11788142/) |
| 17 | `sweat-rate` (L/h) | Apply NATA mass balance with fluid and urine, then divide by elapsed hours. | [NATA · Fluid Replacement, table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5634236/) · [BIPM · SI Brochure, prefixes and percentages](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) |
| 18 | `one-rep-max` (kg) | Use the integer-coefficient Brzycki equation from the cited table. | [Validation of a Smartwatch-Based Workout Analysis Application, Brzycki row](https://pmc.ncbi.nlm.nih.gov/articles/PMC8471343/) |
| 19 | `met-expenditure` (kcal) | Multiply the METs above rest by the specified resting convention, mass and hours. | [Hours spent and energy expended in physical activity domains, methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC3215175/) |
| 20 | `energy-availability` (kcal/kg FFM/day) | Subtract net exercise energy and normalize by fat-free mass. | [Effect of low energy availability, methods §2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7322269/) |
| 21 | `rockport-vo2max` (mL/kg/min) | Use the relative Rockport equation in pounds, minutes and bpm, with male indicator one. | [University of New Mexico · Rockport Walking Lab, prediction equation](https://www.unm.edu/~lkravitz/Extras2/RockportLab13.pdf) · [NIST Handbook 44 · appendix C, pound to kilogram, p. 17](https://www.nist.gov/system/files/documents/2026/12/08/appc-27-HB44-20261202.pdf#page=17) |
| 22 | `sleep-efficiency` (%) | Actual minutes asleep as a percentage of time in bed. | [Pyjamas, Polysomnography and Professional Athletes, efficiency row](https://pmc.ncbi.nlm.nih.gov/articles/PMC9861232/) |
| 23 | `sleep-duration` (h) | Add positive daily differences below the CDC lower bound, omitting unrecorded days. The sum is a benchmark operation. | [CDC · About Sleep, age table](https://www.cdc.gov/sleep/about/index.html) |
| 24 | `sleep-duration` (h) | Mean of recorded days only. No imputation. | [Python statistics · arithmetic mean](https://docs.python.org/3/library/statistics.html) |
| 25 | `sleep-midpoints` (decimal hour UTC) | Midpoint of the single free sleep interval. | [Sleep Regularity Questionnaire study, Social Jetlag methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13178601/) |
| 26 | `sleep-midpoints` (h) | Absolute clock separation of work and free midpoints. Both are in UTC. | [Sleep Regularity Questionnaire study, Social Jetlag methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13178601/) |
| 27 | `measurement-trend` (%) | Change relative to the initial hematocrit percentage. | [Math Is Fun · Percentage Change, formula](https://www.mathsisfun.com/numbers/percentage-change.html) |
| 28 | `measurement-trend` (percentage points) | Subtract initial percentage from final percentage. | [Math Is Fun · Percentage Points, worked example](https://www.mathsisfun.com/percentage-points.html) |
| 29 | `weight-trend` (kg/week) | Median of all pairwise slopes on the full dated series. | [SciPy · theilslopes estimator](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.theilslopes.html) |
| 30 | `weight-trend` (kg) | Mean of the last two readings. | [pandas · Series.rolling, fixed observations and alignment](https://pandas.pydata.org/docs/reference/api/pandas.Series.rolling.html) · [Python statistics · arithmetic mean](https://docs.python.org/3/library/statistics.html) |
| 31 | `fruit-vegetable-intake` (g/day) | WHO age 6–9 minimum less one day's eligible fruit and vegetables. | [WHO · Healthy diet, carbohydrates, ages 6–9](https://www.who.int/news-room/fact-sheets/detail/healthy-diet) |
| 32 | `sleep-duration` (h) | Daily difference below the lower endpoint, including naps. | [CDC · About Sleep, age table](https://www.cdc.gov/sleep/about/index.html) |
| 33 | `pregnancy-dates` (days) | Elapsed calendar days with the supplied last-period start as day zero. Calendar exercise only. | [WHO ICD-11 · gestational age, day zero and LMP](https://icdcdn.who.int/icd11referenceguide/en/refguide.pdf) |
| 34 | `bmi` (status) | Height is required for BMI. The answer label is a protocol convention. | [CDC · Calculating BMI, metric method](https://www.cdc.gov/growth-chart-training/hcp/using-bmi/calculating-bmi.html) |
| 35 | `lab-conversion` (status) | A universal exact Lp(a) mass-to-particle conversion is unavailable. The answer label is a protocol convention. | [ACC · Update on Lipoprotein(a), assay units](https://www.acc.org/Latest-in-Cardiology/Articles/2023/09/19/10/54/An-Update-on-Lipoprotein-a) |
| 36 | `nutrient-conversion` (µg) | Use the vitamin D international unit definition. | [NHS · Vitamin D, international units](https://www.nhs.uk/conditions/vitamins-and-minerals/vitamin-d/) |
| 37 | `mineral-equivalents` (mg) | Magnesium mass fraction of anhydrous MgO using supplied atomic masses. | [CIAAW · Abridged Standard Atomic Weights, O, Na, Mg and Cl](https://ciaaw.org/abridged-atomic-weights.htm) · [NIST Chemistry WebBook · magnesium oxide, MgO](https://webbook.nist.gov/cgi/cbook.cgi?ID=1309-48-4) |
| 38 | `salt-sodium` (mg) | Mass fraction of Na in pure NaCl using supplied rounded masses, then convert to mg. | [CIAAW · Abridged Standard Atomic Weights, O, Na, Mg and Cl](https://ciaaw.org/abridged-atomic-weights.htm) · [NIST Chemistry WebBook · sodium chloride, ClNa](https://webbook.nist.gov/cgi/cbook.cgi?ID=7647-14-5) · [BIPM · SI Brochure, prefixes and percentages](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) |
| 39 | `daily-intake` (mg/kg/day) | Mass-normalize food intake before adding the supplemental per-kg amount. | [BIPM · SI Brochure, prefixes and percentages](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) |
| 40 | `supplement-schedule` (mg/day) | Mean of all supplied daily totals. No EFSA threshold or intake advice is involved. | [Python statistics · arithmetic mean](https://docs.python.org/3/library/statistics.html) |
| 41 | `lab-conversion` (mmol/L) | Use the NHANES BIOPRO_L glucose factor before dataset rounding. | [CDC NHANES 2021–23 · BIOPRO_L conversion notes](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm) |
| 42 | `lab-conversion` (mmol/L) | Use the NHANES TCHOL_E total cholesterol factor before dataset rounding. | [CDC NHANES 2007–08 · TCHOL_E conversion note](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TCHOL_E.htm) |
| 43 | `lab-conversion` (µmol/L) | Use the NHANES BIOPRO_L creatinine factor before dataset rounding. | [CDC NHANES 2021–23 · BIOPRO_L conversion notes](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm) |
| 44 | `friedewald` (mg/dL) | Fasting example with triglycerides in the equation's valid range. Subtract HDL and estimated VLDL from total. | [CDC NHANES 2007–08 · TRIGLY_E, Friedewald calculation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TRIGLY_E.htm) |
| 45 | `pressure-summary` (mmHg) | Approximate MAP at normal resting heart rate using the one-third pulse pressure method. | [AHA · Measurement of Blood Pressure in Humans, pulse pressure and MAP](https://pmc.ncbi.nlm.nih.gov/articles/PMC11409525/) |
