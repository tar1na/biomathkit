# Scientific verification for 3.1.0

BioMathKit 3.1.0 includes 117 standard methods and ten opt-in specialist methods. Each has a documented numerical rule, a synthetic example with an expected result and a set of references in the [evidence registry](evidence.json). Automated comparisons cover the populations and outputs described below. BioMathKit uses published methods and automated numerical checks. It has not undergone independent scientific review or clinical validation.

The [legacy method review](legacy-methods.md) records the independent examples, limits of the evidence and reasons for excluding unsupported scores.

## MCP compatibility

We started each MCP layout over standard input and output and exercised all 117 calculators and eight additional examples. All 125 structured responses per launch matched the Python API. The default launch and explicit grouped mode listed the same 21 tools. Both spellings of full mode listed 117. Compact and search listed five and two respectively. See [the layout guide](mcp.md) and [the separate local Gemma pilot](../benchmarks/mcp/README.md). The [laboratory comparison](benchmark.md) uses 2.6.1 full MCP for GPT‑6.2 Sol, Claude Opus 5.5 and Gemma 4 on 198 shared synthetic questions.

The [preventive guide](prevention.md) documents the two profiles. Run `python -m scripts.check_catalog` with the reference files installed to compare every example over stdio in all four layouts. The standard profile has 117 full tools and 125 examples. The expanded profile has 23 grouped or 127 full tools and 135 examples per layout. Compact and search retain five and two tools.

The [local preventive evaluation](../benchmarks/preventive/README.md) includes a trial protocol and a [source audit of all 500 wellness questions](../benchmarks/preventive/AUDIT.md). The [current edition](../benchmarks/preventive/DATA.md) replaces synthetic inputs with public survey summaries, published measurements and table values. Existing model scores use edition 1. Model results assess the entire agent pipeline. A model can select the wrong method, supply incorrect arguments or alter a valid answer.

## Comparisons

