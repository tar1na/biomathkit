# Conversion calculations

BioMathKit 3.0.2 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[concentration](#concentration) · [salt-sodium](#salt-sodium)

## concentration

`POST /v2/calculate/concentration` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**si-conversion** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

mg/dL × analyte factor → mmol/L. Inverse divides by the same factor.

Factors are specific to the named analyte.



Sources include [si](../references.md#si).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `analyte` | `glucose`, `cholesterol`, `triglycerides` | Yes | Substance whose conversion factor to use. |
| `unit` | `mg/dL`, `mmol/L` | Yes | Unit of the accompanying measurement. |
| `value` | number | Yes | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ConcentrationResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.value` | number | Yes | Numeric measurement in the indicated unit. |
| `result.unit` | string | Yes | Unit of the accompanying measurement. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/concentration \
  -H 'Content-Type: application/json' \
  -d '{
  "analyte": "glucose",
  "unit": "mg/dL",
  "value": 100
}'
```

```python
from biomathkit import calculate

inputs = {'analyte': 'glucose', 'unit': 'mg/dL', 'value': 100}
print(calculate("concentration", **inputs))
```

```json
{
  "calculator": "concentration",
  "method": "si-conversion",
  "method_version": "1.0.0",
  "result": {
    "value": 5.55,
    "unit": "mmol/L"
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "si"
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

## salt-sodium

`POST /v2/calculate/salt-sodium` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**nacl** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Sodium mg = NaCl g × 1000 × 22.99 / 58.44

Pure sodium chloride only.



Sources include [salt](../references.md#salt).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `value` | number | Yes | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0` |
| `unit` | `salt_g`, `sodium_mg` | Yes | Unit of the accompanying measurement. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SaltSodiumResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.salt_g` | number | Yes | Mass of pure sodium chloride in grams. |
| `result.sodium_mg` | number | Yes | Mass of sodium in milligrams. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/salt-sodium \
  -H 'Content-Type: application/json' \
  -d '{
  "unit": "salt_g",
  "value": 58.44
}'
```

```python
from biomathkit import calculate

inputs = {'unit': 'salt_g', 'value': 58.44}
print(calculate("salt-sodium", **inputs))
```

```json
{
  "calculator": "salt-sodium",
  "method": "nacl",
  "method_version": "1.0.0",
  "result": {
    "salt_g": 58.44,
    "sodium_mg": 22990.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "salt"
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
