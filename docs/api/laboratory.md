# Laboratory calculations

BioMathKit 3.0.2 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[lab-conversion](#lab-conversion) · [lab-panel](#lab-panel)

## lab-conversion

`POST /v2/calculate/lab-conversion` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**analyte-units** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Convert one laboratory observation and its reference interval. Target is si, conventional or a specific unit. HbA1c uses the NGSP master equation.

Keep inequalities and unavailable results. Check issue before using a number. No universal Lp(a) mass-to-particle conversion.



Sources include [cdc-b](../references.md#cdc-b), [cdc-chemistry](../references.md#cdc-chemistry), [cdc-iron](../references.md#cdc-iron), [cdc-lipids](../references.md#cdc-lipids), [eas-lpa](../references.md#eas-lpa), [fhir-lab](../references.md#fhir-lab), [mayo-si](../references.md#mayo-si), [ngsp-ifcc](../references.md#ngsp-ifcc), [nist-urea](../references.md#nist-urea), [ods-vitd](../references.md#ods-vitd), [quest-si](../references.md#quest-si), [ucum](../references.md#ucum).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `analyte` | string | Yes | Canonical lab ID, case-insensitive. Supported values include albumin, alkaline_phosphatase, alt, apoa1, apob, ast, bicarbonate, bun, calcium, chloride, cholesterol, cortisol, creatinine, crp, cystatin_c, enzyme_activity, estradiol, ferritin, folate, free_t3, free_t4, globulin, glucose, hba1c, hdl_cholesterol, hematocrit, hemoglobin, hs_crp, insulin, iron, ldl_cholesterol, lymphocytes, lymphocytes_percent, magnesium, mcv, neutrophils, non_hdl_cholesterol, phosphorus, platelets, potassium, rbc, rdw_cv, sodium, testosterone, tibc, total_bilirubin, total_cholesterol, total_protein, triglycerides, tsh, uibc, urea, uric_acid, urine_albumin, urine_creatinine, vitamin_b12, vitamin_d_25oh, wbc. |
| `unit` | string or null | No | Unit of the accompanying measurement. default `null` |
| `value` | number or null | No | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | No | Point, reported bound or explicit reason for an absent measurement. default `"="` |
| `specimen` | `serum`, `plasma`, `blood`, `urine` or null | No | Specimen type from the report. default `null` |
| `collected_at` | string or null | No | ISO 8601 collection date or timestamp. Include an offset for times. default `null` |
| `sample_id` | string or null | No | Opaque draw identifier shared only within the sample. default `null` |
| `fasting` | boolean or null | No | Whether the sample was taken fasting. default `null` |
| `lower` | number or null | No | Lower laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `upper` | number or null | No | Upper laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `reported` | string or null | No | Optional verbatim numeric token for transcription checks. Exclude identifiers. default `null` |
| `target` | string | Yes | Destination unit, convention or supported calculator ID. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | LabConversionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.observation` | Normalized | Yes | Original and normalized observation with conversion status. |
| `result.observation.original` | LabValue | Yes | Unmodified structured source observation. |
| `result.observation.original.analyte` | string | Yes | Canonical lab ID, case-insensitive. Supported values include albumin, alkaline_phosphatase, alt, apoa1, apob, ast, bicarbonate, bun, calcium, chloride, cholesterol, cortisol, creatinine, crp, cystatin_c, enzyme_activity, estradiol, ferritin, folate, free_t3, free_t4, globulin, glucose, hba1c, hdl_cholesterol, hematocrit, hemoglobin, hs_crp, insulin, iron, ldl_cholesterol, lymphocytes, lymphocytes_percent, magnesium, mcv, neutrophils, non_hdl_cholesterol, phosphorus, platelets, potassium, rbc, rdw_cv, sodium, testosterone, tibc, total_bilirubin, total_cholesterol, total_protein, triglycerides, tsh, uibc, urea, uric_acid, urine_albumin, urine_creatinine, vitamin_b12, vitamin_d_25oh, wbc. |
| `result.observation.original.unit` | string or null | No | Unit of the accompanying measurement. default `null` |
| `result.observation.original.value` | number or null | No | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.observation.original.comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | No | Point, reported bound or explicit reason for an absent measurement. default `"="` |
| `result.observation.original.specimen` | `serum`, `plasma`, `blood`, `urine` or null | No | Specimen type from the report. default `null` |
| `result.observation.original.collected_at` | string or null | No | ISO 8601 collection date or timestamp. Include an offset for times. default `null` |
| `result.observation.original.sample_id` | string or null | No | Opaque draw identifier shared only within the sample. default `null` |
| `result.observation.original.fasting` | boolean or null | No | Whether the sample was taken fasting. default `null` |
| `result.observation.original.lower` | number or null | No | Lower laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.observation.original.upper` | number or null | No | Upper laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.observation.original.reported` | string or null | No | Optional verbatim numeric token for transcription checks. Exclude identifiers. default `null` |
| `result.observation.value` | number or null | Yes | Numeric measurement in the indicated unit. |
| `result.observation.unit` | string or null | Yes | Unit of the accompanying measurement. |
| `result.observation.comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | Yes | Point, reported bound or explicit reason for an absent measurement. |
| `result.observation.lower` | number or null | Yes | Lower laboratory reference limit in the accompanying unit. |
| `result.observation.upper` | number or null | Yes | Upper laboratory reference limit in the accompanying unit. |
| `result.observation.issue` | string or null | Yes | Reason a conversion could not be completed. |
| `result.observation.source` | string or null | Yes | Reference for the selected conversion. |
| `result.observation.note` | string | Yes | Measurement convention for this conversion. |
| `result.convertible` | boolean | Yes | Whether the requested mapping was supported. A value may still be missing. |
| `warnings` | array of string | Yes | Concerns specific to this result. Empty when none were flagged. |
| `notes` | array of string | Yes | Optional context about this calculation, such as estimation or reference assumptions. |
| `evidence` | Evidence | Yes | Method classification, source IDs and exact reference files used. |
| `evidence.type` | string | Yes | Category of evidence supporting the method. |
| `evidence.references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |
| `evidence.datasets` | map of string | Yes | Reference filenames mapped to SHA-256 checksums used for this result. |
| `quality` | Quality | Yes | Completeness of requested inputs, independent of clinical validity. |
| `quality.complete` | boolean | Yes | No required contribution to the requested quantities is missing. |
| `quality.missing_inputs` | array of string | Yes | Missing contributions or intervals. |
| `quality.estimated_inputs` | array of string | Yes | Inputs or derived quantities flagged as estimates. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/lab-conversion \
  -H 'Content-Type: application/json' \
  -d '{
  "analyte": "creatinine",
  "value": 1.1,
  "unit": "mg/dL",
  "target": "\u00b5mol/L"
}'
```

```python
from biomathkit import calculate

inputs = {'analyte': 'creatinine',
 'target': 'µmol/L',
 'unit': 'mg/dL',
 'value': 1.1}
print(calculate("lab-conversion", **inputs))
```

```json
{
  "calculator": "lab-conversion",
  "method": "analyte-units",
  "method_version": "1.0.0",
  "result": {
    "observation": {
      "original": {
        "analyte": "creatinine",
        "unit": "mg/dL",
        "value": 1.1,
        "comparator": "=",
        "specimen": null,
        "collected_at": null,
        "sample_id": null,
        "fasting": null,
        "lower": null,
        "upper": null,
        "reported": null
      },
      "value": 97.24,
      "unit": "µmol/L",
      "comparator": "=",
      "lower": null,
      "upper": null,
      "issue": null,
      "source": "cdc-chemistry",
      "note": ""
    },
    "convertible": true
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "cdc-b",
      "cdc-chemistry",
      "cdc-iron",
      "cdc-lipids",
      "eas-lpa",
      "fhir-lab",
      "mayo-si",
      "ngsp-ifcc",
      "nist-urea",
      "ods-vitd",
      "quest-si",
      "ucum"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## lab-panel

`POST /v2/calculate/lab-panel` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**panel-units** · Revision 1.0.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `arithmetic`

Normalize a panel or prepare inputs for a specific calculator. Preserve the supplied reference ranges, sample metadata and bounds.

One draw per calculation. Supply collection time or shared sample ID for multi-input calculations. Pass only validated prepared inputs to a calculator.



Sources include [cdc-b](../references.md#cdc-b), [cdc-chemistry](../references.md#cdc-chemistry), [cdc-iron](../references.md#cdc-iron), [cdc-lipids](../references.md#cdc-lipids), [eas-lpa](../references.md#eas-lpa), [fhir-lab](../references.md#fhir-lab), [mayo-si](../references.md#mayo-si), [ngsp-ifcc](../references.md#ngsp-ifcc), [nist-urea](../references.md#nist-urea), [ods-vitd](../references.md#ods-vitd), [quest-si](../references.md#quest-si), [ucum](../references.md#ucum), [lab-limits](../references.md#lab-limits), [proteins](../references.md#proteins), [cdc-iron](../references.md#cdc-iron), [acc-lipids-2026](../references.md#acc-lipids-2026).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `measurements` | array of LabValue | Yes | Structured observations with original units and specimen information. min items `1`, max items `128` |
| `measurements[].analyte` | string | Yes | Canonical lab ID, case-insensitive. Supported values include albumin, alkaline_phosphatase, alt, apoa1, apob, ast, bicarbonate, bun, calcium, chloride, cholesterol, cortisol, creatinine, crp, cystatin_c, enzyme_activity, estradiol, ferritin, folate, free_t3, free_t4, globulin, glucose, hba1c, hdl_cholesterol, hematocrit, hemoglobin, hs_crp, insulin, iron, ldl_cholesterol, lymphocytes, lymphocytes_percent, magnesium, mcv, neutrophils, non_hdl_cholesterol, phosphorus, platelets, potassium, rbc, rdw_cv, sodium, testosterone, tibc, total_bilirubin, total_cholesterol, total_protein, triglycerides, tsh, uibc, urea, uric_acid, urine_albumin, urine_creatinine, vitamin_b12, vitamin_d_25oh, wbc. |
| `measurements[].unit` | string or null | No | Unit of the accompanying measurement. default `null` |
| `measurements[].value` | number or null | No | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `measurements[].comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | No | Point, reported bound or explicit reason for an absent measurement. default `"="` |
| `measurements[].specimen` | `serum`, `plasma`, `blood`, `urine` or null | No | Specimen type from the report. default `null` |
| `measurements[].collected_at` | string or null | No | ISO 8601 collection date or timestamp. Include an offset for times. default `null` |
| `measurements[].sample_id` | string or null | No | Opaque draw identifier shared only within the sample. default `null` |
| `measurements[].fasting` | boolean or null | No | Whether the sample was taken fasting. default `null` |
| `measurements[].lower` | number or null | No | Lower laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `measurements[].upper` | number or null | No | Upper laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `measurements[].reported` | string or null | No | Optional verbatim numeric token for transcription checks. Exclude identifiers. default `null` |
| `target` | `si`, `conventional`, `lipid-panel`, `homa1`, `quicki`, `phenoage`, `estimated-average-glucose` | No | Destination unit, convention or supported calculator ID. default `"si"` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `equation` | `friedewald`, `martin-hopkins`, `sampson` or null | No | Selected equation. Omit for a lipid panel without an LDL estimate. default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | LabPanelResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.observations` | array of Normalized | Yes | Ordered observations. Preserve nulls and original qualifiers. |
| `result.observations[].original` | LabValue | Yes | Unmodified structured source observation. |
| `result.observations[].original.analyte` | string | Yes | Canonical lab ID, case-insensitive. Supported values include albumin, alkaline_phosphatase, alt, apoa1, apob, ast, bicarbonate, bun, calcium, chloride, cholesterol, cortisol, creatinine, crp, cystatin_c, enzyme_activity, estradiol, ferritin, folate, free_t3, free_t4, globulin, glucose, hba1c, hdl_cholesterol, hematocrit, hemoglobin, hs_crp, insulin, iron, ldl_cholesterol, lymphocytes, lymphocytes_percent, magnesium, mcv, neutrophils, non_hdl_cholesterol, phosphorus, platelets, potassium, rbc, rdw_cv, sodium, testosterone, tibc, total_bilirubin, total_cholesterol, total_protein, triglycerides, tsh, uibc, urea, uric_acid, urine_albumin, urine_creatinine, vitamin_b12, vitamin_d_25oh, wbc. |
| `result.observations[].original.unit` | string or null | No | Unit of the accompanying measurement. default `null` |
| `result.observations[].original.value` | number or null | No | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.observations[].original.comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | No | Point, reported bound or explicit reason for an absent measurement. default `"="` |
| `result.observations[].original.specimen` | `serum`, `plasma`, `blood`, `urine` or null | No | Specimen type from the report. default `null` |
| `result.observations[].original.collected_at` | string or null | No | ISO 8601 collection date or timestamp. Include an offset for times. default `null` |
| `result.observations[].original.sample_id` | string or null | No | Opaque draw identifier shared only within the sample. default `null` |
| `result.observations[].original.fasting` | boolean or null | No | Whether the sample was taken fasting. default `null` |
| `result.observations[].original.lower` | number or null | No | Lower laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.observations[].original.upper` | number or null | No | Upper laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.observations[].original.reported` | string or null | No | Optional verbatim numeric token for transcription checks. Exclude identifiers. default `null` |
| `result.observations[].value` | number or null | Yes | Numeric measurement in the indicated unit. |
| `result.observations[].unit` | string or null | Yes | Unit of the accompanying measurement. |
| `result.observations[].comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | Yes | Point, reported bound or explicit reason for an absent measurement. |
| `result.observations[].lower` | number or null | Yes | Lower laboratory reference limit in the accompanying unit. |
| `result.observations[].upper` | number or null | Yes | Upper laboratory reference limit in the accompanying unit. |
| `result.observations[].issue` | string or null | Yes | Reason a conversion could not be completed. |
| `result.observations[].source` | string or null | Yes | Reference for the selected conversion. |
| `result.observations[].note` | string | Yes | Measurement convention for this conversion. |
| `result.issues` | array of string | Yes | Input conflicts or arithmetic consistency checks. Row indices start at zero. |
| `result.issue_count` | integer | Yes | Number of consistency and conversion issues in the panel. |
| `result.prepared` | Data or null | Yes | Validated calculator inputs or null when unavailable. |
| `result.converted_count` | integer | Yes | Number of numeric results or bounds successfully normalized. |
| `warnings` | array of string | Yes | Concerns specific to this result. Empty when none were flagged. |
| `notes` | array of string | Yes | Optional context about this calculation, such as estimation or reference assumptions. |
| `evidence` | Evidence | Yes | Method classification, source IDs and exact reference files used. |
| `evidence.type` | string | Yes | Category of evidence supporting the method. |
| `evidence.references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |
| `evidence.datasets` | map of string | Yes | Reference filenames mapped to SHA-256 checksums used for this result. |
| `quality` | Quality | Yes | Completeness of requested inputs, independent of clinical validity. |
| `quality.complete` | boolean | Yes | No required contribution to the requested quantities is missing. |
| `quality.missing_inputs` | array of string | Yes | Missing contributions or intervals. |
| `quality.estimated_inputs` | array of string | Yes | Inputs or derived quantities flagged as estimates. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/lab-panel \
  -H 'Content-Type: application/json' \
  -d '{
  "measurements": [
    {
      "analyte": "albumin",
      "value": 4.5,
      "unit": "g/dL",
      "sample_id": "A"
    },
    {
      "analyte": "vitamin_d_25oh",
      "value": 32,
      "unit": "ng/mL",
      "sample_id": "A"
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'measurements': [{'analyte': 'albumin',
                   'sample_id': 'A',
                   'unit': 'g/dL',
                   'value': 4.5},
                  {'analyte': 'vitamin_d_25oh',
                   'sample_id': 'A',
                   'unit': 'ng/mL',
                   'value': 32}]}
print(calculate("lab-panel", **inputs))
```

```json
{
  "calculator": "lab-panel",
  "method": "panel-units",
  "method_version": "1.0.0",
  "result": {
    "observations": [
      {
        "original": {
          "analyte": "albumin",
          "unit": "g/dL",
          "value": 4.5,
          "comparator": "=",
          "specimen": null,
          "collected_at": null,
          "sample_id": "A",
          "fasting": null,
          "lower": null,
          "upper": null,
          "reported": null
        },
        "value": 45.0,
        "unit": "g/L",
        "comparator": "=",
        "lower": null,
        "upper": null,
        "issue": null,
        "source": "cdc-chemistry",
        "note": ""
      },
      {
        "original": {
          "analyte": "vitamin_d_25oh",
          "unit": "ng/mL",
          "value": 32.0,
          "comparator": "=",
          "specimen": null,
          "collected_at": null,
          "sample_id": "A",
          "fasting": null,
          "lower": null,
          "upper": null,
          "reported": null
        },
        "value": 80.0,
        "unit": "nmol/L",
        "comparator": "=",
        "lower": null,
        "upper": null,
        "issue": null,
        "source": "ods-vitd",
        "note": "Total 25-hydroxyvitamin D."
      }
    ],
    "issues": [],
    "issue_count": 0,
    "prepared": null,
    "converted_count": 2
  },
  "warnings": [],
  "notes": [
    "Total 25-hydroxyvitamin D."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "cdc-b",
      "cdc-chemistry",
      "cdc-iron",
      "cdc-lipids",
      "eas-lpa",
      "fhir-lab",
      "mayo-si",
      "ngsp-ifcc",
      "nist-urea",
      "ods-vitd",
      "quest-si",
      "ucum",
      "lab-limits",
      "proteins",
      "cdc-iron",
      "acc-lipids-2026"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```