| Check | Input and criterion | Observed |
|---|---|---|
| Framingham risk-equivalent age | [Published coefficients](https://www.framinghamheartstudy.org/fhs-for-researchers/fhs-risk-functions/cardiovascular-disease-10-year-risk/) and [decimal forward calculation](../scripts/verify_heart_age.py) | 2,880 matching ages and bounds. See [the review](legacy-methods.md) for a one-year discrepancy with one published example. |
| Age-specific sleep | [CDC daily sleep ranges](https://www.cdc.gov/sleep/about/index.html), read from the publisher and checked at every completed month from 0 to 1,499 | 1,500 matches, including the minimum, upper bound and observed shortfall |
| Hard coronary disease | [Framingham Heart Study](https://www.framinghamheartstudy.org/fhs-for-researchers/fhs-risk-functions/hard-coronary-heart-disease-10-year-risk/), 42-digit decimal arithmetic using the publisher’s continuous coefficients, predictor means and baseline survival | 288 profiles, maximum absolute difference below 0.000000000001 percentage points |
| Portions | [USDA FNDDS 2021–23](https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fndds/2021_2023_At_A_Glance.pdf), positive portion weights matched to published energy per 100 g, independent decimal calculation | 22,043 pairs, maximum difference below 0.000000001 kcal |
| Meal sums | [Nutrition5k](https://github.com/google-research-datasets/Nutrition5k), 709 RGB test dishes, supplied ingredient amounts versus dish totals | Maximum errors below 0.000571 kcal and 0.000022 g per macronutrient |
| HEI-2020 | 41 synthetic profiles, decimal scoring using numeric knots extracted from the [NCI macro](https://epi.grants.cancer.gov/hei/sas-code.html) | Maximum total difference below 0.000000001 points |
| Toddler HEI | [NCI scoring standards](https://epi.grants.cancer.gov/hei/hei-2020-table1.html), component boundaries and reference examples | 13 component tests and age eligibility |
| Sleep regularity | [Public sleepreg example](https://github.com/dpwindred/sleepreg), 10-second epochs with noon blocks exceeding six hours missing masked before comparison | 40,350 matching pairs out of 42,378. Raw score 90.4289961773 |
| Growth | Published CDC coefficients and percentiles plus WHO AnthroPlus comparisons | See [method notes](methods.md#verification-record) |
| Diet and meal solvers | [Enumeration tests](../tests/test_optimizer.py) and recalculation from returned quantities | Feasible, infeasible and capped-appearance examples |

The food comparisons check arithmetic with supplied nutrient data. They cannot establish food identity or validate an estimated serving size. Of the 709 dishes, 33 had a mass discrepancy exceeding 1 g. Nutrient checks used the supplied absolute amounts. The USDA portion comparison requires a published nutrient match and a positive weight. No composition was substituted.

The HEI comparison reads scoring constants from a hash-pinned file. It uses separate arithmetic and does not execute SAS. The sleep fixture has about 4.9 valid pair-days. The raw comparison deliberately reports duration and applies no five-day eligibility cutoff.

## Reproduce

Run `python -m scripts.verify_prevention` to read the CDC and Framingham source pages and compare local synthetic cases with a separate calculation. Only the publisher pages are requested. The command prints hashes of the extracted tables. The hard CHD cases cover both sexes, treatment and smoking flags, two lipid panels, both sides of the treatment boundary and the age caps on smoking interactions. The CDC rows overlap at 12 months. This implementation uses the toddler row starting on the first birthday. These checks verify transcription and arithmetic, not clinical outcomes.

From the checkout run the following command. The first run downloads public validation inputs into temporary storage. Each file must match its recorded SHA-256 digest.

```sh
uv run --locked --all-extras --with openpyxl python -m scripts.verify_food
```

For offline checks pass `--inputs DIRECTORY` with the exact files listed in [the verification script](../scripts/verify_food.py). See [source comparisons](../THIRD_PARTY.md#reproduce-the-comparisons) for the growth, energy and cardiovascular checks. The production library performs no downloads.

The [tests](../tests) check units, method applicability, missing data, clock transitions and transport equivalence. Numeric test tolerances are distinct from measurement uncertainty.

## Laboratory and agent checks

Read the [AI benchmark](benchmark.md) or [inspect the synthetic answers](benchmark-explorer.html).

The [laboratory guide](laboratory.md) lists the measurement conventions. These tests check implementations and reporting. They do not measure clinical sensitivity, specificity or patient outcomes.

| Stage | External comparison | Check |
|---|---|---|
| 2.1 | [NHANES chemistry](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm) and [lipids](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/TRIGLY_E.htm) | 75,807 paired results across 13 conversions within half a last reported place |
| 2.2 | [NHANES urine](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/ALB_CR_L.htm) | 8,153 UACR pairs within 0.005 mg/g |
| 2.2 | [NHANES iron](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/FETIB_J.htm) | 5,893 exact binding capacities and 5,893 saturation results within 0.5 percentage points |
| 2.2 | [NHANES complete blood count](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/CBC_L.htm) | 37,910 differential counts within 0.05 billion cells/L. See the separate red cell comparison below. |
| 2.2 | [NIDDK adults](references.md#ckd-epi-2021) and [young people](references.md#ckid-u25) | Piecewise adult equations on both sides of the knots and U25 coefficients through ages 1, 12, 15, 18 and 25 |
| 2.3 | [SciPy](https://docs.scipy.org/doc/scipy/reference/stats.html) and the [variation review](references.md#variation) | Compare least squares, median pairwise slope, sample CV and raw MAD. Check a synthetic 3% analytical and 4% biological CV against the two-sided formula |
| 2.4 | [CIAAW weights](references.md#ciaaw), [NIH vitamin E](references.md#ods-e), [EFSA equivalents](references.md#efsa-re) and [NIST energy](references.md#nist-energy) | Formula masses, ionic charge, hydration and nutrient forms tested using fixed arithmetic examples |
| 2.5 | [HL7 observation](references.md#fhir-r4) and [the earlier reporting discrepancy](https://github.com/tar1na/biomathkit/blob/main/benchmarks/calculations/results.md#q48--laboratory) | Check supported messages, reject conflicts, replay the 7.0 versus 6.9 error and verify 200 synthetic answers offline |

NHANES 2021–23 uses rounded lipid multipliers. For those two analytes the script uses the 2007–08 lipid file, which specifies 0.02586 and 0.01129. The comparison covers matched non-null rows and checks fixed file hashes. These datasets contain derived columns, so agreement checks arithmetic and reporting conventions. Other conversions have source-based examples and inverse checks, without a population-level comparison. The 200 laboratory questions use a different task set and scoring rule from the earlier 60-question comparison.

```sh
uv run --locked --all-extras --with pandas python -m scripts.verify_labs
uv run --locked --all-extras python -m benchmarks.laboratory.replay
uv run --locked --all-extras pytest -q benchmarks/laboratory
```

The first command downloads five public XPT files to temporary storage. For offline runs supply `--inputs DIRECTORY` containing the five original files named in [the comparison script](../scripts/verify_labs.py). The benchmark commands require the repository checkout. Simulated responses check protocol handling only.

### Red cell indices

The [NHANES laboratory manual](https://wwwn.cdc.gov/nchs/data/nhanes/public/2021/labmethods/CBC-L-MET-508.pdf) describes the analyzer's histogram-based cell volume and calculated hematocrit. BioMathKit works in the other direction, estimating indices from the published hematocrit, hemoglobin and red cell count. For 7,593 complete rows, all three algebraic identities hold at relative tolerance 1e-12.

| Index | Largest absolute difference from reported value | Outside the rounding check |
|---|---:|---:|
| MCV | 0.711 fL | 53 |
| MCH | 0.407 pg | 62 |
| MCHC | 0.300 g/dL | 66 |

The check allows half a last place in each input and the reported output, then propagates the input interval through the ratio. In 181 of 22,779 comparisons the intervals did not overlap. The data alone cannot establish why each difference occurred. Keep the laboratory's original values. Treat recalculation as an arithmetic cross-check, never as an instruction to replace a result.

### External kidney calculator comparisons

The [CKiD study workbook](https://github.com/ckidstudy/CKiD_U25/tree/da0a6c3a498f39cc30262a9cc42b8616e06ba8cb) contains eight populated examples, including a fractional age. All 24 creatinine, cystatin C and combined estimates agreed with the stored spreadsheet values within 1.43 × 10⁻¹⁴ mL/min/1.73 m². The check reads cached cell values with the workbook in read-only mode.

A second check uses the [NIDDK adult and pediatric calculators](https://www.niddk.nih.gov/health-information/professionals/clinical-tools-patient-management/kidney-disease/laboratory-evaluation/estimated-gfr-calculators/adults-pediatrics). It runs the original, hash-checked browser calculator in an offline Chromium context. The 44 synthetic profiles cover both sexes, both creatinine unit conventions, adult equation breakpoints and the U25 age bands. All 48 adult and 60 U25 estimates agreed at NIDDK's displayed whole-number precision. The comparison covers adult creatinine and combined estimates, plus all three U25 estimates. It evaluates equation agreement and does not compare any estimate to measured filtration.

Run the workbook check from the checkout. The browser comparison also needs the explorer development dependencies and Playwright's Chromium.

```sh
uv run --locked --with openpyxl python -m scripts.verify_renal
npm ci --prefix scripts/explorer
npm exec --prefix scripts/explorer -- playwright install chromium
uv run --locked --with openpyxl python -m scripts.verify_renal --browser
```

For offline replay pass `--inputs DIRECTORY` containing the original workbook as `u25.xlsx` and, for the browser check, the decompressed NIDDK calculator script as `gfr.js`. [The verifier](../scripts/verify_renal.py) pins both sources. Neither source file ships with BioMathKit.

### Blood glucose reporting

All eight paired NGSP and IFCC results in the [NGSP conversion table](https://ngsp.org/convert1.asp) agree in both directions at their displayed precision. The separate CGM-derived GMI calculation matches the nine one-decimal examples in [Bergenstal et al., Table 1](https://doi.org/10.2337/dc18-1581). The [tests](../tests/test_chemistry.py) perform these checks without network access.
