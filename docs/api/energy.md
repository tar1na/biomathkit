# Energy calculations

BioMathKit 2.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[energy-requirement](#energy-requirement) · [resting-energy](#resting-energy) · [tdee](#tdee)

## energy-requirement

`POST /v2/calculate/energy-requirement` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**dri-2023** · Revision 1.1.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

EER = intercept + a × years + b × cm + c × kg + growth or life-stage cost.

Supply activity or PAL from age three and neither before three. Under two use recumbent length in height_cm. Term infants only.

Supply one age field or both ISO dates, never both forms. Before age three omit PAL and activity. From age three supply exactly one. From gestational week 14 include pre_pregnancy_bmi. Pregnancy and lactation are mutually exclusive and require the female reference from ages 14 through 50.

Sources include [dri-energy-2023](../references.md#dri-energy-2023).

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
| `height_cm` | number | Yes | Stature in cm. Use recumbent length before age two. ≤ `300`, > `0` |
| `activity` | `inactive`, `low_active`, `active`, `very_active` or null | No | Activity band for the method and age group. default `null` |
| `pal` | number or null | No | Dimensionless physical activity level for the selected method. ≥ `1`, < `2.5`, default `null` |
| `gestation_weeks` | integer or null | No | Completed gestational weeks. Omit outside pregnancy. ≥ `1`, ≤ `42`, default `null` |
| `pre_pregnancy_bmi` | number or null | No | Pre-pregnancy BMI in kg/m². Required only from week 14. ≤ `100`, > `0`, default `null` |
| `breastfeeding` | `months_0_6`, `months_7_12` or null | No | Postpartum feeding period. Omit outside lactation. default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EnergyRequirementResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.kcal_day` | number | Yes | Estimated daily energy in kcal/day. |
| `result.activity` | string or null | Yes | Activity band for the method and age group. |
| `result.adjustment_kcal_day` | number | Yes | Growth or life-stage component in kcal/day, already included. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `evidence` | Evidence | Yes | Method classification, source IDs and exact reference files used. |
| `evidence.type` | string | Yes | Category of evidence supporting the method. |
| `evidence.references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |
| `evidence.datasets` | map of string | Yes | Reference filenames mapped to SHA-256 checksums used for this result. |
| `quality` | Quality | Yes | Completeness of requested inputs, independent of clinical validity. |
| `quality.complete` | boolean | Yes | No required contribution to the requested quantities is missing. |
| `quality.missing_inputs` | array of string | Yes | Missing contributions or intervals. |
| `quality.estimated_inputs` | array of string | Yes | Contributions explicitly marked as estimated by the caller. |

### Newborn

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/energy-requirement \
  -H 'Content-Type: application/json' \
  -d '{
  "sex": "male",
  "age_days": 0,
  "height_cm": 50,
  "weight_kg": 3.5
}'
```

```python
from biomathkit import calculate

inputs = {'age_days': 0,
 'height_cm': 50,
 'sex': 'male',
 'weight_kg': 3.5}
print(calculate("energy-requirement", **inputs))
```

```json
{
  "calculator": "energy-requirement",
  "method": "dri-2023",
  "method_version": "1.1.0",
  "result": {
    "kcal_day": 427.26,
    "activity": null,
    "adjustment_kcal_day": 200.0
  },
  "warnings": [
    "Supply activity or PAL from age three and neither before three. Under two use recumbent length in height_cm. Term infants only."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "dri-energy-2023"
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

### Adolescent with PAL

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/energy-requirement \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 13,
  "height_cm": 150,
  "weight_kg": 45,
  "sex": "female",
  "pal": 1.6
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 13,
 'height_cm': 150,
 'pal': 1.6,
 'sex': 'female',
 'weight_kg': 45}
print(calculate("energy-requirement", **inputs))
```

```json
{
  "calculator": "energy-requirement",
  "method": "dri-2023",
  "method_version": "1.1.0",
  "result": {
    "kcal_day": 2137.5,
    "activity": "active",
    "adjustment_kcal_day": 30.0
  },
  "warnings": [
    "Supply activity or PAL from age three and neither before three. Under two use recumbent length in height_cm. Term infants only."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "dri-energy-2023"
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

## resting-energy

`POST /v2/calculate/resting-energy` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**resting-energy-regression** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Sex-specific linear equations of weight (kg), height (cm) and age (years).

Resting energy only. Mifflin derivation cohort ages 19–78.

Mifflin requires age 19 through 78. Specify the regression explicitly.

Sources include [mifflin-1990](../references.md#mifflin-1990), [roza-1984](../references.md#roza-1984).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `equation` | `mifflin`, `roza` | Yes | Resting energy regression to use. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | RestingEnergyResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.equation` | string | Yes | Resting energy regression used. |
| `result.kcal_day` | number | Yes | Estimated daily energy in kcal/day. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/resting-energy \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "height_cm": 180,
  "weight_kg": 81,
  "sex": "male",
  "equation": "mifflin"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'equation': 'mifflin',
 'height_cm': 180,
 'sex': 'male',
 'weight_kg': 81}
print(calculate("resting-energy", **inputs))
```

```json
{
  "calculator": "resting-energy",
  "method": "resting-energy-regression",
  "method_version": "1.0.0",
  "result": {
    "equation": "mifflin",
    "kcal_day": 1690.0
  },
  "warnings": [
    "Resting energy only. Mifflin derivation cohort ages 19–78."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "mifflin-1990",
      "roza-1984"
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

## tdee

`POST /v2/calculate/tdee` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**fao-pal** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

TEE (kcal/day) = basal energy (kcal/day) × physical activity level.

Habitual adult activity at energy balance. Supply a basal estimate or measurement and an explicit PAL. No growth, pregnancy or lactation costs.



Sources include [fao-pal](../references.md#fao-pal).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `bmr_kcal_day` | number | Yes | Supplied basal energy expenditure in kcal/day. ≤ `10000000.0`, > `0` |
| `pal` | number | Yes | Dimensionless physical activity level for the selected method. ≥ `1.4`, ≤ `2.4` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | TdeeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.tdee_kcal_day` | number | Yes | Estimated total daily expenditure in kcal/day. |
| `result.activity` | string | Yes | Activity band for the method and age group. |
| `result.pal` | number | Yes | Dimensionless physical activity level for the selected method. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/tdee \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 38,
  "bmr_kcal_day": 1697,
  "pal": 1.75
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 38, 'bmr_kcal_day': 1697, 'pal': 1.75}
print(calculate("tdee", **inputs))
```

```json
{
  "calculator": "tdee",
  "method": "fao-pal",
  "method_version": "1.0.0",
  "result": {
    "tdee_kcal_day": 2969.75,
    "activity": "active_or_moderate",
    "pal": 1.75
  },
  "warnings": [
    "Habitual adult activity at energy balance. Supply a basal estimate or measurement and an explicit PAL. No growth, pregnancy or lactation costs."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "fao-pal"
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
