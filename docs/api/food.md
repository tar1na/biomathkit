# Food calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[cooking-yield](#cooking-yield) · [edible-portion](#edible-portion) · [food-label-energy](#food-label-energy) · [food-portion](#food-portion) · [food-substitution](#food-substitution) · [meal-nutrients](#meal-nutrients) · [nutrient-conversion](#nutrient-conversion) · [nutrient-coverage](#nutrient-coverage) · [nutrient-density](#nutrient-density) · [nutrient-retention](#nutrient-retention) · [portion-conversion](#portion-conversion) · [recipe-nutrients](#recipe-nutrients)

## cooking-yield

`POST /v2/calculate/cooking-yield` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**mass-yield** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Yield = final edible grams / initial edible grams.

Include all ingredients before cooking. Mass changes do not imply nutrient retention.



Sources include [faorecipe](../references.md#faorecipe).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `raw_g` | number | Yes | Weight before cooking in grams. ≤ `10000000.0`, > `0` |
| `cooked_g` | number | Yes | Final edible weight after cooking in grams. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | CookingYieldResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.yield_factor` | number | Yes | Final edible mass divided by initial edible mass. |
| `result.change_g` | number | Yes | Final minus initial mass in grams. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/cooking-yield \
  -H 'Content-Type: application/json' \
  -d '{
  "raw_g": 500,
  "cooked_g": 350
}'
```

```python
from biomathkit import calculate

inputs = {'cooked_g': 350, 'raw_g': 500}
print(calculate("cooking-yield", **inputs))
```

```json
{
  "calculator": "cooking-yield",
  "method": "mass-yield",
  "method_version": "1.0.0",
  "result": {
    "yield_factor": 0.7,
    "change_g": -150.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "faorecipe"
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

## edible-portion

`POST /v2/calculate/edible-portion` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**edible-fraction** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Edible grams = purchased grams × edible percent / 100.

Use an externally verified fraction for this preparation.



Sources include [usda-portion](../references.md#usda-portion).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `purchased_g` | number | Yes | Purchased mass before removing inedible parts, in grams. ≤ `10000000.0`, > `0` |
| `edible_percent` | number | Yes | Edible fraction expressed as a percentage of purchased weight. ≥ `0`, ≤ `100` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EdiblePortionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.edible_g` | number | Yes | Edible mass in grams. |
| `result.refuse_g` | number | Yes | Inedible mass in grams. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/edible-portion \
  -H 'Content-Type: application/json' \
  -d '{
  "purchased_g": 250,
  "edible_percent": 80
}'
```

```python
from biomathkit import calculate

