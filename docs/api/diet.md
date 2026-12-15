# Diet calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[caffeine-exposure](#caffeine-exposure) · [fiber-density](#fiber-density) · [fruit-vegetable-intake](#fruit-vegetable-intake) · [glycemic-load](#glycemic-load) · [healthy-eating-index](#healthy-eating-index) · [healthy-eating-index-toddler](#healthy-eating-index-toddler) · [nordic-diet-adherence](#nordic-diet-adherence) · [protein-requirement](#protein-requirement) · [who-diet-adherence](#who-diet-adherence)

## caffeine-exposure

`POST /v2/calculate/caffeine-exposure` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**efsa-2015** · Revision 1.0.0 · 3 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Sum doses over one day. Compare total and largest single occasion to EFSA reference levels.

Healthy populations. Pediatric reference from age three is weight based. Combine simultaneous sources. No intake recommendation.

Supply one age field or both ISO dates, never both forms.

Sources include [efsa-caffeine](../references.md#efsa-caffeine).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `doses_mg` | array of number | Yes | Caffeine in mg per occasion, including all sources over one day. each ≥ `0`, each ≤ `10000000.0`, min items `1`, max items `100` |
| `stage` | `standard`, `pregnant`, `lactating` | No | Adult pregnancy or lactation, or standard reference. default `"standard"` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | CaffeineExposureResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.total_mg` | number | Yes | Total daily caffeine in mg. |
| `result.mg_per_kg` | number | Yes | Daily caffeine in mg per kg of body weight. |
| `result.daily_reference_mg` | number | Yes | Daily comparison level in mg. |
| `result.largest_dose_mg` | number | Yes | Largest reported occasion in mg. |
| `result.single_reference_mg` | number | Yes | Single-occasion comparison level in mg. |
| `result.above_daily` | boolean | Yes | Daily total exceeds the comparison level. |
| `result.above_single` | boolean | Yes | An occasion exceeds the comparison level. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/caffeine-exposure \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 39,
  "weight_kg": 70,
  "doses_mg": [
    100,
    80,
    40
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 39, 'doses_mg': [100, 80, 40], 'weight_kg': 70}
print(calculate("caffeine-exposure", **inputs))
```

```json
{
  "calculator": "caffeine-exposure",
  "method": "efsa-2015",
  "method_version": "1.0.0",
  "result": {
    "total_mg": 220.0,
    "mg_per_kg": 3.142857142857143,
    "daily_reference_mg": 400.0,
    "largest_dose_mg": 100.0,
    "single_reference_mg": 200.0,
    "above_daily": false,
    "above_single": false
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "efsa-caffeine"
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

## fiber-density

`POST /v2/calculate/fiber-density` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**nnr-2023** · Revision 1.0.0 · 2 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Natural fiber in g divided by MJ of dietary energy.

NNR planning guidance from age two. The child range is not a safety ceiling.

Supply one age field or both ISO dates, never both forms.

Sources include [nnr-fibre](../references.md#nnr-fibre).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `energy_kcal` | number | Yes | Energy in kcal for the meal or daily reference calculation. ≤ `10000000.0`, > `0` |
| `natural_fiber_g` | number | Yes | Natural fiber in grams. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FiberDensityResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.g_per_mj` | number | Yes | Natural dietary fiber in grams per megajoule. |
| `result.reference_min_g_mj` | number | Yes | Lower end of the planning reference, g/MJ. |
| `result.reference_high_g_mj` | number or null | Yes | Upper end of the child planning range, g/MJ. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/fiber-density \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 30,
  "energy_kcal": 2000,
  "natural_fiber_g": 25.104
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 30,
 'energy_kcal': 2000,
 'natural_fiber_g': 25.104}
