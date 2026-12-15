# Supplements calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[daily-intake](#daily-intake) · [mineral-equivalents](#mineral-equivalents)

## daily-intake

`POST /v2/calculate/daily-intake` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**mass-per-body-weight** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Sum daily masses of one nutrient across distinct sources. Convert mg/kg/day using measured weight in kg.

Use one chemical form and mass basis. A missing amount makes both totals unknown. No dosing recommendations.



Sources include [ucum](../references.md#ucum).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `sources` | array of Intake | Yes | Distinct food or supplement sources of one nutrient. min items `1`, max items `100` |
| `sources[].id` | string | Yes | Stable calculator ID. pattern `^[a-zA-Z0-9._-]{1,64}$` |
| `sources[].amount` | number or null | Yes | Quantity in the source unit defined by the selected rule. ≥ `0`, ≤ `10000000.0` |
| `sources[].basis` | `mg_day`, `mg_kg_day` | Yes | Absolute daily mass or daily mass per kilogram. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | DailyIntakeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.nutrient` | string | Yes | Canonical nutrient ID including chemical form and unit. |
| `result.known_mg_day` | number | Yes | Sum of supplied masses in mg/day. |
| `result.mg_day` | number or null | Yes | Total mass per day in milligrams. |
| `result.mg_kg_day` | number or null | Yes | Daily milligrams per kilogram body weight. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/daily-intake \
  -H 'Content-Type: application/json' \
  -d '{
  "nutrient": "magnesium",
  "weight_kg": 80,
  "sources": [
    {
      "id": "food",
      "amount": 200,
      "basis": "mg_day"
    },
    {
      "id": "supplement",
      "amount": 1.5,
      "basis": "mg_kg_day"
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'nutrient': 'magnesium',
 'sources': [{'amount': 200, 'basis': 'mg_day', 'id': 'food'},
             {'amount': 1.5,
              'basis': 'mg_kg_day',
              'id': 'supplement'}],
 'weight_kg': 80}
print(calculate("daily-intake", **inputs))
```

```json
{
  "calculator": "daily-intake",
  "method": "mass-per-body-weight",
  "method_version": "1.0.0",
  "result": {
    "nutrient": "magnesium",
    "known_mg_day": 320.0,
    "mg_day": 320.0,
    "mg_kg_day": 4.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "ucum"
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

## mineral-equivalents

`POST /v2/calculate/mineral-equivalents` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**stoichiometric-mass** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Formula mass and elemental atomic weight in mg/mmol. Ionic mEq = mmol × absolute charge.

Pure compounds in the stated hydration state. Supply the actual label basis. Stoichiometric equivalents do not estimate absorption or dosing.



Sources include [ciaaw](../references.md#ciaaw), [pubchem-mgo](../references.md#pubchem-mgo), [pubchem-caco3](../references.md#pubchem-caco3), [pubchem-ferrous](../references.md#pubchem-ferrous), [ods-k](../references.md#ods-k), [ucum](../references.md#ucum).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `form` | `sodium_chloride`, `potassium_chloride`, `magnesium_oxide`, `calcium_carbonate`, `ferrous_sulfate_anhydrous`, `ferrous_sulfate_heptahydrate` | Yes | Exact chemical compound and hydration state. |
| `basis` | `compound_mg`, `elemental_mg`, `elemental_mmol`, `elemental_meq` | Yes | Unit and mass basis of the supplied quantity. |
| `amount` | number | Yes | Quantity in the source unit defined by the selected rule. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MineralEquivalentsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.element` | string | Yes | Element represented by the mineral amount. |
| `result.compound_mg` | number | Yes | Mass of pure compound in mg. |
| `result.elemental_mg` | number | Yes | Elemental mass in milligrams. |
| `result.elemental_mmol` | number | Yes | Element amount in millimoles. |
| `result.elemental_meq` | number | Yes | Milliequivalents for the specified ionic charge. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/mineral-equivalents \
  -H 'Content-Type: application/json' \
  -d '{
  "form": "magnesium_oxide",
  "basis": "compound_mg",
  "amount": 403.04
}'
```

```python
from biomathkit import calculate

inputs = {'amount': 403.04,
 'basis': 'compound_mg',
 'form': 'magnesium_oxide'}
print(calculate("mineral-equivalents", **inputs))
```

```json
{
  "calculator": "mineral-equivalents",
  "method": "stoichiometric-mass",
  "method_version": "1.0.0",
  "result": {
    "element": "magnesium",
    "compound_mg": 403.04,
    "elemental_mg": 243.05,
    "elemental_mmol": 10.0,
    "elemental_meq": 20.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "ciaaw",
      "pubchem-mgo",
      "pubchem-caco3",
      "pubchem-ferrous",
      "ods-k",
      "ucum"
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
