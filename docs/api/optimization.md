# Optimization calculations

BioMathKit 2.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[diet-optimization](#diet-optimization) · [meal-plan-optimization](#meal-plan-optimization)

## diet-optimization

`POST /v2/calculate/diet-optimization` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**bounded-diet** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `optimization`

Minimize daily cost or absolute gram changes from current intake, plus optional per-100 g penalties. Limits and min/max weights apply per day.

Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred.



Sources include [cost-diet](../references.md#cost-diet), [linear-diet](../references.md#linear-diet), [highs](../references.md#highs).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `candidates` | array of Food | Yes | Unique candidate foods with composition per 100 edible grams. min items `1`, max items `64` |
| `candidates[].id` | string | Yes | Opaque caller-provided identifier, unique within a request. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `candidates[].nutrients` | map of number | Yes | Known amounts per 100 edible grams. Include every constrained nutrient. |
| `candidates[].cost_per_100g` | number | Yes | Price of 100 edible grams in one consistent currency. ≥ `0`, ≤ `10000000.0` |
| `candidates[].min_g` | Grams | No | Minimum daily grams for this candidate. default `0` |
| `candidates[].max_g` | Grams | Yes | Maximum daily grams for this candidate. |
| `candidates[].current_g` | Grams | No | Baseline daily grams for the minimum-change objective. default `0` |
| `candidates[].available_g` | number or null | No | Total available grams across the entire plan. ≥ `0`, ≤ `10000000.0`, default `null` |
| `candidates[].excluded` | boolean | No | Require zero consumption of this candidate. default `false` |
| `candidates[].increment_g` | Step or null | No | Optional fixed portion increment in grams per meal. default `null` |
| `candidates[].max_meals` | SlotCount or null | No | Maximum number of meal appearances over the entire plan. default `null` |
| `candidates[].preference_penalty` | number | No | Additional objective units per 100 g, in currency or deviation grams. ≥ `0`, ≤ `10000000.0`, default `0` |
| `limits` | map of Bound | Yes | Required daily bounds by nutrient identifier. Include energy_kcal for energy constraints. |
| `limits{}.minimum` | number or null | No | Inclusive lower limit in the named nutrient unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `limits{}.maximum` | number or null | No | Inclusive upper limit in the named nutrient unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `objective` | `minimum_cost`, `minimum_change` | No | Minimize monetary cost or absolute gram deviations plus stated penalties. default `"minimum_cost"` |
| `budget` | number or null | No | Maximum total monetary cost across all days. ≥ `0`, ≤ `10000000.0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | DietOptimizationResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.status` | string | Yes | Optimal, infeasible, unbounded, limit or solver_error. |
| `result.objective` | string | Yes | Minimize monetary cost or absolute gram deviations plus stated penalties. |
| `result.objective_value` | number or null | Yes | Final verified objective, including penalties. |
| `result.cost` | number or null | Yes | Total monetary cost without preference penalties. |
| `result.allocation_g` | array of map of number | Yes | Grams per candidate for each chronological slot. |
| `result.daily_totals` | array of map of number | Yes | Recomputed amounts for constrained nutrients on each day. |
| `result.margins` | array of map of Slack | Yes | Daily remaining distances to each nutrient bound. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/diet-optimization \
  -H 'Content-Type: application/json' \
  -d '{
  "candidates": [
    {
      "id": "a",
      "cost_per_100g": 1,
      "max_g": 300,
      "nutrients": {
        "energy_kcal": 100,
        "protein_g": 10
      }
    },
    {
      "id": "b",
      "cost_per_100g": 2.5,
      "max_g": 300,
      "nutrients": {
        "energy_kcal": 200,
        "protein_g": 10
      }
    }
  ],
  "limits": {
    "energy_kcal": {
      "minimum": 300,
      "maximum": 400
    },
    "protein_g": {
      "minimum": 25
    }
  }
}'
```

```python
from biomathkit import calculate

inputs = {'candidates': [{'cost_per_100g': 1,
                 'id': 'a',
                 'max_g': 300,
                 'nutrients': {'energy_kcal': 100,
                               'protein_g': 10}},
                {'cost_per_100g': 2.5,
                 'id': 'b',
                 'max_g': 300,
                 'nutrients': {'energy_kcal': 200,
                               'protein_g': 10}}],
 'limits': {'energy_kcal': {'maximum': 400, 'minimum': 300},
            'protein_g': {'minimum': 25}}}
print(calculate("diet-optimization", **inputs))
```

```json
{
  "calculator": "diet-optimization",
  "method": "bounded-diet",
  "method_version": "1.0.0",
  "result": {
    "status": "optimal",
    "objective": "minimum_cost",
    "objective_value": 3.0,
    "cost": 3.0,
    "allocation_g": [
      {
        "a": 300.0,
        "b": 0.0
      }
    ],
    "daily_totals": [
      {
        "energy_kcal": 300.0,
        "protein_g": 30.0
      }
    ],
    "margins": [
      {
        "energy_kcal": {
          "above_minimum": 0.0,
          "below_maximum": 100.0
        },
        "protein_g": {
          "above_minimum": 5.0,
          "below_maximum": null
        }
      }
    ]
  },
  "warnings": [
    "Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred."
  ],
  "evidence": {
    "type": "optimization",
    "references": [
      "cost-diet",
      "linear-diet",
      "highs"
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

## meal-plan-optimization

`POST /v2/calculate/meal-plan-optimization` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**bounded-meals** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `optimization`

Optimize multiple days with optional serving increments, meal constraints, minimum variety per meal and total appearance caps. Allocations are ordered by day then meal.

Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred.



Sources include [cost-diet](../references.md#cost-diet), [linear-diet](../references.md#linear-diet), [highs](../references.md#highs).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `candidates` | array of Food | Yes | Unique candidate foods with composition per 100 edible grams. min items `1`, max items `64` |
| `candidates[].id` | string | Yes | Opaque caller-provided identifier, unique within a request. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `candidates[].nutrients` | map of number | Yes | Known amounts per 100 edible grams. Include every constrained nutrient. |
| `candidates[].cost_per_100g` | number | Yes | Price of 100 edible grams in one consistent currency. ≥ `0`, ≤ `10000000.0` |
| `candidates[].min_g` | Grams | No | Minimum daily grams for this candidate. default `0` |
| `candidates[].max_g` | Grams | Yes | Maximum daily grams for this candidate. |
| `candidates[].current_g` | Grams | No | Baseline daily grams for the minimum-change objective. default `0` |
| `candidates[].available_g` | number or null | No | Total available grams across the entire plan. ≥ `0`, ≤ `10000000.0`, default `null` |
| `candidates[].excluded` | boolean | No | Require zero consumption of this candidate. default `false` |
| `candidates[].increment_g` | Step or null | No | Optional fixed portion increment in grams per meal. default `null` |
| `candidates[].max_meals` | SlotCount or null | No | Maximum number of meal appearances over the entire plan. default `null` |
| `candidates[].preference_penalty` | number | No | Additional objective units per 100 g, in currency or deviation grams. ≥ `0`, ≤ `10000000.0`, default `0` |
| `limits` | map of Bound | Yes | Required daily bounds by nutrient identifier. Include energy_kcal for energy constraints. |
| `limits{}.minimum` | number or null | No | Inclusive lower limit in the named nutrient unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `limits{}.maximum` | number or null | No | Inclusive upper limit in the named nutrient unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `objective` | `minimum_cost`, `minimum_change` | No | Minimize monetary cost or absolute gram deviations plus stated penalties. default `"minimum_cost"` |
| `budget` | number or null | No | Maximum total monetary cost across all days. ≥ `0`, ≤ `10000000.0`, default `null` |
| `days` | integer | Yes | Number of days in the interval. ≥ `1`, ≤ `7` |
| `meals_per_day` | integer | Yes | Number of distinct slots each day. ≥ `1`, ≤ `6` |
| `min_items` | integer | No | Minimum distinct foods per meal. ≥ `1`, ≤ `64`, default `1` |
| `minimum_serving_g` | Step | No | Smallest included serving in grams per meal. default `1` |
| `per_meal` | map of Bound | No | Additional nutrient limits applied separately to every meal. |
| `per_meal{}.minimum` | number or null | No | Inclusive lower limit in the named nutrient unit. ≥ `0`, ≤ `10000000.0`, default `null` |
| `per_meal{}.maximum` | number or null | No | Inclusive upper limit in the named nutrient unit. ≥ `0`, ≤ `10000000.0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MealPlanOptimizationResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.status` | string | Yes | Optimal, infeasible, unbounded, limit or solver_error. |
| `result.objective` | string | Yes | Minimize monetary cost or absolute gram deviations plus stated penalties. |
| `result.objective_value` | number or null | Yes | Final verified objective, including penalties. |
| `result.cost` | number or null | Yes | Total monetary cost without preference penalties. |
| `result.allocation_g` | array of map of number | Yes | Grams per candidate for each chronological slot. |
| `result.daily_totals` | array of map of number | Yes | Recomputed amounts for constrained nutrients on each day. |
| `result.margins` | array of map of Slack | Yes | Daily remaining distances to each nutrient bound. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/meal-plan-optimization \
  -H 'Content-Type: application/json' \
  -d '{
  "days": 2,
  "meals_per_day": 2,
  "candidates": [
    {
      "id": "a",
      "cost_per_100g": 1,
      "max_g": 300,
      "nutrients": {
        "energy_kcal": 100,
        "protein_g": 10
      },
      "increment_g": 50
    },
    {
      "id": "b",
      "cost_per_100g": 2,
      "max_g": 300,
      "nutrients": {
        "energy_kcal": 200,
        "protein_g": 10
      },
      "increment_g": 50
    }
  ],
  "per_meal": {
    "energy_kcal": {
      "minimum": 150,
      "maximum": 150
    }
  },
  "limits": {
    "energy_kcal": {
      "minimum": 300,
      "maximum": 400
    },
    "protein_g": {
      "minimum": 25
    }
  },
  "min_items": 1
}'
```

```python
from biomathkit import calculate

inputs = {'candidates': [{'cost_per_100g': 1,
                 'id': 'a',
                 'increment_g': 50,
                 'max_g': 300,
                 'nutrients': {'energy_kcal': 100,
                               'protein_g': 10}},
                {'cost_per_100g': 2,
                 'id': 'b',
                 'increment_g': 50,
                 'max_g': 300,
                 'nutrients': {'energy_kcal': 200,
                               'protein_g': 10}}],
 'days': 2,
 'limits': {'energy_kcal': {'maximum': 400, 'minimum': 300},
            'protein_g': {'minimum': 25}},
 'meals_per_day': 2,
 'min_items': 1,
 'per_meal': {'energy_kcal': {'maximum': 150, 'minimum': 150}}}
print(calculate("meal-plan-optimization", **inputs))
```

```json
{
  "calculator": "meal-plan-optimization",
  "method": "bounded-meals",
  "method_version": "1.0.0",
  "result": {
    "status": "optimal",
    "objective": "minimum_cost",
    "objective_value": 6.0,
    "cost": 6.0,
    "allocation_g": [
      {
        "a": 150.0,
        "b": 0.0
      },
      {
        "a": 150.0,
        "b": 0.0
      },
      {
        "a": 150.0,
        "b": 0.0
      },
      {
        "a": 150.0,
        "b": 0.0
      }
    ],
    "daily_totals": [
      {
        "energy_kcal": 300.0,
        "protein_g": 30.0
      },
      {
        "energy_kcal": 300.0,
        "protein_g": 30.0
      }
    ],
    "margins": [
      {
        "energy_kcal": {
          "above_minimum": 0.0,
          "below_maximum": 100.0
        },
        "protein_g": {
          "above_minimum": 5.0,
          "below_maximum": null
        }
      },
      {
        "energy_kcal": {
          "above_minimum": 0.0,
          "below_maximum": 100.0
        },
        "protein_g": {
          "above_minimum": 5.0,
          "below_maximum": null
        }
      }
    ]
  },
  "warnings": [
    "Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred."
  ],
  "evidence": {
    "type": "optimization",
    "references": [
      "cost-diet",
      "linear-diet",
      "highs"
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
