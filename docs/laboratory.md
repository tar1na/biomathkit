# Working with laboratory results

A serum creatinine of 1.1 mg/dL and a result of 97.24 µmol/L can be the same measurement. A urine creatinine result belongs to a different specimen. An agent needs the test identity and context before it can compare numbers.

## Convert a measurement

Use [lab-conversion](api/laboratory.md#lab-conversion) with a canonical analyte ID. The identifier accepts case variations such as `HbA1c`. Supply the original unit exactly. The target can be `si`, `conventional` or one of the units registered for that measurement. For unit discovery read `GET /v2/units` or inspect the catalog below.

```python
from biomathkit import calculate

answer = calculate(
    "lab-conversion", analyte="crp", value=0.5, comparator="<", unit="mg/L", target="mg/dL"
)
row = answer["result"]["observation"]
assert (row["comparator"], row["value"], row["unit"]) == ("<", 0.05, "mg/dL")
```

Keep the inequality. A bound cannot supply an exact value to a downstream equation. Use null with `missing` or `not_detected` for absent results. A measured zero is an ordinary number. Preserve any printed precision in `reported` as a numeric token. Supply `lower` and `upper` in the same unit to transform the accompanying laboratory interval. Keep the laboratory and population context outside the request.

A supported conversion can have a missing measurement. Check the comparator, `issue`, `quality` and value together. Lp(a) has no universal mass-to-particle conversion. HbA1c uses the [NGSP master equation](https://ngsp.org/ifcc.asp). Estimated average glucose and CGM-derived GMI are separate estimates. Neither substitutes for measured HbA1c.

## Prepare a draw for an equation

```python
from biomathkit import calculate

panel = calculate(
    "lab-panel",
    target="homa1",
    age_years=45,
    measurements=[
        dict(analyte="glucose", value=4.995, unit="mmol/L", sample_id="A", fasting=True),
        dict(analyte="insulin", value=10, unit="mIU/L", sample_id="A", fasting=True),
    ],
)
inputs = panel["result"]["prepared"]
assert inputs is not None
assert inputs["fasting_glucose_mg_dl"] == 90
print(calculate("homa1", **inputs)["result"]["ir"])
```

Use one panel per collection. A shared sample ID must represent an actual shared draw. If the date alone cannot establish that, get the collection time or identifier. Confirm fasting on every required measurement. The supported preparation targets are `lipid-panel`, `homa1`, `quicki`, `estimated-average-glucose` and `phenoage`. Use `total_cholesterol` for the total, `hdl_cholesterol` for HDL and `triglycerides` for triglycerides. For LDL include the intended equation. PhenoAge requires RDW-CV, lymphocyte percentage and CRP in the stated assay context.

Inspect `issues` before using `prepared`. An ambiguity, duplicate, inconsistent arithmetic or missing input blocks preparation. Resolve the cause against the source report. A rounding discrepancy can be genuine. No observation is silently corrected. These checks do not detect every transcription error. Never assume a reference interval from another laboratory, especially for children.

## Choose a calculation

- [Kidney estimates](api/renal.md) include adult CKD-EPI 2021, CKiD U25 and spot urine albumin-to-creatinine ratio. For a young adult with CKD, consider both applicable age-specific estimates. Use stable, standardized measurements. Indexed estimates are expressed per 1.73 m².
- [Chemistry and blood counts](api/chemistry.md) cover iron binding and saturation, protein fractions, red cell indices, white cell counts, anion and osmolal gaps, FIB-4, APRI, GMI and ApoB/ApoA1. Check the specimen, required population and method limitations.
- [Trend summaries](api/trends.md) require ordered calendar dates and comparable measurements. Interior nulls leave affected rolling windows empty. Slopes use observed dates. A zero baseline makes relative change undefined. Percentage points and relative change answer different questions. Conventional months and years use 365.2425 days per year.
- For symmetric reference change, supply the analytical CV for the laboratory method and a published within-person CV with sources. The calculation assumes two independent single measurements and symmetric variation. A threshold crossing alone cannot establish medical significance.
- [Mineral and daily amounts](api/supplements.md) distinguish elemental and compound mass, ionic charge and hydration. A label that already gives elemental mass should use that basis. [Nutrient conversions](api/food.md#nutrient-conversion) distinguish IU forms, retinol equivalents, folate and niacin equivalents, thermochemical energy and label salt. Avoid counting a source and its equivalent twice.

## Import and verify

[fhir-observation](api/agents.md#fhir-observation) accepts a de-identified numeric subset of FHIR R4. It requires a final, amended or corrected observation, a single LOINC coding, one UCUM quantity and at most one simple interval. Use a binding from a trusted local catalog. The adapter checks agreement with that binding and does not authenticate its contents or perform terminology lookup. Keep the original coding attached to the original measurement. Changing mass to amount of substance may require a different code in a downstream system. Do not send full patient records.

[verify-answer](api/agents.md#verify-answer) recomputes a numeric result path from the original inputs. For a single `lab-conversion` or `fhir-observation` measurement the field can be omitted or supplied as `value` or `result`. Read `resolved_field` to confirm the path. Multi-result methods require an explicit numeric path. Use exact comparison or explicitly request decimal half-up rounding. Include the reported comparator and unit. A successful numeric comparison with `unit_checked=false` leaves the unit unchecked. Inspect the original warnings and quality. A match cannot establish that the model selected the right data, test or equation.

## Unit catalog

The last column names the reference for each rule. Blood denotes whole blood. Serum rules also accept plasma where the measurement convention is the same. Use the actual specimen from the report. Scaling a number does not make different specimens comparable.

<!-- laboratory units -->
| ID | Specimen | Conventional | SI | Conversion | Source |
|---|---|---|---|---|---|
| `albumin` | serum | g/dL | g/L | × 10 | [cdc-chemistry](references.md#cdc-chemistry) |
| `alkaline_phosphatase` | serum | U/L | µkat/L | × 0.01666666667 | [ucum](references.md#ucum) |
| `alt` | serum | U/L | µkat/L | × 0.01666666667 | [ucum](references.md#ucum) |
| `apoa1` | serum | mg/dL | g/L | × 0.01 | [ucum](references.md#ucum) |
| `apob` | serum | mg/dL | g/L | × 0.01 | [ucum](references.md#ucum) |
| `ast` | serum | U/L | µkat/L | × 0.01666666667 | [ucum](references.md#ucum) |
| `bicarbonate` | serum | mEq/L | mmol/L | × 1 | [ucum](references.md#ucum) |
| `bun` | serum | mg/dL | mmol/L | × 0.357 Mass of urea nitrogen to amount of urea. | [cdc-chemistry](references.md#cdc-chemistry) |
| `calcium` | serum | mg/dL | mmol/L | × 0.25 Total calcium. | [cdc-chemistry](references.md#cdc-chemistry) |
| `chloride` | serum | mEq/L | mmol/L | × 1 | [ucum](references.md#ucum) |
| `cholesterol` | serum | mg/dL | mmol/L | × 0.02586 | [cdc-lipids](references.md#cdc-lipids) |
| `cortisol` | serum | µg/dL | nmol/L | × 27.6 | [mayo-si](references.md#mayo-si) |
| `creatinine` | serum | mg/dL | µmol/L | × 88.4 | [cdc-chemistry](references.md#cdc-chemistry) |
| `crp` | serum | mg/dL | mg/L | × 10 | [ucum](references.md#ucum) |
| `cystatin_c` | serum | mg/L | mg/L | × 1 | [ucum](references.md#ucum) |
| `enzyme_activity` | serum | U/L | µkat/L | × 0.01666666667 | [ucum](references.md#ucum) |
| `estradiol` | serum | pg/mL | pmol/L | × 3.671 | [mayo-si](references.md#mayo-si) |
| `ferritin` | serum | ng/mL | µg/L | × 1 | [ucum](references.md#ucum) |
| `folate` | serum | ng/mL | nmol/L | × 2.266 Serum folate expressed as folic acid equivalents. | [cdc-b](references.md#cdc-b) |
| `free_t3` | serum | pg/mL | pmol/L | × 1.54 | [mayo-si](references.md#mayo-si) |
| `free_t4` | serum | ng/dL | pmol/L | × 12.87 | [mayo-si](references.md#mayo-si) |
| `globulin` | serum | g/dL | g/L | × 10 | [cdc-chemistry](references.md#cdc-chemistry) |
| `glucose` | serum | mg/dL | mmol/L | × 0.0555 | [cdc-chemistry](references.md#cdc-chemistry) |
| `hba1c` | blood | % | mmol/mol | NGSP percent = IFCC mmol/mol × 0.09148 + 2.152. | [ngsp-ifcc](references.md#ngsp-ifcc) |
| `hdl_cholesterol` | serum | mg/dL | mmol/L | × 0.02586 | [cdc-lipids](references.md#cdc-lipids) |
| `hematocrit` | blood | % | L/L | × 0.01 | [ucum](references.md#ucum) |
| `hemoglobin` | blood | g/dL | g/L | × 10 | [ucum](references.md#ucum) |
| `hs_crp` | serum | mg/dL | mg/L | × 10 | [ucum](references.md#ucum) |
| `insulin` | serum | µIU/mL | mIU/L | × 1 | [ucum](references.md#ucum) |
| `iron` | serum | µg/dL | µmol/L | × 0.1791 | [cdc-iron](references.md#cdc-iron) |
| `ldl_cholesterol` | serum | mg/dL | mmol/L | × 0.02586 | [cdc-lipids](references.md#cdc-lipids) |
| `lymphocytes` | blood | cells/µL | 10^9/L | × 0.001 | [ucum](references.md#ucum) |
| `lymphocytes_percent` | blood | % | % | × 1 | [ucum](references.md#ucum) |
| `magnesium` | serum | mg/dL | mmol/L | × 0.4114 | [quest-si](references.md#quest-si) |
| `mcv` | blood | fL | fL | × 1 | [ucum](references.md#ucum) |
| `neutrophils` | blood | cells/µL | 10^9/L | × 0.001 | [ucum](references.md#ucum) |
| `non_hdl_cholesterol` | serum | mg/dL | mmol/L | × 0.02586 | [cdc-lipids](references.md#cdc-lipids) |
| `phosphorus` | serum | mg/dL | mmol/L | × 0.323 Mass expressed as phosphorus. | [cdc-chemistry](references.md#cdc-chemistry) |
| `platelets` | blood | cells/µL | 10^9/L | × 0.001 | [ucum](references.md#ucum) |
| `potassium` | serum | mEq/L | mmol/L | × 1 | [ucum](references.md#ucum) |
| `rbc` | blood | cells/µL | 10^12/L | × 1e-06 | [ucum](references.md#ucum) |
| `rdw_cv` | blood | % | % | × 1 | [ucum](references.md#ucum) |
| `sodium` | serum | mEq/L | mmol/L | × 1 | [ucum](references.md#ucum) |
| `testosterone` | serum | ng/dL | nmol/L | × 0.0347 Total testosterone. | [mayo-si](references.md#mayo-si) |
| `tibc` | serum | µg/dL | µmol/L | × 0.1791 | [cdc-iron](references.md#cdc-iron) |
| `total_bilirubin` | serum | mg/dL | µmol/L | × 17.1 | [cdc-chemistry](references.md#cdc-chemistry) |
| `total_cholesterol` | serum | mg/dL | mmol/L | × 0.02586 | [cdc-lipids](references.md#cdc-lipids) |
| `total_protein` | serum | g/dL | g/L | × 10 | [cdc-chemistry](references.md#cdc-chemistry) |
| `triglycerides` | serum | mg/dL | mmol/L | × 0.01129 | [cdc-lipids](references.md#cdc-lipids) |
| `tsh` | serum | µIU/mL | mIU/L | × 1 | [ucum](references.md#ucum) |
| `uibc` | serum | µg/dL | µmol/L | × 0.1791 | [cdc-iron](references.md#cdc-iron) |
| `urea` | serum | mg/dL | mmol/L | × 0.166513197 Mass of whole urea, not BUN. | [nist-urea](references.md#nist-urea) |
| `uric_acid` | serum | mg/dL | µmol/L | × 59.48 | [cdc-chemistry](references.md#cdc-chemistry) |
| `urine_albumin` | urine | mg/dL | mg/L | × 10 | [ucum](references.md#ucum) |
| `urine_creatinine` | urine | mg/dL | mmol/L | × 0.0884 | [mayo-si](references.md#mayo-si) |
| `vitamin_b12` | serum | pg/mL | pmol/L | × 0.738 | [cdc-b](references.md#cdc-b) |
| `vitamin_d_25oh` | serum | ng/mL | nmol/L | × 2.5 Total 25-hydroxyvitamin D. | [ods-vitd](references.md#ods-vitd) |
| `wbc` | blood | cells/µL | 10^9/L | × 0.001 | [ucum](references.md#ucum) |