print(calculate("fiber-density", **inputs))
```

```json
{
  "calculator": "fiber-density",
  "method": "nnr-2023",
  "method_version": "1.0.0",
  "result": {
    "g_per_mj": 3.0,
    "reference_min_g_mj": 3.0,
    "reference_high_g_mj": null
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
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

## fruit-vegetable-intake

`POST /v2/calculate/fruit-vegetable-intake` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-2023** · Revision 1.0.0 · 2 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Compare daily fruit and vegetable grams to the WHO age-specific minimum.

Exclude starchy roots and juice. Record edible amounts.

Supply one age field or both ISO dates, never both forms.

Sources include [who-carb](../references.md#who-carb).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `produce_g` | number | Yes | Daily edible fruit and vegetable weight in grams, excluding juice and starchy roots. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FruitVegetableIntakeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.minimum_g` | number | Yes | Age-specific daily reference in grams. |
| `result.gap_g` | number | Yes | Additional grams to reach the comparison minimum, floored at zero. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/fruit-vegetable-intake \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 8,
  "produce_g": 290
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 8, 'produce_g': 290}
print(calculate("fruit-vegetable-intake", **inputs))
```

```json
{
  "calculator": "fruit-vegetable-intake",
  "method": "who-2023",
  "method_version": "1.0.0",
  "result": {
    "minimum_g": 350.0,
    "gap_g": 60.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "who-carb"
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

## glycemic-load

`POST /v2/calculate/glycemic-load` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**glucose-scale** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

GL = GI × available carbohydrate grams in the portion / 100.

Supply a measured GI on the glucose = 100 scale for the same preparation. No personalized glucose prediction.



Sources include [glycemic-load](../references.md#glycemic-load).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `gi` | number | Yes | Measured glycemic index with glucose set to 100. ≥ `0`, ≤ `250` |
| `available_carbohydrate_g` | number | Yes | Available carbohydrate mass in grams. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | GlycemicLoadResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.glycemic_load` | number | Yes | Glycemic load for the supplied portion. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/glycemic-load \
  -H 'Content-Type: application/json' \
  -d '{
  "gi": 50,
  "available_carbohydrate_g": 25
}'
```

```python
from biomathkit import calculate

inputs = {'available_carbohydrate_g': 25, 'gi': 50}
print(calculate("glycemic-load", **inputs))
```

```json
{
  "calculator": "glycemic-load",
  "method": "glucose-scale",
  "method_version": "1.0.0",
  "result": {
    "glycemic_load": 12.5
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "glycemic-load"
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

## healthy-eating-index

`POST /v2/calculate/healthy-eating-index` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**hei-2020** · Revision 1.0.0 · 2 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

Sum 13 clipped, proportional component scores. Use food-pattern equivalents per intake period and energy over the same period.

Supply FPED-compatible equivalents including legumes in both relevant food groups. Ounces and cups are equivalents, not raw measurements.

Supply one age field or both ISO dates, never both forms.

Sources include [hei-2020](../references.md#hei-2020), [hei-macro](../references.md#hei-macro).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `energy_kcal` | number | Yes | Energy in kcal for the meal or daily reference calculation. ≤ `10000000.0`, > `0` |
| `fruit_cups` | number | Yes | Fruit in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `whole_fruit_cups` | number | Yes | Whole fruit in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `vegetable_cups` | number | Yes | Vegetable in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `greens_beans_cups` | number | Yes | Greens beans in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `whole_grains_oz` | number | Yes | Whole grains in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `dairy_cups` | number | Yes | Dairy in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `protein_foods_oz` | number | Yes | Protein foods in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `seafood_plants_oz` | number | Yes | Seafood plants in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `unsaturated_fat_g` | number | Yes | Combined monounsaturated and polyunsaturated fatty acids in grams. ≥ `0`, ≤ `10000000.0` |
| `saturated_fat_g` | number | Yes | Saturated fat in grams. ≥ `0`, ≤ `10000000.0` |
| `refined_grains_oz` | number | Yes | Refined grains in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `sodium_mg` | number | Yes | Mass of sodium in milligrams. ≥ `0`, ≤ `10000000.0` |
| `added_sugar_g` | number | Yes | Added sugar in grams. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HealthyEatingIndexResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.components` | map of number | Yes | Individual index component points. |
| `result.score` | number | Yes | Unrounded score in the specified method. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/healthy-eating-index \
  -H 'Content-Type: application/json' \
  -d '{
  "age_months": 360,
  "energy_kcal": 1000,
  "fruit_cups": 0.8,
  "whole_fruit_cups": 0.4,
  "vegetable_cups": 1.1,
  "greens_beans_cups": 0.2,
  "whole_grains_oz": 1.5,
  "dairy_cups": 1.3,
  "protein_foods_oz": 2.5,
  "seafood_plants_oz": 0.8,
  "unsaturated_fat_g": 20,
  "saturated_fat_g": 8,
  "refined_grains_oz": 1.8,
  "sodium_mg": 1100,
  "added_sugar_g": 15
}'
```

```python
from biomathkit import calculate

inputs = {'added_sugar_g': 15,
 'age_months': 360,
 'dairy_cups': 1.3,
 'energy_kcal': 1000,
 'fruit_cups': 0.8,
 'greens_beans_cups': 0.2,
 'protein_foods_oz': 2.5,
 'refined_grains_oz': 1.8,
 'saturated_fat_g': 8,
 'seafood_plants_oz': 0.8,
 'sodium_mg': 1100,
 'unsaturated_fat_g': 20,
 'vegetable_cups': 1.1,
 'whole_fruit_cups': 0.4,
 'whole_grains_oz': 1.5}
print(calculate("healthy-eating-index", **inputs))
```

```json
{
  "calculator": "healthy-eating-index",
  "method": "hei-2020",
  "method_version": "1.0.0",
  "result": {
    "components": {
      "fruit": 5.0,
      "whole_fruit": 5.0,
      "vegetables": 5.0,
      "greens_beans": 5.0,
      "whole_grains": 10.0,
      "dairy": 10.0,
      "protein_foods": 5.0,
      "seafood_plants": 5.0,
      "refined_grains": 10.0,
      "sodium": 10.0,
      "added_sugar": 10.0,
      "saturated_fat": 10.0,
      "fatty_acids": 10.0
    },
    "score": 100.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "hei-2020",
      "hei-macro"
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

## healthy-eating-index-toddler

`POST /v2/calculate/healthy-eating-index-toddler` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**hei-toddlers-2020** · Revision 1.0.0 · 1 ≤ age < 2 years

**Calculation**

Evidence type `published_score`

Sum 13 clipped, proportional component scores. Use food-pattern equivalents per intake period and energy over the same period.

Supply FPED-compatible equivalents including legumes in both relevant food groups. Ounces and cups are equivalents, not raw measurements.

Supply one age field or both ISO dates, never both forms.

Sources include [hei-2020](../references.md#hei-2020).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `energy_kcal` | number | Yes | Energy in kcal for the meal or daily reference calculation. ≤ `10000000.0`, > `0` |
| `fruit_cups` | number | Yes | Fruit in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `whole_fruit_cups` | number | Yes | Whole fruit in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `vegetable_cups` | number | Yes | Vegetable in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `greens_beans_cups` | number | Yes | Greens beans in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `whole_grains_oz` | number | Yes | Whole grains in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `dairy_cups` | number | Yes | Dairy in cup equivalents. ≥ `0`, ≤ `10000000.0` |
| `protein_foods_oz` | number | Yes | Protein foods in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `seafood_plants_oz` | number | Yes | Seafood plants in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `unsaturated_fat_g` | number | Yes | Combined monounsaturated and polyunsaturated fatty acids in grams. ≥ `0`, ≤ `10000000.0` |
| `saturated_fat_g` | number | Yes | Saturated fat in grams. ≥ `0`, ≤ `10000000.0` |
| `refined_grains_oz` | number | Yes | Refined grains in ounce equivalents. ≥ `0`, ≤ `10000000.0` |
| `sodium_mg` | number | Yes | Mass of sodium in milligrams. ≥ `0`, ≤ `10000000.0` |
| `added_sugar_g` | number | Yes | Added sugar in grams. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HealthyEatingIndexToddlerResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.components` | map of number | Yes | Individual index component points. |
| `result.score` | number | Yes | Unrounded score in the specified method. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/healthy-eating-index-toddler \
  -H 'Content-Type: application/json' \
  -d '{
  "age_months": 18,
  "energy_kcal": 1000,
  "fruit_cups": 0.7,
  "whole_fruit_cups": 0.3,
  "vegetable_cups": 0.9,
  "greens_beans_cups": 0.1,
  "whole_grains_oz": 1.5,
  "dairy_cups": 2,
  "protein_foods_oz": 2,
  "seafood_plants_oz": 0.5,
  "unsaturated_fat_g": 12,
  "saturated_fat_g": 8,
  "refined_grains_oz": 1.5,
  "sodium_mg": 1100,
  "added_sugar_g": 0
}'
```

```python
from biomathkit import calculate

inputs = {'added_sugar_g': 0,
 'age_months': 18,
 'dairy_cups': 2,
 'energy_kcal': 1000,
 'fruit_cups': 0.7,
 'greens_beans_cups': 0.1,
 'protein_foods_oz': 2,
 'refined_grains_oz': 1.5,
 'saturated_fat_g': 8,
 'seafood_plants_oz': 0.5,
 'sodium_mg': 1100,
 'unsaturated_fat_g': 12,
 'vegetable_cups': 0.9,
 'whole_fruit_cups': 0.3,
 'whole_grains_oz': 1.5}
print(calculate("healthy-eating-index-toddler", **inputs))
```

```json
{
  "calculator": "healthy-eating-index-toddler",
  "method": "hei-toddlers-2020",
  "method_version": "1.0.0",
  "result": {
    "components": {
      "fruit": 5.0,
      "whole_fruit": 5.0,
      "vegetables": 5.0,
      "greens_beans": 5.0,
      "whole_grains": 10.0,
      "dairy": 10.0,
      "protein_foods": 5.0,
      "seafood_plants": 5.0,
      "refined_grains": 10.0,
      "sodium": 10.0,
      "added_sugar": 10.0,
      "saturated_fat": 10.0,
      "fatty_acids": 10.0
    },
    "score": 100.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "hei-2020"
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

## nordic-diet-adherence

`POST /v2/calculate/nordic-diet-adherence` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**nnr-2023** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Selected adult components. Daily produce ≥500 g and whole grain ≥90 g. Weekly fish 300–450 g, fatty fish ≥200 g, red meat ≤350 g.

Produce excludes potatoes, pulses and juice. Whole grain is dry weight. Fish and red meat are ready-to-eat weights. No composite score.



Sources include [nnr-2023](../references.md#nnr-2023).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `produce_g` | number | Yes | Daily edible fruit and vegetable weight in grams, excluding juice and starchy roots. ≥ `0`, ≤ `10000000.0` |
| `whole_grain_g` | number | Yes | Daily whole grains in grams of dry weight. ≥ `0`, ≤ `10000000.0` |
| `fish_week_g` | number | Yes | Total cooked fish in grams per week, including fatty fish. ≥ `0`, ≤ `10000000.0` |
| `fatty_fish_week_g` | number | Yes | Cooked fatty fish in grams per week. ≥ `0`, ≤ `10000000.0` |
| `red_meat_week_g` | number | Yes | Cooked red meat in grams per week. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | NordicDietAdherenceResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.meets` | map of boolean | Yes | Whether each selected criterion is met. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/nordic-diet-adherence \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 35,
  "produce_g": 600,
  "whole_grain_g": 90,
  "fish_week_g": 350,
  "fatty_fish_week_g": 200,
  "red_meat_week_g": 300
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 35,
 'fatty_fish_week_g': 200,
 'fish_week_g': 350,
 'produce_g': 600,
 'red_meat_week_g': 300,
 'whole_grain_g': 90}
print(calculate("nordic-diet-adherence", **inputs))
```

```json
{
  "calculator": "nordic-diet-adherence",
  "method": "nnr-2023",
  "method_version": "1.0.0",
  "result": {
    "meets": {
      "produce": true,
      "whole_grain": true,
      "fish": true,
      "fatty_fish": true,
      "red_meat": true
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "nnr-2023"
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

## protein-requirement

`POST /v2/calculate/protein-requirement` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**efsa-pri** · Revision 1.0.0 · 0.5 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Population reference intake = reference kg × age and sex coefficient + stage increment in g/day.

From six months. Select the most recent completed age knot. Use reference body weight, pre-pregnancy for pregnancy. Healthy populations only.

Supply one age field or both ISO dates, never both forms.

Sources include [efsa-protein](../references.md#efsa-protein).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `reference_weight_kg` | number | Yes | Reference body weight in kg, before pregnancy if applicable. ≤ `700`, > `0` |
| `stage` | `standard`, `trimester_1`, `trimester_2`, `trimester_3`, `lactating_0_6`, `lactating_after_6` | No | EFSA protein reference stage. Subscripts for lactation refer to months. default `"standard"` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ProteinRequirementResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.g_day` | number | Yes | Reference protein in grams per day. |
| `result.g_per_kg` | number | Yes | Daily reference protein per kg in grams. |
| `result.increment_g` | number | Yes | Stage-specific addition to daily protein in grams. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/protein-requirement \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 31,
  "sex": "female",
  "reference_weight_kg": 60,
  "stage": "trimester_2"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 31,
 'reference_weight_kg': 60,
 'sex': 'female',
 'stage': 'trimester_2'}
print(calculate("protein-requirement", **inputs))
```

```json
{
  "calculator": "protein-requirement",
  "method": "efsa-pri",
  "method_version": "1.0.0",
  "result": {
    "g_day": 58.8,
    "g_per_kg": 0.83,
    "increment_g": 9.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "efsa-protein"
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

## who-diet-adherence

`POST /v2/calculate/who-diet-adherence` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-components** · Revision 1.0.0 · 2 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Age-specific fruit, vegetable and fiber minimums. Compare free sugars below 10%, saturated fat at most 10% and trans fat at most 1% of energy.

Complete daily intake from age two. Use naturally occurring fiber and free sugars. No composite score.

Supply one age field or both ISO dates, never both forms.

Sources include [who-carb](../references.md#who-carb), [who-diet](../references.md#who-diet), [who-sugars-2015](../references.md#who-sugars-2015), [who-fats-2023](../references.md#who-fats-2023).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `energy_kcal` | number | Yes | Energy in kcal for the meal or daily reference calculation. ≤ `10000000.0`, > `0` |
| `natural_fiber_g` | number | Yes | Natural fiber in grams. ≥ `0`, ≤ `10000000.0` |
| `produce_g` | number | Yes | Daily edible fruit and vegetable weight in grams, excluding juice and starchy roots. ≥ `0`, ≤ `10000000.0` |
| `free_sugar_g` | number | Yes | Free sugar in grams. ≥ `0`, ≤ `10000000.0` |
| `saturated_fat_g` | number | Yes | Saturated fat in grams. ≥ `0`, ≤ `10000000.0` |
| `trans_fat_g` | number | Yes | Trans fat in grams. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WhoDietAdherenceResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.meets` | map of boolean | Yes | Whether each selected criterion is met. |
| `result.energy_percent` | map of number | Yes | Shares of total energy, expressed in percent. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/who-diet-adherence \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 10,
  "energy_kcal": 2100,
  "produce_g": 400,
  "natural_fiber_g": 25,
  "free_sugar_g": 25,
  "saturated_fat_g": 20,
  "trans_fat_g": 1
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 10,
 'energy_kcal': 2100,
 'free_sugar_g': 25,
 'natural_fiber_g': 25,
 'produce_g': 400,
 'saturated_fat_g': 20,
 'trans_fat_g': 1}
print(calculate("who-diet-adherence", **inputs))
```

```json
{
  "calculator": "who-diet-adherence",
  "method": "who-components",
  "method_version": "1.0.0",
  "result": {
    "meets": {
      "produce": true,
      "fiber": true,
      "free_sugar": true,
      "saturated_fat": true,
      "trans_fat": true
    },
    "energy_percent": {
      "free_sugar": 4.761904761904762,
      "saturated_fat": 8.571428571428571,
      "trans_fat": 0.42857142857142855
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "who-carb",
      "who-diet",
      "who-sugars-2015",
      "who-fats-2023"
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
