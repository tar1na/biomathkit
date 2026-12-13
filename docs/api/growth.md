# Growth calculations

BioMathKit 2.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[bmi-for-age](#bmi-for-age) · [head-circumference-for-age](#head-circumference-for-age) · [height-for-age](#height-for-age) · [weight-for-age](#weight-for-age) · [weight-for-length-height](#weight-for-length-height)

Source: CDC/NCHS. The [2022 extended BMI data](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm) are freely available. Use of these data and links implies no endorsement by CDC, ATSDR, HHS or the U.S. Government.

## bmi-for-age

`POST /v2/calculate/bmi-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**bmi-lms** · Revision 1.0.0 · Birth to under 20 years, depending on reference

**Calculation**

Evidence type `reference_lookup`

z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3. CDC uses the extended half-normal distribution above P95.

WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory.

Supply one age field or both ISO dates, never both forms. Before 24 months use length_cm alone. From 24 months use height_cm alone. Choose who-2006 through day 1826, who-2007 after day 1826 through completed month 228, or cdc-2022 at 24 to under 240 months.

Sources include [who-2006](../references.md#who-2006), [who-2007](../references.md#who-2007), [cdc-2022](../references.md#cdc-2022).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `length_cm` | number or null | No | Recumbent length in centimetres before 24 months. ≤ `300`, > `0`, default `null` |
| `height_cm` | number or null | No | Standing height in centimetres. ≤ `300`, > `0`, default `null` |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `reference` | `who-2006`, `who-2007`, `cdc-2022` | Yes | Growth standard or reference series used. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BmiForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.bmi_kg_m2` | number | Yes | Body mass index in kg/m². |
| `result.category` | string | Yes | Classification in the cited method’s population. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/bmi-for-age \
  -H 'Content-Type: application/json' \
  -d '{
  "sex": "male",
  "age_months": 166.59,
  "height_cm": 153.7,
  "weight_kg": 50.7,
  "reference": "who-2007"
}'
```

```python
from biomathkit import calculate

inputs = {'age_months': 166.59,
 'height_cm': 153.7,
 'reference': 'who-2007',
 'sex': 'male',
 'weight_kg': 50.7}
