# Wellness edition 3

[500 questions and keys](wellness-v3.json) · [Data files and hashes](data-sources.json) · [Method references](sources.json) · [Rebuild script](observations.py) · [Offline tests](test_observations.py)

Each question now uses published measurements, published summary values or a statistic calculated from public data. The previous synthetic cases remain available as regression tests. All nine subjects keep their original counts. The mix of methods and questions has changed. See the [local development results](README.md#edition-3--local-gemma-4-development-runs). Use a fresh directory for both arms. Never compare the old model percentages with the new set as a measure of model improvement.

## What counts as evidence?

| Type | Cases | What determines the answer |
|---|---:|---|
| Published pair | 45 | CDC reports both the conventional and SI values. The stored SI value is the key at the requested precision. |
| Derived | 435 | A published calculation method or stated arithmetic applied to the displayed inputs. These answers include estimates and ratios of group means. |
| Status | 20 | A required height is intentionally withheld or an exact universal Lp(a) conversion is requested. The labels are scoring rules. |

Each record has a data source, selection rule, method references, inputs, field and unit. The model receives the question and protocol only. The offline checks independently recompute the key from the visible question and compare it with the corresponding calculator result. The source rebuild checks all 16 binary files against pinned SHA-256 values. The two small published tables in the manifest were checked directly against their cited rows. They require a separate source check if the publications change.

## Question inventory

| Rows | Data and selection | Question |
|---|---|---|
| 1–40 | [USDA FNDDS 2021–23](https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fndds/2021_2023_Contents_of_Datasets.pdf), food codes and weights | Scale energy to one documented portion or dietary fiber to 1,000 kcal. Food descriptions are shortened or normalized. |
| 41–100 | [NHANES day one](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DR1TOT_J.htm) and [day two](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DR2TOT_J.htm), reliable recalls on both days, ages 20–79 in three-year groups | Relative change in fiber or sodium, or the difference between the two-day mean magnesium intake from food and the [EFSA adult female AI](https://www.efsa.europa.eu/en/efsajournal/pub/4186). Two recalls cannot establish deficiency or a time trend. |
| 101–175 | [Day-one supplemental intake](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DS1TOT_J.htm) including relevant antacids, linked to day-one diet and measured mass | Calculate calcium intake per kg, combined magnesium or vitamin D in IU. Adults with a positive reported amount of the nutrient and valid food recall are sorted by measured weight into 25 groups per nutrient. |
| 176–250 | [Body measures](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/BMX_J.htm), complete standing height, weight, BMI and waist, ages 5–79 | Calculate waist-to-height ratio, BMI, mass at a given BMI or Mosteller surface area. The first 15 cases cover children and adolescents. |
| 251–265 | Median measured mass by age and sex, ages 3–17, and [EFSA protein PRI table, p. 3](https://www.efsa.europa.eu/sites/default/files/assets/DRV_Summary_tables_jan_17.pdf#page=3) | Use the median as the stated reference mass in a protein calculation. This exercise does not set an individual target. |
| 266–275 | Measured mean weights at ten adult ages with the height field deliberately omitted | Identify the missing BMI input. |
| 276–285 | [Published Lp(a) quartiles, table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11198068/) and the [ACC unit discussion](https://www.acc.org/Latest-in-Cardiology/Articles/2023/09/19/10/54/An-Update-on-Lipoprotein-a) | Recognize that no universal exact mass-to-particle conversion exists. |
| 286–335 | [Physical activity questionnaire and MET scores, appendix 1](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/PAQ_J.htm), measured weight and reported moderate or vigorous leisure activity, ages 20–69, two-year groups | Estimate gross or net energy for the reported duration at the stated conventional MET value. The benchmark uses 10–300 minutes on an active day. Energy expenditure was not measured. |
| 336–360 | [Sleep questionnaire](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/SLQ_J.htm), recurring weekday and weekend clock schedules with both intervals matching released durations | Calculate midpoint separation or mean interval length. Placeholder UTC dates encode overnight times without introducing daylight-saving effects. The dates carry no information about when respondents slept. |
| 361–385 | [Fitabase sleep summaries](https://doi.org/10.5281/zenodo.53894), daily group means after duplicate removal, first 25 days | Ratio of mean sleep minutes to mean time in bed. Group membership varies by date. |
| 386–425 | Fitabase daily steps, fixed panel of 14 trackers with positive counts on all 31 dates | Five-date series for endpoint changes, moving averages and Theil–Sen slopes. The windows overlap. A positive count cannot establish full-day wear. |
| 426–470 | [Total cholesterol](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TCHOL_E.htm), [triglycerides](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TRIGLY_E.htm) and [creatinine](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm) | Fifteen distinct recurring pairs per analyte, at least ten occurrences each. The requested precision matches the SI column. |
| 471–500 | [Fasting lipids](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TRIGLY_E.htm) and [resting pressure](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/BPX_J.htm), four-year groups | Calculate Friedewald LDL or the one-third pulse pressure approximation to MAP. Published LDL must be present, triglycerides below 400 mg/dL and the individual equation within 0.5 mg/dL of the reported derived LDL. Pressure uses the first valid pair of readings at measurement one and pulse 60–100 bpm. |

## Interpretation and attribution

The questions use unweighted summaries of available observations for statistical exercises. No claims are made about national prevalence, individual health, or intervention effects. A ratio or equation evaluated on group means generally differs from the mean of individual results. Calculations use the displayed values, with group inputs rounded to two decimal places. Groups, windows and source populations can overlap. Treat the cases as correlated.

CDC/NCHS National Health and Nutrition Examination Survey public-use cycles 2007–08, 2017–18 and August 2021–August 2023 were used under the [NCHS data user agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html). Joins use the survey sequence number within a cycle. The dataset omits identifiers, raw records and per-person histories. USDA supplied the FNDDS food and nutrient data.

The sleep and step summaries adapt Robert Furberg, Julia Brinton, Michael Keating and Alexa Ortiz, [Crowd-sourced Fitbit datasets 03.12.2016–05.12.2016](https://doi.org/10.5281/zenodo.53894), 2016, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include deduplication, selection, aggregation, rounding and construction of benchmark questions. This attribution accompanies the derived data. No endorsement is implied.

## Verification

Run the offline checks in the development environment. The second command downloads the external files to a private cache and verifies the entire dataset byte for byte. It does not call any model. Keep the cache outside the repository.

```sh
python -m pytest -q benchmarks/preventive
uv run --no-project --python 3.14 --with pandas==3.1.2 --with scipy==1.18.1 \
  --with openpyxl==3.1.5 python -m benchmarks.preventive.observations \
  "$HOME/.cache/biomathkit/wellness-v3-sources"
```

The [runner](README.md#reproduce) rejects mixed editions. Exact numeric equality is required for the 45 questions with explicit rounding. Other numeric answers use 0.001% relative or 10⁻⁸ absolute tolerance. The 20 status questions require the requested JSON answer label. The data sources support the inputs and calculation rules. The benchmark itself has not received independent clinical validation.
