# How to interpret a BioMathKit calculation

Start with the method's population and required units. The [catalog](index.html) includes synthetic results, equations, source links and JSON Schema. [OpenAPI](openapi.json) describes the shared deployment. The [input guide](audit.md) covers food, time series and optimization. See [verification](verification.md) for reproducible checks.

A calculation reproduces a published transformation or reference lookup. The result does not establish an individual diagnosis, the applicability of the source cohort, or the causal effect of a lifestyle change. BioMathKit 3.1.0 has automated software tests. It has not undergone independent scientific review or clinical validation.

See [working with laboratory results](laboratory.md) for specimen, unit, age, uncertainty and reporting conventions.

## Optional reference files

The wheel and container include the CDC 2022 coefficients and [USDA cooking factors](retention.md). Additional references use local files verified against the [manifest](../biomathkit/datasets/manifest.json).

| Method | Local files |
|---|---|
| WHO growth | Nine WHO 2006 and 2007 JSON files. CDC BMI-for-age remains available without them. |
| Blood pressure, ages 1–12 | `aap.json`. Ages 13 and above use fixed thresholds. |
| Dietary reference | `dri.json`. Energy requirements, meal energy and macronutrient conversions work independently. |

From the source checkout, use an empty private destination. Check the [terms](../THIRD_PARTY.md) for your intended use first. Supply a directory of original input files or replace `--source /path/to/inputs` with `--download` for direct retrieval from the publishers.

```sh
export BIOMATHKIT_DATA_DIR="$HOME/.local/share/biomathkit/references"
uv run --locked --with pyreadr --with pandas python -m scripts.prepare_data "$BIOMATHKIT_DATA_DIR" --source /path/to/inputs
uv run --locked biomathkit verify
```

Set the variable before starting the process. Restart after changing files. A complete installation reports `2/2 bundled datasets verified` and `11/11 optional datasets verified`. GET /v2/datasets reports availability. Missing reference files raise `DatasetUnavailable` in Python and return HTTP 503 with `dataset_unavailable` for a single request. Batches report the error only for affected entries. A checksum mismatch fails verification. The service never substitutes another population or reference.

## Age and growth

Use the age at measurement. Age-aware pediatric contracts accept one of age_days, age_months, age_years, or birth_date and measurement_date together. Date pairs yield elapsed days for the daily tables and calendar months with fractional progress to the next monthly anniversary for other lookups. A month-only age maps to the nearest day using 30.4375 days per month. Supply days or dates for precise infant lookups.

WHO child standards cover birth through day 1826. The WHO 2007 tables supply the following monthly reference, including its boundary knot. Weight-for-age covers through completed month 120. Height-for-age and WHO BMI-for-age cover through completed month 228. Use length_cm before 24 months and height_cm thereafter. For the energy equation, enter measured length in the stature field height_cm before age two. The service has no preterm correction. Do not use the term infant reference for unsupported populations.

