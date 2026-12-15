# Diaries calculations

BioMathKit 3.0.2 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[dietary-change](#dietary-change) · [energy-balance](#energy-balance) · [nutrient-gaps](#nutrient-gaps) · [protein-distribution](#protein-distribution) · [supplement-schedule](#supplement-schedule)

## dietary-change

`POST /v2/calculate/dietary-change` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**daily-mean-change** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Subtract complete period means per nutrient. Relative change uses the first period as baseline.

Keep diary methods and nutrient units comparable. Missing days suppress the change. A zero baseline has no relative change.



Sources include [dri-assessment](../references.md#dri-assessment).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `keys` | array of string | Yes | Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients. min items `1`, max items `92` |
| `before` | array of Amounts or null | Yes | Earlier consecutive daily nutrient maps including nulls. min items `1`, max items `366` |
| `after` | array of Amounts or null | Yes | Later consecutive daily nutrient maps including nulls. min items `1`, max items `366` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | DietaryChangeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.differences` | map of Comparison | Yes | Changes by nutrient and unit. |
| `result.differences{}.before_mean` | number or null | Yes | Mean across observed days before the change. |
| `result.differences{}.after_mean` | number or null | Yes | Mean across observed days after the change. |
| `result.differences{}.before_days` | integer | Yes | Reported days in the earlier period. |
| `result.differences{}.after_days` | integer | Yes | Reported days in the later period. |
| `result.differences{}.change` | number or null | Yes | Last minus first in the original unit. |
| `result.differences{}.relative_percent` | number or null | Yes | Relative change from a nonzero baseline in percent. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/dietary-change \
  -H 'Content-Type: application/json' \
  -d '{
  "keys": [
    "fiber_g"
  ],
  "before": [
    {
      "fiber_g": 20
    }
  ],
  "after": [
    {
      "fiber_g": 25
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'after': [{'fiber_g': 25}],
 'before': [{'fiber_g': 20}],
 'keys': ['fiber_g']}
print(calculate("dietary-change", **inputs))
```

```json
{
  "calculator": "dietary-change",
  "method": "daily-mean-change",
  "method_version": "1.0.0",
  "result": {
    "differences": {
      "fiber_g": {
        "before_mean": 20.0,
        "after_mean": 25.0,
        "before_days": 1,
        "after_days": 1,
        "change": 5.0,
        "relative_percent": 25.0
      }
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "dri-assessment"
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

## energy-balance

`POST /v2/calculate/energy-balance` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**recorded-energy** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Daily difference = energy intake − total energy expenditure. Average only observed pairs.

Use complete, same-day totals. No prediction of weight change. Estimated expenditure and food logs carry uncertainty.



Sources include [dri-energy-2023](../references.md#dri-energy-2023), [atwater](../references.md#atwater).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `days` | array of EnergyDay or null | Yes | Chronological daily energy pairs. Use null for a missing day. min items `1`, max items `366` |
| `estimated_expenditure` | boolean | Yes | True when energy expenditure is estimated. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EnergyBalanceResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.daily_kcal` | array of number or null | Yes | Intake minus expenditure by day, null for incomplete pairs. |
| `result.total_kcal` | number or null | Yes | Total difference in kcal for a complete period. |
| `result.mean_kcal_day` | number or null | Yes | Average difference across complete daily pairs. |
| `result.observed_days` | integer | Yes | Days reporting this nutrient. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/energy-balance \
  -H 'Content-Type: application/json' \
  -d '{
  "estimated_expenditure": true,
  "days": [
    {
      "intake_kcal": 2050,
      "expenditure_kcal": 2100
    },
    {
      "intake_kcal": 2000,
      "expenditure_kcal": 2250
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'days': [{'expenditure_kcal': 2100, 'intake_kcal': 2050},
          {'expenditure_kcal': 2250, 'intake_kcal': 2000}],
 'estimated_expenditure': True}
print(calculate("energy-balance", **inputs))
```

```json
{
  "calculator": "energy-balance",
  "method": "recorded-energy",
  "method_version": "1.0.0",
  "result": {
    "daily_kcal": [
      -50.0,
      -250.0
    ],
    "total_kcal": -300.0,
    "mean_kcal_day": -150.0,
    "observed_days": 2
  },
  "warnings": [],
  "notes": [
    "The balance uses estimated energy expenditure."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "dri-energy-2023",
      "atwater"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": [
      "expenditure_kcal"
    ]
  }
}
```

## nutrient-gaps

`POST /v2/calculate/nutrient-gaps` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**recorded-gaps** · Revision 1.0.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Rank complete daily means by positive shortfall as a percentage of RDA or AI. Report EAR separately when available.

Describes recorded days only. A gap does not establish deficiency. Compare like forms and one life stage. US/Canada needs local DRI files.

Supply one age field or both ISO dates, never both forms. Use the same nutrient IDs in keys and daily records. Incomplete series have no shortfall. An AI comparison cannot establish deficiency.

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
| `profile` | `us_canada`, `efsa` | No | Reference system for the comparison. default `"us_canada"` |
| `keys` | array of string | Yes | Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients. min items `1`, max items `92` |
| `records` | array of Amounts or null | Yes | One nutrient map per consecutive day. Use null for gaps and canonical keys with units. min items `1`, max items `366` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | NutrientGapsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.calendar_days` | integer | Yes | Days in the diary including gaps. |
| `result.comparisons` | array of Gap | Yes | Nutrients ranked by relative shortfall with unrankable entries last. |
| `result.comparisons[].nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. |
| `result.comparisons[].observed_days` | integer | Yes | Days reporting this nutrient. |
| `result.comparisons[].mean` | number or null | Yes | Mean across observed days. |
| `result.comparisons[].reference_type` | string or null | Yes | RDA or AI used for the descriptive gap, if available. |
| `result.comparisons[].reference_value` | number or null | Yes | Reference in the unit of the nutrient ID. |
| `result.comparisons[].gap` | number or null | Yes | Positive reference shortfall in nutrient units. Null for incomplete days. |
| `result.comparisons[].percent_short` | number or null | Yes | Positive gap as percent of the reference. |
| `result.comparisons[].targets` | map of number | Yes | Reference amounts in the same unit per day. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-gaps \
  -H 'Content-Type: application/json' \
  -d '{
  "profile": "efsa",
  "age_years": 33,
  "sex": "female",
  "keys": [
    "magnesium_mg",
    "vitamin_d_mcg"
  ],
  "records": [
    {
      "magnesium_mg": 240,
      "vitamin_d_mcg": 8
    },
    {
      "magnesium_mg": 300,
      "vitamin_d_mcg": 12
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 33,
 'keys': ['magnesium_mg', 'vitamin_d_mcg'],
 'profile': 'efsa',
 'records': [{'magnesium_mg': 240, 'vitamin_d_mcg': 8},
             {'magnesium_mg': 300, 'vitamin_d_mcg': 12}],
 'sex': 'female'}
print(calculate("nutrient-gaps", **inputs))
```

```json
{
  "calculator": "nutrient-gaps",
  "method": "recorded-gaps",
  "method_version": "1.0.0",
  "result": {
    "calendar_days": 2,
    "comparisons": [
      {
        "nutrient": "vitamin_d_mcg",
        "observed_days": 2,
        "mean": 10.0,
        "reference_type": "AI",
        "reference_value": 15.0,
        "gap": 5.0,
        "percent_short": 33.333333333333336,
        "targets": {
          "AI": 15.0
        }
      },
      {
        "nutrient": "magnesium_mg",
        "observed_days": 2,
        "mean": 270.0,
        "reference_type": "AI",
        "reference_value": 300.0,
        "gap": 30.0,
        "percent_short": 10.0,
        "targets": {
          "AI": 300.0
        }
      }
    ]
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
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## protein-distribution

`POST /v2/calculate/protein-distribution` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**protein-shares** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Sum consumed protein per source and meal. Divide complete totals by body mass or total protein for relative values.

Source categories are supplied by the caller. Unknown origin stays separate. Missing grams suppress percentages. No protein prescription.



Sources include [usda-portion](../references.md#usda-portion), [proteins](../references.md#proteins).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `items` | array of ProteinPortion | Yes | One row per consumed protein contribution with a unique ID. min items `1`, max items `256` |
| `items[].id` | string | Yes | Stable calculator ID. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `items[].meal` | string | Yes | Caller-provided meal identifier. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `items[].source` | `plant`, `animal`, `other`, `unknown` | Yes | Caller-classified protein source. Keep unclassified portions unknown. |
| `items[].protein_g` | number or null | Yes | Consumed grams of protein or null when unreported. ≥ `0`, ≤ `10000000.0` |
| `weight_kg` | number or null | No | Measured body mass in kilograms. ≤ `700`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ProteinDistributionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.total_g` | number or null | Yes | Complete protein total in grams. |
| `result.known_g` | number | Yes | Reported protein subtotal in grams. |
| `result.g_per_kg` | number or null | Yes | Daily reference protein per kg in grams. |
| `result.source_g` | map of number or null | Yes | Grams by declared protein source. |
| `result.meal_g` | map of number or null | Yes | Grams by meal. |
| `result.source_percent` | map of number or null | Yes | Share of protein by source. |
| `result.meal_percent` | map of number or null | Yes | Share of protein by meal. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/protein-distribution \
  -H 'Content-Type: application/json' \
  -d '{
  "items": [
    {
      "id": "a",
      "source": "plant",
      "meal": "breakfast",
      "protein_g": 12
    },
    {
      "id": "b",
      "source": "animal",
      "meal": "lunch",
      "protein_g": 28
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'items': [{'id': 'a',
            'meal': 'breakfast',
            'protein_g': 12,
            'source': 'plant'},
           {'id': 'b',
            'meal': 'lunch',
            'protein_g': 28,
            'source': 'animal'}]}
print(calculate("protein-distribution", **inputs))
```

```json
{
  "calculator": "protein-distribution",
  "method": "protein-shares",
  "method_version": "1.0.0",
  "result": {
    "total_g": 40.0,
    "known_g": 40.0,
    "g_per_kg": null,
    "source_g": {
      "plant": 12.0,
      "animal": 28.0
    },
    "meal_g": {
      "breakfast": 12.0,
      "lunch": 28.0
    },
    "source_percent": {
      "plant": 30.0,
      "animal": 70.0
    },
    "meal_percent": {
      "breakfast": 30.0,
      "lunch": 70.0
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion",
      "proteins"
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

## supplement-schedule

`POST /v2/calculate/supplement-schedule` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**scheduled-exposure** · Revision 1.0.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Apply the source-specific upper limit separately each day for one nutrient form. Report overlapping products, peak, and mean only over a complete schedule.

One daily amount per product. Use zero for a confirmed day off and null for unknown. A daily comparison cannot establish safety. No dose advice. US/Canada needs local DRI files.

Supply one age field or both ISO dates, never both forms. Align every array to the same calendar days. exclude_ids removes whole products from the scenario. Leave unknown amounts null.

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
| `nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `profile` | `us_canada`, `efsa` | No | Reference system for the comparison. default `"us_canada"` |
| `food` | array of number or null | Yes | Daily natural food amounts excluding fortification. Include null placeholders. min items `1`, max items `366` |
| `fortified` | array of number or null | Yes | Daily fortification amounts, in the same form and units as food and supplements. min items `1`, max items `366` |
| `products` | array of Product | Yes | Products contributing the same nutrient form. Days must align with food and fortification. min items `1`, max items `50` |
| `products[].id` | string | Yes | Stable calculator ID. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `products[].amounts` | array of number or null | Yes | Consecutive daily nutrient amounts in the indicated unit. Zero for off days, null for unknown. min items `1`, max items `366` |
| `exclude_ids` | array of string | No | Product IDs to omit from this scenario. max items `50`, each pattern `^[a-zA-Z0-9._-]{1,64}$` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SupplementScheduleResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. |
| `result.ul` | number or null | Yes | Tolerable upper intake level per day, null when unavailable. |
| `result.scope` | string | Yes | Sources included in the comparison. |
| `result.daily` | array of ExposureDay | Yes | Complete observed daily amounts in the nutrient unit. |
| `result.daily[].day_index` | integer | Yes | Day number starting at 1. |
| `result.daily[].total` | number or null | Yes | Sum across the three exposure sources. |
| `result.daily[].compared` | number or null | Yes | Daily amount within the source scope of the upper limit. |
| `result.daily[].above_ul` | boolean or null | Yes | Whether the applicable exposure exceeds the upper level, if established. |
| `result.daily[].active_ids` | array of string | Yes | Products with a positive recorded contribution. |
| `result.daily[].overlap` | boolean or null | Yes | Multiple products contributed on this day, or null if indeterminate. |
| `result.mean_daily` | number or null | Yes | Mean across a complete calendar including confirmed off days. |
| `result.peak_daily` | number or null | Yes | Maximum combined intake over a complete calendar. |
| `result.days_above_ul` | array of integer | Yes | One-based days with a known comparison above the limit. |
| `result.overlap_days` | array of integer | Yes | One-based days with confirmed product overlap. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/supplement-schedule \
  -H 'Content-Type: application/json' \
  -d '{
  "profile": "efsa",
  "nutrient": "magnesium_mg",
  "sex": "female",
  "age_years": 30,
  "food": [
    200,
    200
  ],
  "fortified": [
    0,
    0
  ],
  "products": [
    {
      "id": "A",
      "amounts": [
        100,
        100
      ]
    },
    {
      "id": "B",
      "amounts": [
        200,
        0
      ]
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 30,
 'food': [200, 200],
 'fortified': [0, 0],
 'nutrient': 'magnesium_mg',
 'products': [{'amounts': [100, 100], 'id': 'A'},
              {'amounts': [200, 0], 'id': 'B'}],
 'profile': 'efsa',
 'sex': 'female'}
print(calculate("supplement-schedule", **inputs))
```

```json
{
  "calculator": "supplement-schedule",
  "method": "scheduled-exposure",
  "method_version": "1.0.0",
  "result": {
    "nutrient": "magnesium_mg",
    "ul": 250.0,
    "scope": "added_and_supplemental",
    "daily": [
      {
        "day_index": 1,
        "total": 500.0,
        "compared": 300.0,
        "above_ul": true,
        "active_ids": [
          "A",
          "B"
        ],
        "overlap": true
      },
      {
        "day_index": 2,
        "total": 300.0,
        "compared": 100.0,
        "above_ul": false,
        "active_ids": [
          "A"
        ],
        "overlap": false
      }
    ],
    "mean_daily": 400.0,
    "peak_daily": 500.0,
    "days_above_ul": [
      1
    ],
    "overlap_days": [
      1
    ]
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
