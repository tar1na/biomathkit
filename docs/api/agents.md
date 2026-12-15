# Agents calculations

BioMathKit 3.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[fhir-observation](#fhir-observation) · [verify-answer](#verify-answer)

## fhir-observation

`POST /v2/calculate/fhir-observation` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**r4-lab-import** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Normalize one de-identified, final FHIR R4 Observation with a LOINC identifier, UCUM quantity and optional single reference interval.

Use a verified local binding for the LOINC identifier, analyte, specimen and source UCUM code. No terminology lookup. Original coding describes only the original quantity.



Sources include [fhir-r4](../references.md#fhir-r4), [loinc-license](../references.md#loinc-license), [cdc-b](../references.md#cdc-b), [cdc-chemistry](../references.md#cdc-chemistry), [cdc-iron](../references.md#cdc-iron), [cdc-lipids](../references.md#cdc-lipids), [eas-lpa](../references.md#eas-lpa), [fhir-lab](../references.md#fhir-lab), [mayo-si](../references.md#mayo-si), [ngsp-ifcc](../references.md#ngsp-ifcc), [nist-urea](../references.md#nist-urea), [ods-vitd](../references.md#ods-vitd), [quest-si](../references.md#quest-si), [ucum](../references.md#ucum).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `observation` | Observation | Yes | De-identified structured R4 observation without patient identifiers. |
| `observation.resourceType` | `"Observation"` | Yes | FHIR resource type. |
| `observation.status` | `final`, `amended`, `corrected` | Yes | Final, amended or corrected laboratory result. |
| `observation.code` | TestCode | Yes | Codeable concept with one laboratory coding. |
| `observation.code.coding` | array of Coding | Yes | One original LOINC coding. min items `1`, max items `1` |
| `observation.code.coding[].system` | `"http://loinc.org"` | Yes | Identifier of the coding system. |
| `observation.code.coding[].code` | string | Yes | LOINC identifier in the source message. pattern `^[0-9]{1,8}-[0-9]$` |
| `observation.code.coding[].display` | string or null | No | Original coding display if supplied. default `null` |
| `observation.valueQuantity` | Quantity | Yes | Numeric FHIR quantity with a UCUM code. |
| `observation.valueQuantity.system` | `"http://unitsofmeasure.org"` | Yes | Identifier of the coding system. |
| `observation.valueQuantity.code` | string | Yes | Case-sensitive UCUM code in the original message. |
| `observation.valueQuantity.unit` | string or null | No | Unit of the accompanying measurement. default `null` |
| `observation.valueQuantity.value` | number | Yes | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0` |
| `observation.valueQuantity.comparator` | `<`, `<=`, `>`, `>=` or null | No | Point, reported bound or explicit reason for an absent measurement. default `null` |
| `observation.effectiveDateTime` | string or null | No | Collection date or date and time in the source observation. default `null` |
| `observation.referenceRange` | array of Interval | No | At most one source reference interval in the same unit. max items `1` |
| `observation.referenceRange[].low` | Quantity or null | No | Lower limit of the original reference range. default `null` |
| `observation.referenceRange[].high` | Quantity or null | No | Upper limit of the original reference range. default `null` |
| `binding` | Binding | Yes | Verified local mapping of the source LOINC identifier to the measured quantity. |
| `binding.code` | string | Yes | Expected LOINC identifier from a trusted local catalog. pattern `^[0-9]{1,8}-[0-9]$` |
| `binding.analyte` | string | Yes | Substance whose conversion factor to use. |
| `binding.specimen` | `serum`, `plasma`, `blood`, `urine` | Yes | Specimen type from the report. |
| `binding.ucum` | string | Yes | Source UCUM code expected by the local mapping. |
| `target` | string | No | Destination unit, convention or supported calculator ID. default `"si"` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FhirObservationResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.normalized` | Normalized | Yes | Result in the requested display unit and original measurement. |
| `result.normalized.original` | LabValue | Yes | Unmodified structured source observation. |
| `result.normalized.original.analyte` | string | Yes | Canonical lab ID, case-insensitive. Supported values include albumin, alkaline_phosphatase, alt, apoa1, apob, ast, bicarbonate, bun, calcium, chloride, cholesterol, cortisol, creatinine, crp, cystatin_c, enzyme_activity, estradiol, ferritin, folate, free_t3, free_t4, globulin, glucose, hba1c, hdl_cholesterol, hematocrit, hemoglobin, hs_crp, insulin, iron, ldl_cholesterol, lymphocytes, lymphocytes_percent, magnesium, mcv, neutrophils, non_hdl_cholesterol, phosphorus, platelets, potassium, rbc, rdw_cv, sodium, testosterone, tibc, total_bilirubin, total_cholesterol, total_protein, triglycerides, tsh, uibc, urea, uric_acid, urine_albumin, urine_creatinine, vitamin_b12, vitamin_d_25oh, wbc. |
| `result.normalized.original.unit` | string or null | No | Unit of the accompanying measurement. default `null` |
| `result.normalized.original.value` | number or null | No | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.normalized.original.comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | No | Point, reported bound or explicit reason for an absent measurement. default `"="` |
| `result.normalized.original.specimen` | `serum`, `plasma`, `blood`, `urine` or null | No | Specimen type from the report. default `null` |
| `result.normalized.original.collected_at` | string or null | No | ISO 8601 collection date or timestamp. Include an offset for times. default `null` |
| `result.normalized.original.sample_id` | string or null | No | Opaque draw identifier shared only within the sample. default `null` |
| `result.normalized.original.fasting` | boolean or null | No | Whether the sample was taken fasting. default `null` |
| `result.normalized.original.lower` | number or null | No | Lower laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.normalized.original.upper` | number or null | No | Upper laboratory reference limit in the accompanying unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `result.normalized.original.reported` | string or null | No | Optional verbatim numeric token for transcription checks. Exclude identifiers. default `null` |
| `result.normalized.value` | number or null | Yes | Numeric measurement in the indicated unit. |
| `result.normalized.unit` | string or null | Yes | Unit of the accompanying measurement. |
| `result.normalized.comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected` | Yes | Point, reported bound or explicit reason for an absent measurement. |
| `result.normalized.lower` | number or null | Yes | Lower laboratory reference limit in the accompanying unit. |
| `result.normalized.upper` | number or null | Yes | Upper laboratory reference limit in the accompanying unit. |
| `result.normalized.issue` | string or null | Yes | Reason a conversion could not be completed. |
| `result.normalized.source` | string or null | Yes | Reference for the selected conversion. |
| `result.normalized.note` | string | Yes | Measurement convention for this conversion. |
| `result.original_code` | Coding | Yes | Original coding before unit conversion. |
| `result.original_code.system` | `"http://loinc.org"` | Yes | Identifier of the coding system. |
| `result.original_code.code` | string | Yes | LOINC identifier in the source message. pattern `^[0-9]{1,8}-[0-9]$` |
| `result.original_code.display` | string or null | No | Original coding display if supplied. default `null` |
| `result.convertible` | boolean | Yes | Whether the requested mapping was supported. A value may still be missing. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `evidence` | Evidence | Yes | Method classification, source IDs and exact reference files used. |
| `evidence.type` | string | Yes | Category of evidence supporting the method. |
| `evidence.references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |
| `evidence.datasets` | map of string | Yes | Reference filenames mapped to SHA-256 checksums used for this result. |
| `quality` | Quality | Yes | Completeness of requested inputs, independent of clinical validity. |
| `quality.complete` | boolean | Yes | No required contribution to the requested quantities is missing. |
| `quality.missing_inputs` | array of string | Yes | Missing contributions or intervals. |
| `quality.estimated_inputs` | array of string | Yes | Contributions explicitly marked as estimated by the caller. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/fhir-observation \
  -H 'Content-Type: application/json' \
  -d '{
  "observation": {
    "resourceType": "Observation",
    "status": "final",
    "code": {
      "coding": [
        {
          "system": "http://loinc.org",
          "code": "2160-0"
        }
      ]
    },
    "valueQuantity": {
      "system": "http://unitsofmeasure.org",
      "code": "mg/dL",
      "value": 1.1
    }
  },
  "binding": {
    "code": "2160-0",
    "analyte": "creatinine",
    "specimen": "serum",
    "ucum": "mg/dL"
  }
}'
```

```python
from biomathkit import calculate

inputs = {'binding': {'analyte': 'creatinine',
             'code': '2160-0',
             'specimen': 'serum',
             'ucum': 'mg/dL'},
 'observation': {'code': {'coding': [{'code': '2160-0',
                                      'system': 'http://loinc.org'}]},
                 'resourceType': 'Observation',
                 'status': 'final',
                 'valueQuantity': {'code': 'mg/dL',
                                   'system': 'http://unitsofmeasure.org',
                                   'value': 1.1}}}
print(calculate("fhir-observation", **inputs))
```

```json
{
  "calculator": "fhir-observation",
  "method": "r4-lab-import",
  "method_version": "1.0.0",
  "result": {
    "normalized": {
      "original": {
        "analyte": "creatinine",
        "unit": "mg/dL",
        "value": 1.1,
        "comparator": "=",
        "specimen": "serum",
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
    "original_code": {
      "system": "http://loinc.org",
      "code": "2160-0",
      "display": null
    },
    "convertible": true
  },
  "warnings": [
    "Use a verified local binding for the LOINC identifier, analyte, specimen and source UCUM code. No terminology lookup. Original coding describes only the original quantity."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "fhir-r4",
      "loinc-license",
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

## verify-answer

`POST /v2/calculate/verify-answer` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**structured-replay** · Revision 2.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Rerun the original calculator with inputs and compare a numeric result path, date or gestational duration to a reported value. Exact by default. Optional decimal places use half-up rounding.

Checks reporting against the same equation only. Review original inputs, source warnings and unit_checked. Optimization and recursive verification are excluded.



Sources include [decimal-rounding](../references.md#decimal-rounding), [ucum](../references.md#ucum).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `inputs` | Data | Yes | Input object or its JSON Schema in calculator discovery. |
| `field` | string or null | No | Numeric result path with optional result prefix. List positions start at zero. Required except for lab-conversion and fhir-observation. pattern `^[a-zA-Z0-9_-]+(\.[a-zA-Z0-9_-]+){0,7}$`, default `null` |
| `reported_value` | ClaimValue | Yes | Reported number, null, ISO date, or a gestational duration object with weeks and days. |
| `reported_unit` | string or null | No | Proposed unit. Omission leaves units unchecked. default `null` |
| `decimals` | integer or null | No | Decimal places for half-up display rounding. Omit for exact comparison. ≥ `0`, ≤ `12`, default `null` |
| `reported_comparator` | `=`, `<`, `<=`, `>`, `>=`, `missing`, `not_detected`, `unsupported` | No | Comparator used in the proposed answer. default `"="` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | VerifyAnswerResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.matches` | boolean | Yes | Reported answer agrees with the checked fields. Inspect unit_checked separately. |
| `result.resolved_field` | string | Yes | Exact numeric path compared within the original result. |
| `result.expected` | number or string or null | Yes | Recomputed result before display rounding. |
| `result.display_value` | number or string or null | Yes | Expected value after requested display rounding. |
| `result.reported_value` | ClaimValue | Yes | Proposed numeric answer or explicit null. |
| `result.absolute_difference` | number or null | Yes | Absolute distance from the unrounded calculation, if both numbers exist. |
| `result.expected_unit` | string or null | Yes | Known result unit if available. 1 denotes dimensionless. |
| `result.expected_comparator` | string | Yes | Comparator belonging to the original result. |
| `result.unit_checked` | boolean | Yes | Both a reported unit and a known expected unit were available. |
| `result.reason` | string | Yes | Structured reason for the comparison outcome. |
| `result.original_method` | string | Yes | Recomputed method ID. |
| `result.original_version` | string | Yes | Revision of the recomputed method. |
| `result.original_warnings` | array of string | Yes | Warnings carried forward from the calculation. |
| `result.original_evidence` | Data | Yes | Evidence accompanying the recomputed result. |
| `result.original_quality` | Data | Yes | Quality record from the original calculation. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `evidence` | Evidence | Yes | Method classification, source IDs and exact reference files used. |
| `evidence.type` | string | Yes | Category of evidence supporting the method. |
| `evidence.references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |
| `evidence.datasets` | map of string | Yes | Reference filenames mapped to SHA-256 checksums used for this result. |
| `quality` | Quality | Yes | Completeness of requested inputs, independent of clinical validity. |
| `quality.complete` | boolean | Yes | No required contribution to the requested quantities is missing. |
| `quality.missing_inputs` | array of string | Yes | Missing contributions or intervals. |
| `quality.estimated_inputs` | array of string | Yes | Contributions explicitly marked as estimated by the caller. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/verify-answer \
  -H 'Content-Type: application/json' \
  -d '{
  "calculator": "lipid-panel",
  "inputs": {
    "equation": "martin-hopkins",
    "fasting": true,
    "hdl_mg_dl": 67,
    "total_cholesterol_mg_dl": 241,
    "triglycerides_mg_dl": 359
  },
  "field": "martin_factor",
  "reported_value": 6.9
}'
```

```python
from biomathkit import calculate

inputs = {'calculator': 'lipid-panel',
 'field': 'martin_factor',
 'inputs': {'equation': 'martin-hopkins',
            'fasting': True,
            'hdl_mg_dl': 67,
            'total_cholesterol_mg_dl': 241,
            'triglycerides_mg_dl': 359},
 'reported_value': 6.9}
print(calculate("verify-answer", **inputs))
```

```json
{
  "calculator": "verify-answer",
  "method": "structured-replay",
  "method_version": "2.0.0",
  "result": {
    "matches": false,
    "resolved_field": "martin_factor",
    "expected": 7.0,
    "display_value": 7.0,
    "reported_value": 6.9,
    "absolute_difference": 0.1,
    "expected_unit": "1",
    "expected_comparator": "=",
    "unit_checked": false,
    "reason": "numeric_mismatch",
    "original_method": "lipid-panel",
    "original_version": "1.0.0",
    "original_warnings": [
      "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
    ],
    "original_evidence": {
      "type": "published_equation",
      "references": [
        "acc-lipids-2026",
        "sampson-2020",
        "martin-2013",
        "friedewald-1972",
        "lipid-ratios"
      ],
      "datasets": {}
    },
    "original_quality": {
      "complete": true,
      "missing_inputs": [],
      "estimated_inputs": []
    }
  },
  "warnings": [
    "Checks reporting against the same equation only. Review original inputs, source warnings and unit_checked. Optimization and recursive verification are excluded."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "decimal-rounding",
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
