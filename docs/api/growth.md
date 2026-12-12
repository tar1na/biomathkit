# Growth calculations

BioMathKit 1.0.0rc6 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[bmi-for-age](#bmi-for-age) · [head-circumference-for-age](#head-circumference-for-age) · [height-for-age](#height-for-age) · [weight-for-age](#weight-for-age) · [weight-for-length-height](#weight-for-length-height)

Source: CDC/NCHS. The [2022 extended BMI data](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm) are freely available. Use of these data and links implies no endorsement by CDC, ATSDR, HHS or the U.S. Government.

## bmi-for-age

`POST /v1/calculate/bmi-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**bmi-lms** · Revision 1.0.0 · Birth to under 20 years, depending on reference

**Calculation**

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
| `calculator` | string | Yes | Registry ID used in /v1/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BmiForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.bmi_kg_m2` | number | Yes | Body mass index in kg/m². |
| `result.category` | string | Yes | Classification in the cited method’s population. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `references` | array of string | Yes | Source identifiers resolved by GET /v1/references. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v1/calculate/bmi-for-age \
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
  "references": [
    "who-2006",
    "who-2007",
    "cdc-2022"
  ]
}
```

## head-circumference-for-age

`POST /v1/calculate/head-circumference-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through day 1826

**Calculation**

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
| `calculator` | string | Yes | Registry ID used in /v1/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HeadCircumferenceForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `references` | array of string | Yes | Source identifiers resolved by GET /v1/references. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v1/calculate/head-circumference-for-age \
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
  "references": [
    "who-2006"
  ]
}
```

## height-for-age

`POST /v1/calculate/height-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through completed month 228

**Calculation**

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
| `calculator` | string | Yes | Registry ID used in /v1/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HeightForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `references` | array of string | Yes | Source identifiers resolved by GET /v1/references. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v1/calculate/height-for-age \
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
  "references": [
    "who-2006",
    "who-2007"
  ]
}
```

## weight-for-age

`POST /v1/calculate/weight-for-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through completed month 120

**Calculation**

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
| `calculator` | string | Yes | Registry ID used in /v1/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WeightForAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `references` | array of string | Yes | Source identifiers resolved by GET /v1/references. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v1/calculate/weight-for-age \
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
  "references": [
    "who-2006",
    "who-2007"
  ]
}
```

## weight-for-length-height

`POST /v1/calculate/weight-for-length-height` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-lms** · Revision 1.0.0 · Birth through day 1826

**Calculation**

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
| `calculator` | string | Yes | Registry ID used in /v1/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WeightForLengthHeightResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.indicator` | string | Yes | Weight-for-length (wfl) or weight-for-height (wfh). |
| `result.reference` | string | Yes | Growth standard or reference series used. |
| `result.z_score` | number | Yes | Standard deviation score relative to the selected growth reference. |
| `result.percentile` | number | Yes | Percentile in the reference distribution on a 0 to 100 scale. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `references` | array of string | Yes | Source identifiers resolved by GET /v1/references. |

### Example

```sh
curl -fsS http://127.0.0.1:8000/v1/calculate/weight-for-length-height \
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
  "references": [
    "who-2006"
  ]
}
```