The calculation uses the sex-specific L, M and S parameters. It linearly interpolates coefficients between adjacent knots. The zero-power limit uses ln(x/M)/S. Outside three standard deviations, WHO weight-based indices use adjacent SD spacing. See [WHO computation notes](https://cdn.who.int/media/docs/default-source/child-growth/growth-reference-5-19-years/computation.pdf). CDC extended BMI applies from 24 to under 240 months. Above the 95th percentile it uses the [CDC half-normal tail](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm). Reference choice is explicit. Never compare percentiles across standards without accounting for the difference.

For blood pressure, use completed years and the appropriate published height percentile column from the [AAP guideline](https://doi.org/10.1542/peds.2017-1904) at ages 1 through 12. The input is a table column, not height in cm. Age 13 and above uses absolute thresholds. Adult categories apply from 18. A single reading is a measurement classification only.

## Nutrition and energy

For resting expenditure from measured body composition, see [Cunningham 1991](api/energy.md#resting-energy-ffm). For European population references from age two, see [EFSA total water](api/nutrition.md#efsa-water). Both are documented in the [evidence review](legacy-methods.md).

The [2023 energy equations](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/equations-estimate-energy-requirement.html) use a separate set of infant coefficients and growth adjustments. From age three supply inactive, low_active, active or very_active according to the source's age-specific PAL bands. The pregnancy model uses the nonpregnant equation through week 13, then requires pre-pregnancy BMI. Breastfeeding models distinguish months 0 to 6 and 7 to 12.

The [dietary references](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables.html) report population values. EAR indicates an estimated average requirement. RDA is a recommended dietary allowance and AI is an adequate intake. UL stands for tolerable upper intake level. CDRR is the chronic disease risk reduction intake. Undetermined values are omitted. Consult the notes on the original tables, particularly for supplemental magnesium, synthetic folic acid, preformed vitamin A and supplemental sources of niacin and vitamin E. Avoid treating a UL as an intake target. Total water includes food and beverages.

## Additional calculations in RC2

All examples below use synthetic data. Use the same input objects in Python, REST, MCP or the CLI. The offline catalog lets you switch equations for a single lipid panel and compare the resulting estimates.

### Lipid panel

Call `POST /v2/calculate/lipid-panel` with `total_cholesterol_mg_dl` and `hdl_mg_dl` to obtain non-HDL cholesterol and the total-to-HDL ratio. No triglycerides or fasting status are needed for those two outputs. Adding `triglycerides_mg_dl` supplies the TG/HDL ratio. For LDL and VLDL estimates, explicitly select an equation. Missing inputs or unsupported values produce a validation error. The service never changes the selected equation.

| `equation` | Inputs and range | Calculation |
|---|---|---|
| `martin-hopkins` | 7 ≤ TG < 400 mg/dL | Divide TG by the factor for its TG and non-HDL stratum. Subtract this VLDL estimate from non-HDL. |
| `sampson` | 0 < TG ≤ 800 mg/dL. Set `fasting` to true for TG ≥400 | Use the NIH regression below. |
| `friedewald` | Fasting, 0 < TG < 400 mg/dL | VLDL = TG/5 and LDL = non-HDL − VLDL. |

The standard [Martin–Hopkins equation](https://pmc.ncbi.nlm.nih.gov/articles/PMC4226221/#F2) uses the 2013 table. Within its supported range 29 rows and 6 columns are used. Select the greatest published lower bound no larger than the unrounded concentration, including for fractional mg/dL. The high-TG stratum and the separately published extended method are excluded. The worked example on [page 124 of this guide](https://editorial.unam.edu.ar/images/documentos_digitales/Castillo_Sanchez_Formichela_Guia_Lipidos_2022_WEB.pdf#page=126) gives factor 6.5 for total 250, HDL 40 and TG 300 mg/dL.

For [Sampson–NIH](https://pubmed.ncbi.nlm.nih.gov/32101259/), all inputs and outputs use mg/dL. With N = TC − HDL, the VLDL estimate is TG/8.56 + TG × N/2140 − TG²/16100. LDL = TC/0.948 − HDL/0.971 − VLDL − 9.44. The LDL estimate therefore differs from simply subtracting VLDL from N. See also the [NCHS equation comparison](https://www.cdc.gov/nchs/data/nhsr/nhsr220.pdf).

BioMathKit requires explicit confirmation of fasting for Friedewald and for high-TG calculations as an input policy. The [2026 guideline](https://doi.org/10.1161/CIR.0000000000001423) provides context on method selection and fasting confirmation. Estimates are population-dependent and have no treatment recommendations. The separate `lipid-ratios` calculator accepts a measured LDL value. It now also returns non-HDL whenever TC is supplied.

### Waist ratios

`waist-ratios` continues to return numerical ratios with no age requirement. For classification supply `age_years` and `height_cm`, plus `weight_kg` in adults so the BMI restriction can be checked. [NICE NG246](https://www.nice.org.uk/guidance/ng246/chapter/Identifying-and-assessing-overweight-obesity-and-central-adiposity) supports this assessment from age five, with adult BMI below 35. Classify the raw waist-to-height ratio as healthy from 0.4 up to 0.5, increased from 0.5 up to 0.6, and high from 0.6. For a lower value, insufficient inputs or an ineligible age or BMI, `central_adiposity` is null and `unclassified_reason` explains why.

### Physical activity and daily energy

`GET /v2/activity-levels` exposes the numeric bounds used by each method. All lower bounds are inclusive. The two sets of categories must be kept separate.

- `tdee` multiplies an explicit `bmr_kcal_day` by `pal` for adults aged 18 or older. BioMathKit supports habitual PAL from 1.40 through 2.40. The [FAO/WHO/UNU bands](https://www.fao.org/4/Y5686e/y5686e07.htm) change at 1.70 and 2.00. The calculation does not include growth, pregnancy or lactation costs.
- `energy-requirement` uses the 2023 DRI equations. From age three supply exactly one of `activity` or `pal` in [1.00, 2.50). Numeric PAL selects a category from the age band beginning at 3, 9, 14 or 19 years. Omit both fields for younger children. The response includes the selected category.

### Nutrition and heart-rate ranges

- Add `energy_kcal` to `dietary-reference` from age one to convert AMDR percentages into daily gram ranges using 4 kcal/g for protein and carbohydrate and 9 for fats. These are independent ranges. Their upper endpoints do not describe one diet. The [WHO fat guideline](https://www.who.int/publications/i/item/9789240073630) supplies separate saturated and trans fat limits from age two. The response leaves these fields null outside their scope.
- For `target-heart-rate`, set `basis` to `reserve` or `maximum`. Use `measured_max_bpm` if available. Otherwise the Tanaka estimate is used. Reserve requires `resting_bpm`. Give a single `intensity_percent`, one to twenty ordered `zones` or both. Each zone has a `lower_percent` and `upper_percent` between 0 and 100. Adjacent zones can share a boundary. The response reports which maximum was used and preserves fractional bpm. See the [ASPC exercise statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC9586849/).

## Numerical interpretation

- Inputs use named units. Calculations retain floating-point precision through classification. Display rounding belongs to the caller.
- The HOMA1 approximation reports a null beta estimate at or below 63 mg/dL. It is separate from the HOMA2 model. Fasting glucose and insulin are required.
- The blood PhenoAge implementation uses the [published 0.090165 variant](https://doi.org/10.3389/fendo.2026.1995443) and mg/dL for CRP. Cancellation in log space avoids saturation. Other implementations may use different coefficients. KDM requires the caller's fitted intercepts, slopes, residual deviations and age variance.
- Framingham general CVD uses the 2008 lipid equation for a first event in adults aged 30 through 74. The separate [heart age calculation](api/cardiovascular.md#framingham-heart-age) expresses the same absolute risk using a reference profile. See the [evidence review](legacy-methods.md).
- Each equation, scientific revision, output unit and limitation is part of the public interface. Changes to reference data, coefficients or classification rules require a method revision, new reference tests, a changelog entry and a new release.

## Diabetes screening scores

Use the original instruments for collection and eligibility. BioMathKit accepts structured inputs and returns scores. Neither result diagnoses a condition.

- [ADA](api/metabolism.md#ada-risk) uses the caller’s points from the ADA weight chart. Family history here covers parents and siblings. The current ADA test adds prior gestational diabetes to the older Bang model.
- [FINDRISC](api/metabolism.md#findrisc) uses the eight-item version by Jaakko Tuomilehto and Jaana Lindström. Select `first_degree` for a parent, sibling or child with diabetes. In their absence, `extended` covers grandparents, aunts, uncles and first cousins. The two groups never stack. This version can reach 26 points. The 2003 development paper describes an earlier score.

## Result-specific cautions

Both the standalone Friedewald calculation and the lipid panel flag possible underestimation when the Friedewald LDL-C estimate is below 70 mg/dL and triglycerides are at least 150 mg/dL. [Martin et al.](https://pubmed.ncbi.nlm.nih.gov/23524048/) reported this pattern in adults. The warning leaves the numerical estimate unchanged. The method’s fasting requirement and triglyceride ceiling still apply.

## Verification record

Each of the 117 standard contracts has a synthetic fixture with at least one asserted reference outcome in [the example set](../examples/cases.py). Transport tests compare whole responses against the Python implementation. These tests establish parity, not independent evidence for every output.

The implementation was compared to WHO AnthroPlus sample data for 924 height, 919 BMI and 258 weight z-scores within 0.006 units. Each available reference output was checked independently, including fractional ages in the last supported month. The [verification script](../scripts/compare_growth.py) accepts the public sample CSV locally. A second check compared 336 pediatric blood-pressure threshold pairs with the [boys](https://www.msdmanuals.com/professional/multimedia/table/blood-pressure-bp-percentile-levels-for-boys-by-age-and-height-measured-and-percentile) and [girls](https://www.msdmanuals.com/professional/multimedia/table/blood-pressure-bp-percentile-levels-for-girls-by-age-and-height-measured-and-percentile) tables.

Source comparisons also covered all 438 CDC rows, 5,642 percentile results, 80 energy equations and four Framingham examples. The largest observed CDC percentile deviation was below 0.00176 percentage points. [Screening tests](../tests/test_screening.py) exercise 576 ADA and 9,216 FINDRISC input combinations. See [reproduction instructions](../THIRD_PARTY.md#reproduce-the-comparisons).

The [release record](../release-review.json) describes the scope of review. The software does not claim that every possible input is physiologically plausible.