inputs = {'edible_percent': 80, 'purchased_g': 250}
print(calculate("edible-portion", **inputs))
```

```json
{
  "calculator": "edible-portion",
  "method": "edible-fraction",
  "method_version": "1.0.0",
  "result": {
    "edible_g": 200.0,
    "refuse_g": 50.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion"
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

## food-label-energy

`POST /v2/calculate/food-label-energy` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**eu-annex-xiv** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Sum the EU Annex XIV energy contributions separately in kcal and kJ.

Enter mutually exclusive components. Exclude all polyols from carbohydrate, erythritol from polyols, and salatrims from fat. Omitted components mean zero.



Sources include [eu-1169](../references.md#eu-1169).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `available_carbohydrate_g` | number | Yes | Available carbohydrate mass in grams. ≥ `0`, ≤ `10000000.0` |
| `fat_g` | number | Yes | Fat mass in grams. ≥ `0`, ≤ `10000000.0` |
| `protein_g` | number | Yes | Protein mass in grams. ≥ `0`, ≤ `10000000.0` |
| `fiber_g` | number | No | Fiber in grams. ≥ `0`, ≤ `10000000.0`, default `0` |
| `polyols_g` | number | No | Polyols in grams. ≥ `0`, ≤ `10000000.0`, default `0` |
| `erythritol_g` | number | No | Erythritol in grams. ≥ `0`, ≤ `10000000.0`, default `0` |
| `alcohol_g` | number | No | Alcohol in grams. ≥ `0`, ≤ `10000000.0`, default `0` |
| `organic_acids_g` | number | No | Organic acids in grams. ≥ `0`, ≤ `10000000.0`, default `0` |
| `salatrims_g` | number | No | Salatrims in grams. ≥ `0`, ≤ `10000000.0`, default `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FoodLabelEnergyResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.kcal` | number | Yes | Energy in kilocalories. |
| `result.kj` | number | Yes | Energy in kilojoules. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/food-label-energy \
  -H 'Content-Type: application/json' \
  -d '{
  "available_carbohydrate_g": 10,
  "fat_g": 6,
  "protein_g": 8,
  "fiber_g": 4,
  "polyols_g": 5
}'
```

```python
from biomathkit import calculate

inputs = {'available_carbohydrate_g': 10,
 'fat_g': 6,
 'fiber_g': 4,
 'polyols_g': 5,
 'protein_g': 8}
print(calculate("food-label-energy", **inputs))
```

```json
{
  "calculator": "food-label-energy",
  "method": "eu-annex-xiv",
  "method_version": "1.0.0",
  "result": {
    "kcal": 146.0,
    "kj": 610.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "eu-1169"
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

## food-portion

`POST /v2/calculate/food-portion` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**edible-weight** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Amount = value per 100 g × edible grams / 100. Consumed values pass through.

Supply edible weight in the same preparation state as the nutrient data.



Sources include [usda-portion](../references.md#usda-portion).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_g` | number | Yes | Edible weight in grams. ≤ `10000000.0`, > `0` |
| `basis` | `per_100g`, `consumed` | Yes | Per 100 edible grams or absolute consumed amounts. |
| `nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `estimated` | boolean | No | True if any supplied weight or nutrient in this portion is estimated. default `false` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FoodPortionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.amounts` | Values | Yes | Complete amounts by nutrient, with null for incomplete totals. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/food-portion \
  -H 'Content-Type: application/json' \
  -d '{
  "weight_g": 150,
  "basis": "per_100g",
  "nutrients": {
    "energy_kcal": 296
  }
}'
```

```python
from biomathkit import calculate

inputs = {'basis': 'per_100g',
 'nutrients': {'energy_kcal': 296},
 'weight_g': 150}
print(calculate("food-portion", **inputs))
```

```json
{
  "calculator": "food-portion",
  "method": "edible-weight",
  "method_version": "1.0.0",
  "result": {
    "amounts": {
      "energy_kcal": 444.0
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion"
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

## food-substitution

`POST /v2/calculate/food-substitution` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**portion-delta** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Change = alternative amount − original amount at matched energy, weight or supplied portions.

No recommendation is inferred. Energy matching requires both energy amounts to be positive.



Sources include [usda-portion](../references.md#usda-portion).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `original` | Item | Yes | Unmodified structured source observation. |
| `original.weight_g` | number | Yes | Edible weight in grams. ≤ `10000000.0`, > `0` |
| `original.basis` | `per_100g`, `consumed` | Yes | Per 100 edible grams or absolute consumed amounts. |
| `original.nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `original.estimated` | boolean | No | True if any supplied weight or nutrient in this portion is estimated. default `false` |
| `original.id` | string | Yes | Opaque caller-provided identifier, unique within a request. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `alternative` | Item | Yes | Replacement edible portion. |
| `alternative.weight_g` | number | Yes | Edible weight in grams. ≤ `10000000.0`, > `0` |
| `alternative.basis` | `per_100g`, `consumed` | Yes | Per 100 edible grams or absolute consumed amounts. |
| `alternative.nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `alternative.estimated` | boolean | No | True if any supplied weight or nutrient in this portion is estimated. default `false` |
| `alternative.id` | string | Yes | Opaque caller-provided identifier, unique within a request. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `comparison` | `equal_energy`, `equal_weight`, `as_supplied` | Yes | Quantities to hold equal when comparing two foods. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FoodSubstitutionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.alternative_g` | number | Yes | Grams of the replacement portion after matching. |
| `result.changes` | Values | Yes | Replacement minus original amounts in the units of the nutrient keys. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/food-substitution \
  -H 'Content-Type: application/json' \
  -d '{
  "original": {
    "id": "a",
    "weight_g": 150,
    "basis": "per_100g",
    "nutrients": {
      "energy_kcal": 296,
      "protein_g": 2.7
    }
  },
  "alternative": {
    "id": "b",
    "weight_g": 150,
    "basis": "per_100g",
    "nutrients": {
      "energy_kcal": 222,
      "protein_g": 12
    }
  },
  "comparison": "equal_energy"
}'
```

```python
from biomathkit import calculate

inputs = {'alternative': {'basis': 'per_100g',
                 'id': 'b',
                 'nutrients': {'energy_kcal': 222,
                               'protein_g': 12},
                 'weight_g': 150},
 'comparison': 'equal_energy',
 'original': {'basis': 'per_100g',
              'id': 'a',
              'nutrients': {'energy_kcal': 296,
                            'protein_g': 2.7},
              'weight_g': 150}}
print(calculate("food-substitution", **inputs))
```

```json
{
  "calculator": "food-substitution",
  "method": "portion-delta",
  "method_version": "1.0.0",
  "result": {
    "alternative_g": 200.0,
    "changes": {
      "energy_kcal": 0.0,
      "protein_g": 19.95
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion"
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

## meal-nutrients

`POST /v2/calculate/meal-nutrients` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**edible-meal** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Sum each nutrient after converting to consumed amounts. Missing ingredients produce null totals and known subtotals.

Null totals indicate missing contributions. Coverage describes reported weight, not accuracy.



Sources include [usda-portion](../references.md#usda-portion), [faorecipe](../references.md#faorecipe).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `items` | array of Item | Yes | Distinct portions. Count a dish once or enter its components separately. min items `1`, max items `250` |
| `items[].weight_g` | number | Yes | Edible weight in grams. ≤ `10000000.0`, > `0` |
| `items[].basis` | `per_100g`, `consumed` | Yes | Per 100 edible grams or absolute consumed amounts. |
| `items[].nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `items[].estimated` | boolean | No | True if any supplied weight or nutrient in this portion is estimated. default `false` |
| `items[].id` | string | Yes | Opaque caller-provided identifier, unique within a request. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `keys` | array of string or null | No | Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients. min items `1`, max items `92`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MealNutrientsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.amounts` | Values | Yes | Complete amounts by nutrient, with null for incomplete totals. |
| `result.combined` | Values | Yes | EPA plus DHA in mg and nine essential amino acids in g when supplied. Null if incomplete. |
| `result.known` | Values | Yes | Unrounded sum of reported contributions. Null if none reported. |
| `result.coverage` | map of number | Yes | Fraction of edible ingredient weight reporting each nutrient. |
| `result.weight_g` | number | Yes | Edible weight in grams. |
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

### Worked comparison

![A blank fiber field gives an unknown total. Zero gives 6 g and 2 g gives 8 g.](../brand/example-meal.svg)

[Open the notebook](../../examples/biomathkit-tour.ipynb)

### Fiber unknown

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/meal-nutrients \
  -H 'Content-Type: application/json' \
  -d '{
  "items": [
    {
      "id": "a",
      "weight_g": 150,
      "basis": "per_100g",
      "nutrients": {
        "energy_kcal": 160,
        "fiber_g": 4
      }
    },
    {
      "id": "b",
      "weight_g": 50,
      "basis": "consumed",
      "nutrients": {
        "energy_kcal": 60
      }
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'items': [{'basis': 'per_100g',
            'id': 'a',
            'nutrients': {'energy_kcal': 160, 'fiber_g': 4},
            'weight_g': 150},
           {'basis': 'consumed',
            'id': 'b',
            'nutrients': {'energy_kcal': 60},
            'weight_g': 50}]}
print(calculate("meal-nutrients", **inputs))
```

```json
{
  "calculator": "meal-nutrients",
  "method": "edible-meal",
  "method_version": "1.0.0",
  "result": {
    "amounts": {
      "energy_kcal": 300.0,
      "fiber_g": null
    },
    "combined": {},
    "known": {
      "energy_kcal": 300.0,
      "fiber_g": 6.0
    },
    "coverage": {
      "energy_kcal": 1.0,
      "fiber_g": 0.75
    },
    "weight_g": 200.0
  },
  "warnings": [
    "Some nutrient contributions are unknown. Treat known amounts as subtotals and check coverage."
  ],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion",
      "faorecipe"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": false,
    "missing_inputs": [
      "b/fiber_g"
    ],
    "estimated_inputs": []
  }
}
```

### Fiber reported as zero

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/meal-nutrients \
  -H 'Content-Type: application/json' \
  -d '{
  "items": [
    {
      "id": "a",
      "weight_g": 150,
      "basis": "per_100g",
      "nutrients": {
        "energy_kcal": 160,
        "fiber_g": 4
      }
    },
    {
      "id": "b",
      "weight_g": 50,
      "basis": "consumed",
      "nutrients": {
        "energy_kcal": 60,
        "fiber_g": 0
      }
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'items': [{'basis': 'per_100g',
            'id': 'a',
            'nutrients': {'energy_kcal': 160, 'fiber_g': 4},
            'weight_g': 150},
           {'basis': 'consumed',
            'id': 'b',
            'nutrients': {'energy_kcal': 60, 'fiber_g': 0},
            'weight_g': 50}]}
print(calculate("meal-nutrients", **inputs))
```

```json
{
  "calculator": "meal-nutrients",
  "method": "edible-meal",
  "method_version": "1.0.0",
  "result": {
    "amounts": {
      "energy_kcal": 300.0,
      "fiber_g": 6.0
    },
    "combined": {},
    "known": {
      "energy_kcal": 300.0,
      "fiber_g": 6.0
    },
    "coverage": {
      "energy_kcal": 1.0,
      "fiber_g": 1.0
    },
    "weight_g": 200.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion",
      "faorecipe"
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

### Fiber reported as 2 g

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/meal-nutrients \
  -H 'Content-Type: application/json' \
  -d '{
  "items": [
    {
      "id": "a",
      "weight_g": 150,
      "basis": "per_100g",
      "nutrients": {
        "energy_kcal": 160,
        "fiber_g": 4
      }
    },
    {
      "id": "b",
      "weight_g": 50,
      "basis": "consumed",
      "nutrients": {
        "energy_kcal": 60,
        "fiber_g": 2
      }
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'items': [{'basis': 'per_100g',
            'id': 'a',
            'nutrients': {'energy_kcal': 160, 'fiber_g': 4},
            'weight_g': 150},
           {'basis': 'consumed',
            'id': 'b',
            'nutrients': {'energy_kcal': 60, 'fiber_g': 2},
            'weight_g': 50}]}
print(calculate("meal-nutrients", **inputs))
```

```json
{
  "calculator": "meal-nutrients",
  "method": "edible-meal",
  "method_version": "1.0.0",
  "result": {
    "amounts": {
      "energy_kcal": 300.0,
      "fiber_g": 8.0
    },
    "combined": {},
    "known": {
      "energy_kcal": 300.0,
      "fiber_g": 8.0
    },
    "coverage": {
      "energy_kcal": 1.0,
      "fiber_g": 1.0
    },
    "weight_g": 200.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion",
      "faorecipe"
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

## nutrient-conversion

`POST /v2/calculate/nutrient-conversion` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**nutrient-equivalents** · Revision 1.1.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Multiply a single form by its conversion factor. EU label salt = sodium × 2.5 by mass.

Use the form and unit in the rule. Default masses are mcg for folate and carotenoids, mg for niacin, tryptophan and sodium, g for salt. Thermochemical kcal. Never add equivalents to the source.



Sources include [eu-1169](../references.md#eu-1169), [ods-retinol](../references.md#ods-retinol), [ods-folate](../references.md#ods-folate), [ods-niacin](../references.md#ods-niacin), [ods-vitd](../references.md#ods-vitd), [ods-e](../references.md#ods-e), [efsa-re](../references.md#efsa-re), [nist-energy](../references.md#nist-energy).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `amount` | number | Yes | Quantity in the source unit defined by the selected rule. ≥ `0`, ≤ `10000000.0` |
| `conversion` | `retinol_to_re`, `beta_carotene_to_re`, `other_provitamin_a_carotenoids_to_re`, `retinol_iu_to_rae`, `supplement_beta_carotene_iu_to_rae`, `food_beta_carotene_iu_to_rae`, `food_alpha_carotene_iu_to_rae`, `food_beta_cryptoxanthin_iu_to_rae`, `natural_vitamin_e_iu_to_mg`, `synthetic_vitamin_e_iu_to_mg`, `natural_vitamin_e_mg_to_iu`, `synthetic_vitamin_e_mg_to_iu`, `kcal_to_kj`, `kj_to_kcal`, `mj_to_kcal`, `kcal_to_mj`, `mj_to_kj`, `kj_to_mj`, `salt_to_sodium`, `sodium_to_salt`, `vitamin_d_iu_to_mcg`, `vitamin_d_mcg_to_iu`, `retinol_to_rae`, `food_beta_carotene_to_rae`, `supplement_beta_carotene_to_rae`, `alpha_carotene_to_rae`, `beta_cryptoxanthin_to_rae`, `food_folate_to_dfe`, `folic_acid_with_food_to_dfe`, `folic_acid_fasting_to_dfe`, `tryptophan_to_ne`, `niacin_to_ne`, `g_to_mg`, `mg_to_g`, `mg_to_mcg`, `mcg_to_mg` | Yes | Conversion rule, including form and direction. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | NutrientConversionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-conversion \
  -H 'Content-Type: application/json' \
  -d '{
  "conversion": "vitamin_d_iu_to_mcg",
  "amount": 800
}'
```

```python
from biomathkit import calculate

inputs = {'amount': 800, 'conversion': 'vitamin_d_iu_to_mcg'}
print(calculate("nutrient-conversion", **inputs))
```

```json
{
  "calculator": "nutrient-conversion",
  "method": "nutrient-equivalents",
  "method_version": "1.1.0",
  "result": {
    "value": 20.0,
    "unit": "mcg"
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "eu-1169",
      "ods-retinol",
      "ods-folate",
      "ods-niacin",
      "ods-vitd",
      "ods-e",
      "efsa-re",
      "nist-energy"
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

## nutrient-coverage

`POST /v2/calculate/nutrient-coverage` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**mass-coverage** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Reported edible grams divided by total edible grams, independently for each requested nutrient.

Null totals indicate missing contributions. Coverage describes reported weight, not accuracy.



Sources include [usda-portion](../references.md#usda-portion).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `items` | array of Item | Yes | Distinct portions. Count a dish once or enter its components separately. min items `1`, max items `250` |
| `items[].weight_g` | number | Yes | Edible weight in grams. ≤ `10000000.0`, > `0` |
| `items[].basis` | `per_100g`, `consumed` | Yes | Per 100 edible grams or absolute consumed amounts. |
| `items[].nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `items[].estimated` | boolean | No | True if any supplied weight or nutrient in this portion is estimated. default `false` |
| `items[].id` | string | Yes | Opaque caller-provided identifier, unique within a request. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `keys` | array of string or null | No | Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients. min items `1`, max items `92`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | NutrientCoverageResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.coverage` | map of number | Yes | Fraction of edible ingredient weight reporting each nutrient. |
| `result.weight_g` | number | Yes | Edible weight in grams. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-coverage \
  -H 'Content-Type: application/json' \
  -d '{
  "items": [
    {
      "id": "a",
      "weight_g": 150,
      "basis": "per_100g",
      "nutrients": {
        "energy_kcal": 296,
        "protein_g": 2.7
      }
    },
    {
      "id": "b",
      "weight_g": 50,
      "basis": "consumed",
      "nutrients": {
        "energy_kcal": 120
      }
    }
  ],
  "keys": [
    "protein_g"
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'items': [{'basis': 'per_100g',
            'id': 'a',
            'nutrients': {'energy_kcal': 296, 'protein_g': 2.7},
            'weight_g': 150},
           {'basis': 'consumed',
            'id': 'b',
            'nutrients': {'energy_kcal': 120},
            'weight_g': 50}],
 'keys': ['protein_g']}
print(calculate("nutrient-coverage", **inputs))
```

```json
{
  "calculator": "nutrient-coverage",
  "method": "mass-coverage",
  "method_version": "1.0.0",
  "result": {
    "coverage": {
      "protein_g": 0.75
    },
    "weight_g": 200.0
  },
  "warnings": [
    "Some nutrient contributions are unknown. Treat known amounts as subtotals and check coverage."
  ],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "usda-portion"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": false,
    "missing_inputs": [
      "b/protein_g"
    ],
    "estimated_inputs": []
  }
}
```

## nutrient-density

`POST /v2/calculate/nutrient-density` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**edible-density** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Scale to 100 g, one supplied serving, 1,000 kcal or 1 MJ. One kcal = 4.184 kJ.

Energy densities require positive reported energy. Units follow the nutrient identifier.



Sources include [usda-portion](../references.md#usda-portion), [nnr-fibre](../references.md#nnr-fibre).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_g` | number | Yes | Edible weight in grams. ≤ `10000000.0`, > `0` |
| `basis` | `per_100g`, `consumed` | Yes | Per 100 edible grams or absolute consumed amounts. |
| `nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `estimated` | boolean | No | True if any supplied weight or nutrient in this portion is estimated. default `false` |
| `serving_g` | number or null | No | Edible grams per serving. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | NutrientDensityResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.per_100g` | Values | Yes | Nutrients per 100 edible grams. |
| `result.per_serving` | Values or null | Yes | Nutrients per serving. |
| `result.per_1000_kcal` | Values or null | Yes | Nutrients per 1,000 kcal. |
| `result.per_mj` | Values or null | Yes | Nutrients per megajoule. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-density \
  -H 'Content-Type: application/json' \
  -d '{
  "weight_g": 80,
  "basis": "consumed",
  "nutrients": {
    "energy_kcal": 160,
    "fiber_g": 4
  },
  "serving_g": 40
}'
```

```python
from biomathkit import calculate

inputs = {'basis': 'consumed',
 'nutrients': {'energy_kcal': 160, 'fiber_g': 4},
 'serving_g': 40,
 'weight_g': 80}
print(calculate("nutrient-density", **inputs))
```

```json
{
  "calculator": "nutrient-density",
  "method": "edible-density",
  "method_version": "1.0.0",
  "result": {
    "per_100g": {
      "energy_kcal": 200.0,
      "fiber_g": 5.0
    },
    "per_serving": {
      "energy_kcal": 80.0,
      "fiber_g": 2.0
    },
    "per_1000_kcal": {
      "energy_kcal": 1000.0,
      "fiber_g": 25.0
    },
    "per_mj": {
      "energy_kcal": 239.00573613766727,
      "fiber_g": 5.975143403441682
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion",
      "nnr-fibre"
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

## nutrient-retention

`POST /v2/calculate/nutrient-retention` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**true-retention** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Retained quantity = original amount × USDA or caller-supplied retention fraction.

Supply nutrient-specific fractions in [0,1] for the actual process. An unknown fraction gives a null result.



Sources include [usda-retention](../references.md#usda-retention), [faorecipe](../references.md#faorecipe).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `retention` | Factors or null | No | Fraction retained for each nutrient from zero to one. Supply 1 for a verified unchanged amount. default `null` |
| `retention_code` | Code or null | No | USDA Release 6 preparation code, four digits including leading zeros. Supply this or custom fractions. default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | NutrientRetentionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.amounts` | Values | Yes | Complete amounts by nutrient, with null for incomplete totals. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-retention \
  -H 'Content-Type: application/json' \
  -d '{
  "nutrients": {
    "vitamin_c_mg": 50
  },
  "retention": {
    "vitamin_c_mg": 0.8
  }
}'
```

```python
from biomathkit import calculate

inputs = {'nutrients': {'vitamin_c_mg': 50},
 'retention': {'vitamin_c_mg': 0.8}}
print(calculate("nutrient-retention", **inputs))
```

```json
{
  "calculator": "nutrient-retention",
  "method": "true-retention",
  "method_version": "1.0.0",
  "result": {
    "amounts": {
      "vitamin_c_mg": 40.0
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-retention",
      "faorecipe"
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

## portion-conversion

`POST /v2/calculate/portion-conversion` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**mass-equivalents** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Mass = portions × portion weight or volume × density. Divide mass by the same factors for inverse measures.

Supply food-specific conversion factors. No assumed density.



Sources include [fndds-2023](../references.md#fndds-2023).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `quantity` | number | Yes | Number of measures in the selected input unit. ≤ `10000000.0`, > `0` |
| `unit` | `serving`, `ml`, `g` | Yes | Unit used for the supplied quantity. |
| `serving_g` | number or null | No | Edible grams per serving. ≤ `10000000.0`, > `0`, default `null` |
| `density_g_ml` | number or null | No | Measured mass per milliliter for the specified preparation. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | PortionConversionResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.weight_g` | number | Yes | Edible weight in grams. |
| `result.servings` | number or null | Yes | Number of equal portions. |
| `result.volume_ml` | number or null | Yes | Volume in milliliters when density is supplied. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/portion-conversion \
  -H 'Content-Type: application/json' \
  -d '{
  "quantity": 2,
  "unit": "serving",
  "serving_g": 45
}'
```

```python
from biomathkit import calculate

inputs = {'quantity': 2, 'serving_g': 45, 'unit': 'serving'}
print(calculate("portion-conversion", **inputs))
```

```json
{
  "calculator": "portion-conversion",
  "method": "mass-equivalents",
  "method_version": "1.0.0",
  "result": {
    "weight_g": 90.0,
    "servings": 2.0,
    "volume_ml": null
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "fndds-2023"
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

## recipe-nutrients

`POST /v2/calculate/recipe-nutrients` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**recipe-yield** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Apply retention once to raw ingredients, sum amounts, divide by final weight or serving count.

Include additions explicitly. Account for discarded liquid or fat in the supplied retention fractions. Coverage uses initial ingredient weights.



Sources include [faorecipe](../references.md#faorecipe), [usda-retention](../references.md#usda-retention).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `items` | array of Ingredient | Yes | Distinct portions. Count a dish once or enter its components separately. min items `1`, max items `250` |
| `items[].weight_g` | number | Yes | Edible weight in grams. ≤ `10000000.0`, > `0` |
| `items[].basis` | `per_100g`, `consumed` | Yes | Per 100 edible grams or absolute consumed amounts. |
| `items[].nutrients` | Amounts | Yes | Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown. |
| `items[].estimated` | boolean | No | True if any supplied weight or nutrient in this portion is estimated. default `false` |
| `items[].id` | string | Yes | Opaque caller-provided identifier, unique within a request. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `items[].retention_code` | Code or null | No | USDA Release 6 preparation code, four digits including leading zeros. Supply this or custom fractions. default `null` |
| `items[].preparation` | `raw`, `as_served` | Yes | Raw items require retention fractions. As-served amounts are already adjusted. |
| `items[].retention` | Factors or null | No | Fraction retained for each nutrient from zero to one. Supply 1 for a verified unchanged amount. default `null` |
| `cooked_g` | number | Yes | Final edible weight after cooking in grams. ≤ `10000000.0`, > `0` |
| `servings` | number | Yes | Number of equal portions. ≤ `10000000.0`, > `0` |
| `keys` | array of string or null | No | Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients. min items `1`, max items `92`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | RecipeNutrientsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.per_100g` | Values | Yes | Nutrients per 100 edible grams. |
| `result.per_serving` | Values | Yes | Nutrients per serving. |
| `result.yield_factor` | number | Yes | Final edible mass divided by initial edible mass. |
| `result.amounts` | Values | Yes | Complete amounts by nutrient, with null for incomplete totals. |
| `result.combined` | Values | Yes | EPA plus DHA in mg and nine essential amino acids in g when supplied. Null if incomplete. |
| `result.known` | Values | Yes | Unrounded sum of reported contributions. Null if none reported. |
| `result.coverage` | map of number | Yes | Fraction of edible ingredient weight reporting each nutrient. |
| `result.weight_g` | number | Yes | Sum of ingredient weights before applying the final cooked yield. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/recipe-nutrients \
  -H 'Content-Type: application/json' \
  -d '{
  "items": [
    {
      "id": "a",
      "preparation": "raw",
      "weight_g": 300,
      "basis": "per_100g",
      "nutrients": {
        "protein_g": 10
      },
      "retention": {
        "protein_g": 0.9
      }
    }
  ],
  "cooked_g": 225,
  "servings": 3
}'
```

```python
from biomathkit import calculate

inputs = {'cooked_g': 225,
 'items': [{'basis': 'per_100g',
            'id': 'a',
            'nutrients': {'protein_g': 10},
            'preparation': 'raw',
            'retention': {'protein_g': 0.9},
            'weight_g': 300}],
 'servings': 3}
print(calculate("recipe-nutrients", **inputs))
```

```json
{
  "calculator": "recipe-nutrients",
  "method": "recipe-yield",
  "method_version": "1.0.0",
  "result": {
    "per_100g": {
      "protein_g": 12.0
    },
    "per_serving": {
      "protein_g": 9.0
    },
    "yield_factor": 0.75,
    "amounts": {
      "protein_g": 27.0
    },
    "combined": {},
    "known": {
      "protein_g": 27.0
    },
    "coverage": {
      "protein_g": 1.0
    },
    "weight_g": 300.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "faorecipe",
      "usda-retention"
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
