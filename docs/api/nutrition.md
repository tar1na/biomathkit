# Nutrition calculations

BioMathKit 3.1.0 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[dietary-reference](#dietary-reference) · [efsa-water](#efsa-water) · [free-sugars](#free-sugars) · [macronutrients](#macronutrients) · [meal-energy](#meal-energy)

## dietary-reference

`POST /v2/calculate/dietary-reference` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**dri-tables** · Revision 1.1.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `reference_lookup`

Select by completed age, sex and life stage. AMDR in percent of energy.

Requires a local dri.json for US/Canada reference values. Optional energy_kcal yields gram ranges from age one and separate WHO fat limits from age two. ND omitted. Check nutrient forms and UL exceptions.

Supply one age field or both ISO dates, never both forms. For infants omit energy_kcal. Pregnancy and lactation use the female reference from ages 14 through 50. Nutrient types, daily units and exceptions are in the method notes.

Sources include [dri-tables](../references.md#dri-tables), [atwater](../references.md#atwater), [who-fats-2023](../references.md#who-fats-2023).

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
| `energy_kcal` | number or null | No | Energy in kcal for the meal or daily reference calculation. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | DietaryReferenceResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.group` | string | Yes | Selected dietary reference table row. |
| `result.values` | map of map of number | Yes | Nutrient reference entries keyed by nutrient and reference type. Units appear in the keys. |
| `result.amdr_percent` | map of array of number | Yes | Acceptable macronutrient distribution ranges as percentages of energy. |
| `result.amdr_grams_day` | map of array of number or null | Yes | Independent daily gram ranges when energy is supplied from age one. |
| `result.who_fat_limits_grams_day` | map of number or null | Yes | Saturated and trans fat limits in g/day when energy is supplied from age two. |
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

### Example with nutrient values omitted

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/dietary-reference \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 15,
  "sex": "female",
  "energy_kcal": 2000
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 15, 'energy_kcal': 2000, 'sex': 'female'}
print(calculate("dietary-reference", **inputs))
```

```json
{
  "calculator": "dietary-reference",
  "method": "dri-tables",
  "method_version": "1.1.0",
  "result": {
    "group": "female14",
    "values": {},
    "amdr_percent": {
      "carbohydrate": [
        45.0,
        65.0
      ],
      "fat": [
        25.0,
        35.0
      ],
      "protein": [
        10.0,
        30.0
      ],
      "linoleic_acid": [
        5.0,
        10.0
      ],
      "alpha_linolenic_acid": [
        0.6,
        1.2
      ]
    },
    "amdr_grams_day": {
      "carbohydrate": [
        225.0,
        325.0
      ],
      "fat": [
        55.55555555555556,
        77.77777777777777
      ],
      "protein": [
        50.0,
        150.0
      ],
      "linoleic_acid": [
        11.11111111111111,
        22.22222222222222
      ],
      "alpha_linolenic_acid": [
        1.3333333333333333,
        2.6666666666666665
      ]
    },
    "who_fat_limits_grams_day": {
      "saturated_fat": 22.22222222222222,
      "trans_fat": 2.2222222222222223
    }
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "reference_lookup",
    "references": [
      "dri-tables",
      "atwater",
      "who-fats-2023"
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

## efsa-water

`POST /v2/calculate/efsa-water` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**efsa-total-water-2010** · Revision 1.0.0 · 2 ≤ age < 125 years

**Calculation**

Evidence type `reference_lookup`

Select the EFSA adequate intake of total water by age, sex and life stage.

Population reference for moderate temperature and activity (PAL 1.6). Includes food moisture and all beverages. This lookup cannot estimate individual fluid needs, sweat replacement or fluid restrictions.

Supply one age field or both ISO dates, never both forms. Select the life stage explicitly. Pregnancy and lactation use the female reference from ages 18 through 50. Use only in moderate conditions.

Sources include [efsa-water-2010](../references.md#efsa-water-2010), [nnr-water-2023](../references.md#nnr-water-2023), [zhou-water](../references.md#zhou-water).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `stage` | `standard`, `pregnant`, `lactating` | Yes | Specify standard, pregnant or lactating. Life-stage increments are supported for females aged 18 through 50. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EfsaWaterResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.total_water_ml_day` | integer | Yes | Population adequate intake in mL/day from all drinks and food moisture. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/efsa-water \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 35,
  "sex": "female",
  "stage": "standard"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 35, 'sex': 'female', 'stage': 'standard'}
print(calculate("efsa-water", **inputs))
```

```json
{
  "calculator": "efsa-water",
  "method": "efsa-total-water-2010",
  "method_version": "1.0.0",
  "result": {
    "total_water_ml_day": 2000
  },
  "warnings": [],
  "notes": [
    "Total water includes food moisture and all drinks. This is a population reference."
  ],
  "evidence": {
    "type": "reference_lookup",
    "references": [
      "efsa-water-2010",
      "nnr-water-2023",
      "zhou-water"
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

## free-sugars

`POST /v2/calculate/free-sugars` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-free-sugars** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `guideline_comparison`

Daily energy × 0.10 or 0.05 divided by 4 kcal/g.

Thresholds for free sugars. The lower threshold is conditional.



Sources include [who-sugars-2015](../references.md#who-sugars-2015), [atwater](../references.md#atwater).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `energy_kcal` | number | Yes | Energy in kcal for the meal or daily reference calculation. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FreeSugarsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.ten_percent_g` | number | Yes | Free sugar equivalent of 10% of energy, in grams. |
| `result.five_percent_g` | number | Yes | Free sugar equivalent of 5% of energy, in grams. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/free-sugars \
  -H 'Content-Type: application/json' \
  -d '{
  "energy_kcal": 2000
}'
```

```python
from biomathkit import calculate

inputs = {'energy_kcal': 2000}
print(calculate("free-sugars", **inputs))
```

```json
{
  "calculator": "free-sugars",
  "method": "who-free-sugars",
  "method_version": "1.0.0",
  "result": {
    "ten_percent_g": 50.0,
    "five_percent_g": 25.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "who-sugars-2015",
      "atwater"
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

## macronutrients

`POST /v2/calculate/macronutrients` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**general-atwater** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Grams = kcal × fraction / energy per gram (4, 4, 9).

Caller-selected split. Excludes alcohol, polyols and special fiber factors.

The three percentages must sum to 100.

Sources include [atwater](../references.md#atwater).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `energy_kcal` | number | Yes | Energy in kcal for the meal or daily reference calculation. ≤ `10000000.0`, > `0` |
| `carbohydrate_percent` | number | Yes | Carbohydrate share of energy in percent. ≥ `0`, ≤ `100` |
| `protein_percent` | number | Yes | Protein share of energy in percent. ≥ `0`, ≤ `100` |
| `fat_percent` | number | Yes | Fat share of energy in percent. ≥ `0`, ≤ `100` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MacronutrientsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.carbohydrate_g` | number | Yes | Carbohydrate mass in grams. |
| `result.protein_g` | number | Yes | Protein mass in grams. |
| `result.fat_g` | number | Yes | Fat mass in grams. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/macronutrients \
  -H 'Content-Type: application/json' \
  -d '{
  "energy_kcal": 2000,
  "carbohydrate_percent": 50,
  "protein_percent": 20,
  "fat_percent": 30
}'
```

```python
from biomathkit import calculate

inputs = {'carbohydrate_percent': 50,
 'energy_kcal': 2000,
 'fat_percent': 30,
 'protein_percent': 20}
print(calculate("macronutrients", **inputs))
```

```json
{
  "calculator": "macronutrients",
  "method": "general-atwater",
  "method_version": "1.0.0",
  "result": {
    "carbohydrate_g": 250.0,
    "protein_g": 100.0,
    "fat_g": 66.66666666666667
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "atwater"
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

## meal-energy

`POST /v2/calculate/meal-energy` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**general-atwater** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

4 × available carbohydrate + 4 × protein + 9 × fat

Excludes alcohol, polyols and special fiber factors.



Sources include [atwater](../references.md#atwater).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `available_carbohydrate_g` | number | Yes | Available carbohydrate mass in grams. ≥ `0`, ≤ `10000000.0` |
| `protein_g` | number | Yes | Protein mass in grams. ≥ `0`, ≤ `10000000.0` |
| `fat_g` | number | Yes | Fat mass in grams. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MealEnergyResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.energy_kcal` | number | Yes | Energy in kcal for the meal or daily reference calculation. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/meal-energy \
  -H 'Content-Type: application/json' \
  -d '{
  "available_carbohydrate_g": 10,
  "protein_g": 20,
  "fat_g": 10
}'
```

```python
from biomathkit import calculate

inputs = {'available_carbohydrate_g': 10, 'fat_g': 10, 'protein_g': 20}
print(calculate("meal-energy", **inputs))
```

```json
{
  "calculator": "meal-energy",
  "method": "general-atwater",
  "method_version": "1.0.0",
  "result": {
    "energy_kcal": 210.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "atwater"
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
