# Anthropometry calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[bmi](#bmi) · [body-adiposity-index](#body-adiposity-index) · [body-fat](#body-fat) · [body-shape](#body-shape) · [body-surface-area](#body-surface-area) · [fat-free-mass-index](#fat-free-mass-index) · [lean-body-mass](#lean-body-mass) · [reference-weight](#reference-weight) · [waist-ratios](#waist-ratios)

## bmi

`POST /v2/calculate/bmi` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**quetelet** · Revision 1.0.0 · 20 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

BMI = kg / m². Class boundaries 18.5, 25, 30, 35, 40.

CDC adult categories from age 20. Use bmi-for-age for younger people.



Sources include [cdc-adult](../references.md#cdc-adult).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `20`, < `125` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BmiResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.bmi_kg_m2` | number | Yes | Body mass index in kg/m². |
| `result.category` | string | Yes | Classification in the cited method’s population. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/bmi \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "height_cm": 180,
  "weight_kg": 81
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50, 'height_cm': 180, 'weight_kg': 81}
print(calculate("bmi", **inputs))
```

```json
{
  "calculator": "bmi",
  "method": "quetelet",
  "method_version": "1.0.0",
  "result": {
    "bmi_kg_m2": 25.0,
    "category": "overweight"
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "cdc-adult"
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

## body-adiposity-index

`POST /v2/calculate/body-adiposity-index` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**bergman** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

hip_cm / height_m^1.5 − 18

Population dependent estimate from adult cohorts.



Sources include [bergman-2011](../references.md#bergman-2011).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `hip_cm` | number | Yes | Hip circumference in centimetres. ≤ `300`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BodyAdiposityIndexResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.bai` | number | Yes | Body adiposity index from hip circumference and height. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/body-adiposity-index \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 35,
  "hip_cm": 100,
  "height_cm": 180
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 35, 'height_cm': 180, 'hip_cm': 100}
print(calculate("body-adiposity-index", **inputs))
```

```json
{
  "calculator": "body-adiposity-index",
  "method": "bergman",
  "method_version": "1.0.0",
  "result": {
    "bai": 23.408666249996102
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "bergman-2011"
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

## body-fat

`POST /v2/calculate/body-fat` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**hodgdon-beckett-siri** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Fat % = 495/density − 450. Density uses sex-specific log10 circumference and height in cm.

Adult US Navy cohorts. Men measure abdomen at navel. Women measure natural waist and hips.

For men provide abdomen_cm only, for women waist_cm and hip_cm only. The circumference sum must exceed neck_cm.

Sources include [navy-1984](../references.md#navy-1984).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `neck_cm` | number | Yes | Neck circumference in centimetres. ≤ `300`, > `0` |
| `abdomen_cm` | number or null | No | Abdominal circumference at the navel in centimetres. ≤ `300`, > `0`, default `null` |
| `waist_cm` | number or null | No | Waist circumference in centimetres, using the specified protocol. ≤ `300`, > `0`, default `null` |
| `hip_cm` | number or null | No | Hip circumference in centimetres. ≤ `300`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BodyFatResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.body_fat_percent` | number | Yes | Body fat as a percentage of weight, on a 0 to 100 scale. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/body-fat \
  -H 'Content-Type: application/json' \
  -d '{
  "sex": "male",
  "age_years": 40,
  "neck_cm": 40,
  "abdomen_cm": 90,
  "height_cm": 180
}'
```

```python
from biomathkit import calculate

inputs = {'abdomen_cm': 90,
 'age_years': 40,
 'height_cm': 180,
 'neck_cm': 40,
 'sex': 'male'}
print(calculate("body-fat", **inputs))
```

```json
{
  "calculator": "body-fat",
  "method": "hodgdon-beckett-siri",
  "method_version": "1.0.0",
  "result": {
    "body_fat_percent": 18.367495150229843
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "navy-1984"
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

## body-shape

`POST /v2/calculate/body-shape` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**absi-bri-conicity** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

ABSI = waist_m / (BMI^(2/3) √height_m). BRI = 364.2 − 365.5 √(1 − (waist/(π height))²). Conicity = waist_m / (0.109 √(kg/m)).

Raw indices only. Follow each study's waist measurement protocol.



Sources include [krakauer-2012](../references.md#krakauer-2012), [thomas-2013](../references.md#thomas-2013), [valdez-1993](../references.md#valdez-1993).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `waist_cm` | number | Yes | Waist circumference in centimetres, using the specified protocol. ≤ `300`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BodyShapeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.absi` | number | Yes | A Body Shape Index using metres and kilograms. |
| `result.bri` | number | Yes | Dimensionless body roundness index. |
| `result.conicity` | number | Yes | Dimensionless conicity index. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/body-shape \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "height_cm": 180,
  "weight_kg": 81,
  "waist_cm": 90
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'height_cm': 180,
 'waist_cm': 90,
 'weight_kg': 81}
print(calculate("body-shape", **inputs))
```

```json
{
  "calculator": "body-shape",
  "method": "absi-bri-conicity",
  "method_version": "1.0.0",
  "result": {
    "absi": 0.07845962916070984,
    "bri": 3.3588030217017035,
    "conicity": 1.2308631068806182
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "krakauer-2012",
      "thomas-2013",
      "valdez-1993"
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

## body-surface-area

`POST /v2/calculate/body-surface-area` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**mosteller** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

√(height_cm × weight_kg / 3600)

Geometric estimate only.



Sources include [mosteller-1987](../references.md#mosteller-1987).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BodySurfaceAreaResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.area_m2` | number | Yes | Estimated body surface area in square metres. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/body-surface-area \
  -H 'Content-Type: application/json' \
  -d '{
  "height_cm": 180,
  "weight_kg": 80
}'
```

```python
from biomathkit import calculate

inputs = {'height_cm': 180, 'weight_kg': 80}
print(calculate("body-surface-area", **inputs))
```

```json
{
  "calculator": "body-surface-area",
  "method": "mosteller",
  "method_version": "1.0.0",
  "result": {
    "area_m2": 2.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "mosteller-1987"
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

## fat-free-mass-index

`POST /v2/calculate/fat-free-mass-index` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**ffmi** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

FFM / height_m²

Unadjusted index. Requires an independent body fat estimate.



Sources include [kouri-1995](../references.md#kouri-1995).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `body_fat_percent` | number | Yes | Body fat as a percentage of weight, on a 0 to 100 scale. ≥ `0`, < `100` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FatFreeMassIndexResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.ffmi_kg_m2` | number | Yes | Unadjusted fat-free mass index in kg/m². |
| `result.fat_free_mass_kg` | number | Yes | Fat-free mass in kilograms. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/fat-free-mass-index \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "height_cm": 180,
  "weight_kg": 81,
  "body_fat_percent": 20
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'body_fat_percent': 20,
 'height_cm': 180,
 'weight_kg': 81}
print(calculate("fat-free-mass-index", **inputs))
```

```json
{
  "calculator": "fat-free-mass-index",
  "method": "ffmi",
  "method_version": "1.0.0",
  "result": {
    "ffmi_kg_m2": 19.999999999999996,
    "fat_free_mass_kg": 64.8
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "kouri-1995"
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

## lean-body-mass

`POST /v2/calculate/lean-body-mass` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**boer** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Male 0.407 kg + 0.267 cm − 19.2. Female 0.252 kg + 0.473 cm − 48.3.

Adult regression estimate.



Sources include [boer-1984](../references.md#boer-1984).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | LeanBodyMassResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.lean_mass_kg` | number | Yes | Estimated lean body mass in kilograms. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/lean-body-mass \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "height_cm": 180,
  "weight_kg": 81,
  "sex": "male"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'height_cm': 180,
 'sex': 'male',
 'weight_kg': 81}
print(calculate("lean-body-mass", **inputs))
```

```json
{
  "calculator": "lean-body-mass",
  "method": "boer",
  "method_version": "1.0.0",
  "result": {
    "lean_mass_kg": 61.827
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "boer-1984"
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

## reference-weight

`POST /v2/calculate/reference-weight` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**devine** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

50 (male) or 45.5 (female) + 2.3 kg per inch above 60 inches.

Historical adult equation. No target weight or dosing advice.



Sources include [devine-1974](../references.md#devine-1974).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `height_cm` | number | Yes | Height in centimetres, at least five feet. ≥ `152.4`, ≤ `300` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ReferenceWeightResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.weight_kg` | number | Yes | Historical reference weight in kilograms. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/reference-weight \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 40,
  "sex": "female",
  "height_cm": 152.4
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 40, 'height_cm': 152.4, 'sex': 'female'}
print(calculate("reference-weight", **inputs))
```

```json
{
  "calculator": "reference-weight",
  "method": "devine",
  "method_version": "1.0.0",
  "result": {
    "weight_kg": 45.5
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "devine-1974"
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

## waist-ratios

`POST /v2/calculate/waist-ratios` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**circumference-ratios** · Revision 1.1.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Waist divided by hip or height in the same units. NICE waist-to-height boundaries at 0.4, 0.5 and 0.6.

NICE central adiposity bands apply from age five. Adult BMI must be below 35. Below 0.4 the ratio is unclassified.

Include hip_cm or height_cm, or both. For adults supply weight_kg to enable the BMI eligibility check.

Sources include [who-waist](../references.md#who-waist), [ashwell-2012](../references.md#ashwell-2012), [nice-ng246](../references.md#nice-ng246).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `waist_cm` | number | Yes | Waist circumference in centimetres, using the specified protocol. ≤ `300`, > `0` |
| `hip_cm` | number or null | No | Hip circumference in centimetres. ≤ `300`, > `0`, default `null` |
| `height_cm` | number or null | No | Standing height in centimetres. ≤ `300`, > `0`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `weight_kg` | number or null | No | Measured body mass in kilograms. ≤ `700`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WaistRatiosResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.waist_hip` | number or null | Yes | Waist divided by hip circumference, or null without hip circumference. |
| `result.waist_height` | number or null | Yes | Waist divided by height, or null without height. |
| `result.central_adiposity` | string or null | Yes | Reference band for the waist-to-height ratio when eligible. |
| `result.unclassified_reason` | string or null | Yes | Reason the ratio has no reference band, otherwise null. |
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

### Adolescent

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/waist-ratios \
  -H 'Content-Type: application/json' \
  -d '{
  "waist_cm": 80,
  "hip_cm": 100,
  "height_cm": 160,
  "age_years": 15
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 15,
 'height_cm': 160,
 'hip_cm': 100,
 'waist_cm': 80}
print(calculate("waist-ratios", **inputs))
```

```json
{
  "calculator": "waist-ratios",
  "method": "circumference-ratios",
  "method_version": "1.1.0",
  "result": {
    "waist_hip": 0.8,
    "waist_height": 0.5,
    "central_adiposity": "increased",
    "unclassified_reason": null
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "who-waist",
      "ashwell-2012",
      "nice-ng246"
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

### Adult with weight

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/waist-ratios \
  -H 'Content-Type: application/json' \
  -d '{
  "waist_cm": 82,
  "height_cm": 162,
  "weight_kg": 72,
  "age_years": 45
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 45,
 'height_cm': 162,
 'waist_cm': 82,
 'weight_kg': 72}
print(calculate("waist-ratios", **inputs))
```

```json
{
  "calculator": "waist-ratios",
  "method": "circumference-ratios",
  "method_version": "1.1.0",
  "result": {
    "waist_hip": null,
    "waist_height": 0.5061728395061729,
    "central_adiposity": "increased",
    "unclassified_reason": null
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "who-waist",
      "ashwell-2012",
      "nice-ng246"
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
