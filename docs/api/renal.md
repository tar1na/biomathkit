# Renal calculations

BioMathKit 3.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[egfr](#egfr) · [egfr-u25](#egfr-u25) · [urine-acr](#urine-acr)

## egfr

`POST /v2/calculate/egfr` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**ckd-epi-2021** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

2021 CKD-EPI creatinine, or combined creatinine and cystatin C when both are supplied. Indexed mL/min/1.73 m².

Adults with stable kidney function. Use IDMS-traceable serum creatinine and standardized cystatin C. For ages 18–25 consider the separate U25 estimate. No staging or dosing.



Sources include [ckd-epi-2021](../references.md#ckd-epi-2021).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `creatinine_mg_dl` | number | Yes | Creatinine in mg/dL in the required specimen. ≤ `10000000.0`, > `0` |
| `cystatin_c_mg_l` | number or null | No | Standardized serum cystatin C in mg/L. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EgfrResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.egfr_ml_min_1_73m2` | number | Yes | Estimated filtration rate indexed to 1.73 m² in mL/min/1.73 m². |
| `result.equation` | string | Yes | Creatinine-only or combined 2021 CKD-EPI equation. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/egfr \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "sex": "male",
  "creatinine_mg_dl": 0.9
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50, 'creatinine_mg_dl': 0.9, 'sex': 'male'}
print(calculate("egfr", **inputs))
```

```json
{
  "calculator": "egfr",
  "method": "ckd-epi-2021",
  "method_version": "1.0.0",
  "result": {
    "egfr_ml_min_1_73m2": 104.0490129932253,
    "equation": "ckd-epi-2021-cr"
  },
  "warnings": [
    "Adults with stable kidney function. Use IDMS-traceable serum creatinine and standardized cystatin C. For ages 18–25 consider the separate U25 estimate. No staging or dosing."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "ckd-epi-2021"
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

## egfr-u25

`POST /v2/calculate/egfr-u25` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**ckid-u25** · Revision 1.0.0 · 1 ≤ age < 25 years

**Calculation**

Evidence type `published_equation`

CKiD U25 κ × height (m) / creatinine and κ / cystatin C. Average when both are available. Indexed mL/min/1.73 m².

Ages 1 through 25 with mild to moderate CKD. Standardized assays. Cystatin C alone may underestimate GFR in healthy people. Compare adult CKD-EPI at 18–25.



Sources include [ckid-u25](../references.md#ckid-u25).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `1`, ≤ `25` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `height_cm` | number or null | No | Standing height in centimetres. ≤ `300`, > `0`, default `null` |
| `creatinine_mg_dl` | number or null | No | Creatinine in mg/dL in the required specimen. ≤ `10000000.0`, > `0`, default `null` |
| `cystatin_c_mg_l` | number or null | No | Standardized serum cystatin C in mg/L. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EgfrU25Result | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.egfr_ml_min_1_73m2` | number | Yes | Estimated filtration rate indexed to 1.73 m² in mL/min/1.73 m². |
| `result.creatinine_estimate` | number or null | Yes | Creatinine-based eGFR in mL/min/1.73 m². |
| `result.cystatin_estimate` | number or null | Yes | Cystatin C estimate in mL/min/1.73 m². |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/egfr-u25 \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 12,
  "sex": "female",
  "height_cm": 150,
  "creatinine_mg_dl": 0.75
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 12,
 'creatinine_mg_dl': 0.75,
 'height_cm': 150,
 'sex': 'female'}
print(calculate("egfr-u25", **inputs))
```

```json
{
  "calculator": "egfr-u25",
  "method": "ckid-u25",
  "method_version": "1.0.0",
  "result": {
    "egfr_ml_min_1_73m2": 72.2,
    "creatinine_estimate": 72.2,
    "cystatin_estimate": null
  },
  "warnings": [
    "Ages 1 through 25 with mild to moderate CKD. Standardized assays. Cystatin C alone may underestimate GFR in healthy people. Compare adult CKD-EPI at 18–25."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "ckid-u25"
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

## urine-acr

`POST /v2/calculate/urine-acr` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**spot-uacr** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Spot urine albumin (mg/L) × 100 / urine creatinine (mg/dL). Also report mg/mmol.

Use the same spot urine sample for both measurements. No serum inputs or 24-hour excretion estimate.



Sources include [urine-acr](../references.md#urine-acr), [cdc-urine](../references.md#cdc-urine), [mayo-si](../references.md#mayo-si).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `albumin_mg_l` | number | Yes | Spot urine albumin in mg/L. ≥ `0`, ≤ `10000000.0` |
| `creatinine_mg_dl` | number | Yes | Spot urine creatinine in mg/dL. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | UrineAcrResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.mg_g` | number | Yes | Urine albumin in mg per gram of creatinine. |
| `result.mg_mmol` | number | Yes | Urine albumin in mg per mmol creatinine. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/urine-acr \
  -H 'Content-Type: application/json' \
  -d '{
  "albumin_mg_l": 24,
  "creatinine_mg_dl": 80
}'
```

```python
from biomathkit import calculate

inputs = {'albumin_mg_l': 24, 'creatinine_mg_dl': 80}
print(calculate("urine-acr", **inputs))
```

```json
{
  "calculator": "urine-acr",
  "method": "spot-uacr",
  "method_version": "1.0.0",
  "result": {
    "mg_g": 30.0,
    "mg_mmol": 3.39366515837104
  },
  "warnings": [
    "Use the same spot urine sample for both measurements. No serum inputs or 24-hour excretion estimate."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "urine-acr",
      "cdc-urine",
      "mayo-si"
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