print(calculate("bmi-for-age", **inputs))
```

```json
{
  "calculator": "bmi-for-age",
  "method": "bmi-lms",
  "method_version": "1.0.0",
  "result": {
    "bmi_kg_m2": 21.46150749523043,
    "category": "within_reference",
    "reference": "who-2007",
    "z_score": 0.9391241975664769,
    "percentile": 82.6166509022002
  },
  "warnings": [
    "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory."
  ],
  "evidence": {
    "type": "reference_lookup",
    "references": [
      "who-2006",
      "who-2007",
      "cdc-2022"
    ],
    "datasets": {
      "bfa.json": "da712bd9fbe4c0f71ce2f01b7ce3019b185785c59ca39631bc9e1ac299376722"
    }
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## head-circumference-for-age

`POST /v2/calculate/head-circumference-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through day 1826

**Calculation**

Evidence type `reference_lookup`

z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.

Birth through day 1826.

Supply one age field or both ISO dates, never both forms.

Sources include [who-2006](../references.md#who-2006).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `head_cm` | number | Yes | Head circumference in centimetres. ≤ `300`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HeadCircumferenceForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/head-circumference-for-age \
  -H 'Content-Type: application/json' \
  -d '{
  "sex": "male",
  "age_days": 0,
  "head_cm": 34.4618
}'
```

```python
from biomathkit import calculate

inputs = {'age_days': 0, 'head_cm': 34.4618, 'sex': 'male'}
print(calculate("head-circumference-for-age", **inputs))
```

```json
{
  "calculator": "head-circumference-for-age",
  "method": "who-lms",
  "method_version": "1.0.0",
  "result": {
    "reference": "who-2006",
    "z_score": 0.0,
    "percentile": 50.0
  },
  "warnings": [
    "Birth through day 1826."
  ],
  "evidence": {
    "type": "reference_lookup",
    "references": [
      "who-2006"
    ],
    "datasets": {
      "hc.json": "fff413a734dcd85eea76eafd796f48dececcbd9f35c5c90ea3d18befa67a356e"
    }
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## height-for-age

`POST /v2/calculate/height-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through completed month 228

**Calculation**

Evidence type `reference_lookup`

z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.

WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory.

Supply one age field or both ISO dates, never both forms. Before 24 months use length_cm alone. From 24 months use height_cm alone.

Sources include [who-2006](../references.md#who-2006), [who-2007](../references.md#who-2007).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `length_cm` | number or null | No | Recumbent length in centimetres before 24 months. ≤ `300`, > `0`, default `null` |
| `height_cm` | number or null | No | Standing height in centimetres. ≤ `300`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HeightForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/height-for-age \
  -H 'Content-Type: application/json' \
  -d '{
  "sex": "male",
  "age_days": 0,
  "length_cm": 49.8842
}'
```

```python
from biomathkit import calculate

inputs = {'age_days': 0, 'length_cm': 49.8842, 'sex': 'male'}
print(calculate("height-for-age", **inputs))
```

```json
{
  "calculator": "height-for-age",
  "method": "who-lms",
  "method_version": "1.0.0",
  "result": {
    "reference": "who-2006",
    "z_score": 0.0,
    "percentile": 50.0
  },
  "warnings": [
    "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory."
  ],
  "evidence": {
    "type": "reference_lookup",
    "references": [
      "who-2006",
      "who-2007"
    ],
    "datasets": {
      "len.json": "aa04c54dd29adc7144b5602c3c6ef1a31d1efd7867766ab05989f6c546c982d0"
    }
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## weight-for-age

`POST /v2/calculate/weight-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through completed month 120

**Calculation**

Evidence type `reference_lookup`

z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.

WHO weight-for-age covers through completed month 120.

Supply one age field or both ISO dates, never both forms. The upper limit is the end of completed month 120.

Sources include [who-2006](../references.md#who-2006), [who-2007](../references.md#who-2007).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WeightForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/weight-for-age \
  -H 'Content-Type: application/json' \
  -d '{
  "sex": "male",
  "age_days": 0,
  "weight_kg": 3.3464
}'
```

```python
from biomathkit import calculate

inputs = {'age_days': 0, 'sex': 'male', 'weight_kg': 3.3464}
print(calculate("weight-for-age", **inputs))
```

```json
{
  "calculator": "weight-for-age",
  "method": "who-lms",
  "method_version": "1.0.0",
  "result": {
    "reference": "who-2006",
    "z_score": 0.0,
    "percentile": 50.0
  },
  "warnings": [
    "WHO weight-for-age covers through completed month 120."
  ],
  "evidence": {
    "type": "reference_lookup",
    "references": [
      "who-2006",
      "who-2007"
    ],
    "datasets": {
      "wei.json": "b864fb5769a56d9a8df2e0fc2d7a03eecc68f09929244b88b334fd7ee7c6c1fe"
    }
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## weight-for-length-height

`POST /v2/calculate/weight-for-length-height` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through day 1826

**Calculation**

Evidence type `reference_lookup`

z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.

WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory.

Supply one age field or both ISO dates, never both forms. Before 24 months use length_cm alone. From 24 months use height_cm alone.

Sources include [who-2006](../references.md#who-2006).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `length_cm` | number or null | No | Recumbent length in centimetres before 24 months. ≤ `300`, > `0`, default `null` |
| `height_cm` | number or null | No | Standing height in centimetres. ≤ `300`, > `0`, default `null` |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WeightForLengthHeightResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.indicator` | string | Yes | Weight-for-length (wfl) or weight-for-height (wfh). |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/weight-for-length-height \
  -H 'Content-Type: application/json' \
  -d '{
  "sex": "male",
  "age_days": 0,
  "length_cm": 50,
  "weight_kg": 3.3278
}'
```

```python
from biomathkit import calculate

inputs = {'age_days': 0,
 'length_cm': 50,
 'sex': 'male',
 'weight_kg': 3.3278}
print(calculate("weight-for-length-height", **inputs))
```

```json
{
  "calculator": "weight-for-length-height",
  "method": "who-lms",
  "method_version": "1.0.0",
  "result": {
    "indicator": "wfl",
    "reference": "who-2006",
    "z_score": 0.0,
    "percentile": 50.0
  },
  "warnings": [
    "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory."
  ],
  "evidence": {
    "type": "reference_lookup",
    "references": [
      "who-2006"
    ],
    "datasets": {
      "wfl.json": "abfe51a8839754806968e60bf09fd091e9d1ac530f3cbd1c6f8d9b008dd469d2"
    }
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```
