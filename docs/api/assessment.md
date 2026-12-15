# Assessment calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[nutrient-adequacy](#nutrient-adequacy) · [supplement-exposure](#supplement-exposure)

## nutrient-adequacy

`POST /v2/calculate/nutrient-adequacy` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**recorded-intake** · Revision 1.0.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Mean of complete daily totals and ratio to each applicable EAR, AI or RDA in the same unit.

Observed intake only. A value below an AI cannot establish inadequacy. EFSA supports adults for magnesium and vitamin D.

Supply one age field or both ISO dates, never both forms.

Sources include [dri-tables](../references.md#dri-tables), [dri-assessment](../references.md#dri-assessment), [efsa-d](../references.md#efsa-d), [efsa-mg](../references.md#efsa-mg), [efsa-ul](../references.md#efsa-ul).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `stage` | `standard`, `pregnant`, `lactating` | No | Dietary life stage. Pregnancy and lactation tables require ages 14 through 50. default `"standard"` |
| `nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. |
| `profile` | `us_canada`, `efsa` | No | Reference system for the comparison. default `"us_canada"` |
| `daily` | array of number | Yes | Complete observed daily amounts in the nutrient unit. each ≥ `0`, each ≤ `10000000.0`, min items `1`, max items `366` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | NutrientAdequacyResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. |
| `result.profile` | string | Yes | Reference system for the comparison. |
| `result.days` | integer | Yes | Number of days in the interval. |
| `result.mean` | number | Yes | Mean across observed days. |
| `result.targets` | map of number | Yes | Reference amounts in the same unit per day. |
| `result.percent_of_reference` | map of number | Yes | Recorded daily mean divided by each reference amount, as a percentage. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-adequacy \
  -H 'Content-Type: application/json' \
  -d '{
  "nutrient": "calcium_mg",
  "sex": "female",
  "age_years": 25,
  "daily": [
    750,
    950,
    1000
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 25,
 'daily': [750, 950, 1000],
 'nutrient': 'calcium_mg',
 'sex': 'female'}
print(calculate("nutrient-adequacy", **inputs))
```

```json
{
  "calculator": "nutrient-adequacy",
  "method": "recorded-intake",
  "method_version": "1.0.0",
  "result": {
    "nutrient": "calcium_mg",
    "profile": "us_canada",
    "days": 3,
    "mean": 900.0,
    "targets": {
      "EAR": 800.0,
      "RDA": 1000.0
    },
    "percent_of_reference": {
      "EAR": 112.5,
      "RDA": 90.0
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "dri-tables",
      "dri-assessment",
      "efsa-d",
      "efsa-mg",
      "efsa-ul"
    ],
    "datasets": {
      "dri.json": "9121fd1132cd6ed9f7ac8d4b3269284758fd7b34d2571228c72550fcfa3693fa"
    }
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## supplement-exposure

`POST /v2/calculate/supplement-exposure` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**daily-exposure** · Revision 1.0.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Sum separate daily sources. Compare only the forms and sources covered by the applicable upper limit.

Habitual daily exposure. No UL means no comparison. Use preformed retinol, synthetic folic acid or added niacin where relevant. EFSA magnesium covers added dissociable salts and MgO including water.

Supply one age field or both ISO dates, never both forms.

Sources include [dri-tables](../references.md#dri-tables), [dri-assessment](../references.md#dri-assessment), [efsa-d](../references.md#efsa-d), [efsa-mg](../references.md#efsa-mg), [efsa-ul](../references.md#efsa-ul).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `stage` | `standard`, `pregnant`, `lactating` | No | Dietary life stage. Pregnancy and lactation tables require ages 14 through 50. default `"standard"` |
| `nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. |
| `profile` | `us_canada`, `efsa` | No | Reference system for the comparison. default `"us_canada"` |
| `food` | number | Yes | Daily naturally occurring amount, excluding fortification. ≥ `0`, ≤ `10000000.0` |
| `fortified` | number | Yes | Daily added amount in food or water, separate from natural content and supplements. ≥ `0`, ≤ `10000000.0` |
| `supplements` | array of number | Yes | Individual daily supplement contributions in the specified nutrient unit. each ≥ `0`, each ≤ `10000000.0`, max items `100` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SupplementExposureResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. |
| `result.profile` | string | Yes | Reference system for the comparison. |
| `result.total` | number | Yes | Sum across the three exposure sources. |
| `result.compared` | number | Yes | Daily amount within the source scope of the upper limit. |
| `result.scope` | string | Yes | Sources included in the comparison. |
| `result.ul` | number or null | Yes | Tolerable upper intake level per day, null when unavailable. |
| `result.above_ul` | boolean or null | Yes | Whether the applicable exposure exceeds the upper level, if established. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/supplement-exposure \
  -H 'Content-Type: application/json' \
  -d '{
  "profile": "efsa",
  "nutrient": "magnesium_mg",
  "sex": "male",
  "age_years": 40,
  "food": 310,
  "fortified": 40,
  "supplements": [
    150,
    75
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 40,
 'food': 310,
 'fortified': 40,
 'nutrient': 'magnesium_mg',
 'profile': 'efsa',
 'sex': 'male',
 'supplements': [150, 75]}
print(calculate("supplement-exposure", **inputs))
```

```json
{
  "calculator": "supplement-exposure",
  "method": "daily-exposure",
  "method_version": "1.0.0",
  "result": {
    "nutrient": "magnesium_mg",
    "profile": "efsa",
    "total": 575.0,
    "compared": 265.0,
    "scope": "added_and_supplemental",
    "ul": 250.0,
    "above_ul": true
  },
  "warnings": [
    "The compared intake exceeds the applicable upper limit on at least one day."
  ],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "dri-tables",
      "dri-assessment",
      "efsa-d",
      "efsa-mg",
      "efsa-ul"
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
