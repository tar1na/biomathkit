# Specialist calculations

BioMathKit 3.0.2 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[absolute-egfr](#absolute-egfr) · [acid-base-gaps](#acid-base-gaps) · [adjusted-nutrition-weight](#adjusted-nutrition-weight) · [cha2ds2-va](#cha2ds2-va) · [cha2ds2-vasc](#cha2ds2-vasc) · [fena](#fena) · [framingham-hard-chd](#framingham-hard-chd) · [has-bled](#has-bled) · [hillier-sodium](#hillier-sodium) · [qtc-rautaharju](#qtc-rautaharju)

Enable these ten adult methods on a separate server with `BIOMATHKIT_ENABLE_SPECIALIST=true` before using the HTTP examples. Use `biomathkit mcp --include-specialist` for stdio. Check each method’s eligibility and units. These calculations cannot determine treatment, drug doses or emergency care.

## absolute-egfr

`POST /v2/calculate/absolute-egfr` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**deindex-mosteller** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `arithmetic`

Absolute eGFR in mL/min = indexed eGFR × Mosteller BSA / 1.73.

Input must be indexed per 1.73 m². This is a unit transformation, not measured clearance. No dosing advice.



Sources include [nkf-bsa](../references.md#nkf-bsa), [mosteller-1987](../references.md#mosteller-1987).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `indexed_egfr` | number | Yes | Estimated filtration in mL/min/1.73 m². ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | AbsoluteEgfrResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.absolute_ml_min` | number | Yes | Absolute estimate in mL/min. |
| `result.area_m2` | number | Yes | Estimated body surface area in square metres. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/absolute-egfr \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 37,
  "weight_kg": 80,
  "height_cm": 180,
  "indexed_egfr": 86.5
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 37,
 'height_cm': 180,
 'indexed_egfr': 86.5,
 'weight_kg': 80}
print(calculate("absolute-egfr", include_specialist=True, **inputs))
```

```json
{
  "calculator": "absolute-egfr",
  "method": "deindex-mosteller",
  "method_version": "1.0.0",
  "result": {
    "absolute_ml_min": 100.0,
    "area_m2": 2.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "nkf-bsa",
      "mosteller-1987"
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

## acid-base-gaps

`POST /v2/calculate/acid-base-gaps` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**figge-delta** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

Gap = Na − Cl − bicarbonate. Corrected gap adds 2.5 × (reference albumin − albumin) in g/dL. Delta gap = gap excess − bicarbonate deficit. Delta ratio divides excess by deficit.

Use one draw and explicit lab baselines. Potassium excluded. Corrected fields require both albumins. Ratio requires positive deficit and elevated gap. No acid-base diagnosis.

Use gap_excess_mmol_l for the increase above the reference gap. delta_gap_mmol_l also subtracts the bicarbonate deficit. Supply both albumin values or omit both.

Sources include [figge](../references.md#figge), [delta-gap](../references.md#delta-gap), [delta-ratio](../references.md#delta-ratio), [anion-limits](../references.md#anion-limits), [merck-anion](../references.md#merck-anion).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `sodium_mmol_l` | number | Yes | Serum sodium in mmol/L. ≤ `10000000.0`, > `0` |
| `chloride_mmol_l` | number | Yes | Serum chloride in mmol/L. ≤ `10000000.0`, > `0` |
| `bicarbonate_mmol_l` | number | Yes | Serum bicarbonate in mmol/L. ≥ `0`, ≤ `10000000.0` |
| `reference_gap_mmol_l` | number | Yes | Laboratory reference gap without potassium, mmol/L. ≤ `10000000.0`, > `0` |
| `reference_bicarbonate_mmol_l` | number | Yes | Reference bicarbonate in mmol/L. ≤ `10000000.0`, > `0` |
| `albumin_g_dl` | number or null | No | Measured albumin in g/dL. ≤ `10000000.0`, > `0`, default `null` |
| `reference_albumin_g_dl` | number or null | No | Reference albumin in g/dL. Supply together with measured albumin. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | AcidBaseGapsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.gap_mmol_l` | number | Yes | Anion gap in mmol/L. |
| `result.gap_excess_mmol_l` | number | Yes | Gap above baseline, mmol/L. |
| `result.bicarbonate_deficit_mmol_l` | number | Yes | Reference minus measured bicarbonate, mmol/L. |
| `result.delta_gap_mmol_l` | number | Yes | Gap excess minus bicarbonate deficit, mmol/L. |
| `result.delta_ratio` | number or null | Yes | Gap excess divided by positive bicarbonate deficit. |
| `result.corrected_gap_mmol_l` | number or null | Yes | Albumin-adjusted gap, mmol/L. |
| `result.corrected_gap_excess_mmol_l` | number or null | Yes | Adjusted gap minus reference gap, mmol/L. |
| `result.corrected_delta_gap_mmol_l` | number or null | Yes | Delta gap after albumin adjustment, mmol/L. |
| `result.corrected_delta_ratio` | number or null | Yes | Delta ratio after albumin adjustment. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/acid-base-gaps \
  -H 'Content-Type: application/json' \
  -d '{
  "sodium_mmol_l": 140,
  "chloride_mmol_l": 102,
  "bicarbonate_mmol_l": 16,
  "reference_gap_mmol_l": 12,
  "reference_bicarbonate_mmol_l": 24,
  "albumin_g_dl": 2,
  "reference_albumin_g_dl": 4
}'
```

```python
from biomathkit import calculate

inputs = {'albumin_g_dl': 2,
 'bicarbonate_mmol_l': 16,
 'chloride_mmol_l': 102,
 'reference_albumin_g_dl': 4,
 'reference_bicarbonate_mmol_l': 24,
 'reference_gap_mmol_l': 12,
 'sodium_mmol_l': 140}
print(calculate("acid-base-gaps", include_specialist=True, **inputs))
```

```json
{
  "calculator": "acid-base-gaps",
  "method": "figge-delta",
  "method_version": "1.0.0",
  "result": {
    "gap_mmol_l": 22.0,
    "gap_excess_mmol_l": 10.0,
    "bicarbonate_deficit_mmol_l": 8.0,
    "delta_gap_mmol_l": 2.0,
    "delta_ratio": 1.25,
    "corrected_gap_mmol_l": 27.0,
    "corrected_gap_excess_mmol_l": 15.0,
    "corrected_delta_gap_mmol_l": 7.0,
    "corrected_delta_ratio": 1.875
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "figge",
      "delta-gap",
      "delta-ratio",
      "anion-limits",
      "merck-anion"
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

## adjusted-nutrition-weight

`POST /v2/calculate/adjusted-nutrition-weight` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**espen-omm-2026** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Reference mass at BMI 25 plus 25% of actual weight above that reference.

ESPEN adult obesity management nutrition convention only. Not a personal target, medication weight or dose.



Sources include [espen-adjusted](../references.md#espen-adjusted), [cdc-adult](../references.md#cdc-adult).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `protocol` | `"espen_omm_nutrition"` | Yes | Confirm the named protocol and its eligibility criteria. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | AdjustedNutritionWeightResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.reference_kg` | number | Yes | Reference body mass at BMI 25 in kg. |
| `result.adjusted_kg` | number | Yes | Adjusted weight in kg for this nutrition protocol. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/adjusted-nutrition-weight \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 48,
  "weight_kg": 140,
  "height_cm": 200,
  "protocol": "espen_omm_nutrition"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 48,
 'height_cm': 200,
 'protocol': 'espen_omm_nutrition',
 'weight_kg': 140}
print(calculate("adjusted-nutrition-weight", include_specialist=True, **inputs))
```

```json
{
  "calculator": "adjusted-nutrition-weight",
  "method": "espen-omm-2026",
  "method_version": "1.0.0",
  "result": {
    "reference_kg": 100.0,
    "adjusted_kg": 110.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "espen-adjusted",
      "cdc-adult"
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

## cha2ds2-va

`POST /v2/calculate/cha2ds2-va` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**esc-af-2024** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

One point each for C, H, D and V, two for S, age 65–74 adds one and 75+ adds two.

Confirmed adult AF only. Supply clinician-assessed criteria for the specified edition. A point total alone cannot determine treatment.



Sources include [esc-af-2024](../references.md#esc-af-2024).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `confirmed_af` | `true` | Yes | Confirm established adult atrial fibrillation. |
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `heart_failure` | boolean | Yes | Heart failure criterion met for the chosen AF score. |
| `hypertension` | boolean | Yes | History of high blood pressure. |
| `diabetes` | boolean | Yes | Whether diabetes is present. |
| `stroke_tia_embolism` | boolean | Yes | Prior stroke, TIA or systemic embolism. |
| `vascular_disease` | boolean | Yes | Vascular disease criterion met under the selected score. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | Cha2Ds2VaResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.score` | integer | Yes | Unrounded score in the specified method. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/cha2ds2-va \
  -H 'Content-Type: application/json' \
  -d '{
  "confirmed_af": true,
  "age_years": 70,
  "heart_failure": false,
  "hypertension": true,
  "diabetes": false,
  "stroke_tia_embolism": true,
  "vascular_disease": false
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 70,
 'confirmed_af': True,
 'diabetes': False,
 'heart_failure': False,
 'hypertension': True,
 'stroke_tia_embolism': True,
 'vascular_disease': False}
print(calculate("cha2ds2-va", include_specialist=True, **inputs))
```

```json
{
  "calculator": "cha2ds2-va",
  "method": "esc-af-2024",
  "method_version": "1.0.0",
  "result": {
    "score": 4
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "esc-af-2024"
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

## cha2ds2-vasc

`POST /v2/calculate/cha2ds2-vasc` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**cha2ds2-vasc** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

Add the female sex category point to the CHA₂DS₂-VA components.

Confirmed adult AF only. Supply clinician-assessed criteria for the specified edition. A point total alone cannot determine treatment.



Sources include [cha2ds2-vasc](../references.md#cha2ds2-vasc), [acc-af-2023](../references.md#acc-af-2023).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `confirmed_af` | `true` | Yes | Confirm established adult atrial fibrillation. |
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `heart_failure` | boolean | Yes | Heart failure criterion met for the chosen AF score. |
| `hypertension` | boolean | Yes | History of high blood pressure. |
| `diabetes` | boolean | Yes | Whether diabetes is present. |
| `stroke_tia_embolism` | boolean | Yes | Prior stroke, TIA or systemic embolism. |
| `vascular_disease` | boolean | Yes | Vascular disease criterion met under the selected score. |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | Cha2Ds2VascResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.score` | integer | Yes | Unrounded score in the specified method. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/cha2ds2-vasc \
  -H 'Content-Type: application/json' \
  -d '{
  "confirmed_af": true,
  "age_years": 70,
  "heart_failure": false,
  "hypertension": true,
  "diabetes": false,
  "stroke_tia_embolism": true,
  "vascular_disease": false,
  "sex": "female"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 70,
 'confirmed_af': True,
 'diabetes': False,
 'heart_failure': False,
 'hypertension': True,
 'sex': 'female',
 'stroke_tia_embolism': True,
 'vascular_disease': False}
print(calculate("cha2ds2-vasc", include_specialist=True, **inputs))
```

```json
{
  "calculator": "cha2ds2-vasc",
  "method": "cha2ds2-vasc",
  "method_version": "1.0.0",
  "result": {
    "score": 5
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "cha2ds2-vasc",
      "acc-af-2023"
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

## fena

`POST /v2/calculate/fena` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**fractional-sodium** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

100 × urine Na × serum creatinine / (serum Na × urine creatinine).

Paired serum and urine samples only. Diuretics and chronic kidney disease can affect interpretation. No assessment of kidney injury.



Sources include [fena](../references.md#fena).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `serum_na_mmol_l` | number | Yes | Serum sodium in mmol/L. ≤ `10000000.0`, > `0` |
| `urine_na_mmol_l` | number | Yes | Urine sodium in mmol/L. ≤ `10000000.0`, > `0` |
| `serum_creatinine_mg_dl` | number | Yes | Serum creatinine in mg/dL. ≤ `10000000.0`, > `0` |
| `urine_creatinine_mg_dl` | number | Yes | Urine creatinine in mg/dL. ≤ `10000000.0`, > `0` |
| `paired_samples` | `true` | Yes | Confirm paired serum and urine samples. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FenaResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.fena_percent` | number | Yes | Fractional sodium excretion as a percentage. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/fena \
  -H 'Content-Type: application/json' \
  -d '{
  "paired_samples": true,
  "serum_na_mmol_l": 140,
  "urine_na_mmol_l": 70,
  "serum_creatinine_mg_dl": 1,
  "urine_creatinine_mg_dl": 50
}'
```

```python
from biomathkit import calculate

inputs = {'paired_samples': True,
 'serum_creatinine_mg_dl': 1,
 'serum_na_mmol_l': 140,
 'urine_creatinine_mg_dl': 50,
 'urine_na_mmol_l': 70}
print(calculate("fena", include_specialist=True, **inputs))
```

```json
{
  "calculator": "fena",
  "method": "fractional-sodium",
  "method_version": "1.0.0",
  "result": {
    "fena_percent": 1.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "fena"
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

## framingham-hard-chd

`POST /v2/calculate/framingham-hard-chd` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**fhs-hard-chd** · Revision 1.0.0 · 30 ≤ age < 80 years

**Calculation**

Evidence type `published_equation`

10-year hard CHD risk = 100 × (1 − S₀ ^ exp(sum of centered predictor products)). Use the sex-specific continuous FHS model.

MI or coronary death only. Original cohort ages 30–79 without CHD, intermittent claudication or diabetes. Population calibration limits apply. No treatment thresholds.



Sources include [hard-chd](../references.md#hard-chd).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `30`, ≤ `79` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `total_cholesterol_mg_dl` | number | Yes | Total cholesterol in mg/dL. ≤ `10000000.0`, > `0` |
| `hdl_mg_dl` | number | Yes | HDL cholesterol concentration in mg/dL. ≤ `10000000.0`, > `0` |
| `systolic_mmhg` | number | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `350`, > `0` |
| `bp_treatment` | boolean | Yes | Whether blood pressure is treated. |
| `smoker` | boolean | Yes | Current cigarette smoking status. |
| `prior_chd` | `false` | Yes | Confirm absence of prior coronary heart disease. |
| `intermittent_claudication` | `false` | Yes | Confirm absence of intermittent claudication. |
| `diabetes` | `false` | Yes | Whether diabetes is present. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FraminghamHardChdResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.risk_percent` | number | Yes | Estimated 10-year hard CHD risk in percent. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/framingham-hard-chd \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 55,
  "sex": "male",
  "total_cholesterol_mg_dl": 205,
  "hdl_mg_dl": 49,
  "systolic_mmhg": 139,
  "bp_treatment": true,
  "smoker": true,
  "prior_chd": false,
  "diabetes": false,
  "intermittent_claudication": false
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 55,
 'bp_treatment': True,
 'diabetes': False,
 'hdl_mg_dl': 49,
 'intermittent_claudication': False,
 'prior_chd': False,
 'sex': 'male',
 'smoker': True,
 'systolic_mmhg': 139,
 'total_cholesterol_mg_dl': 205}
print(calculate("framingham-hard-chd", include_specialist=True, **inputs))
```

```json
{
  "calculator": "framingham-hard-chd",
  "method": "fhs-hard-chd",
  "method_version": "1.0.0",
  "result": {
    "risk_percent": 18.187182721325996
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "hard-chd"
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

## has-bled

`POST /v2/calculate/has-bled` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**acc-af-2023** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

One point for each reported risk factor plus one for age ≥65 under the ACC/AHA AF convention.

Confirmed adult AF. Renal and liver criteria score separately, as do drugs and alcohol. Do not use alone to determine anticoagulation.



Sources include [af-criteria](../references.md#af-criteria), [has-bled](../references.md#has-bled).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `confirmed_af` | `true` | Yes | Confirm established adult atrial fibrillation. |
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `uncontrolled_hypertension` | boolean | Yes | Uncontrolled hypertension criterion (systolic above 160 mmHg). |
| `abnormal_renal` | boolean | Yes | Renal criterion of the HAS-BLED score met. |
| `abnormal_liver` | boolean | Yes | Liver criterion of the HAS-BLED score met. |
| `stroke_history` | boolean | Yes | Prior stroke. |
| `bleeding_history_or_predisposition` | boolean | Yes | Bleeding history or predisposition criterion met. |
| `labile_inr` | boolean | Yes | Labile INR criterion met. |
| `bleeding_risk_drugs` | boolean | Yes | Concomitant drugs affecting bleeding risk criterion met. |
| `excess_alcohol` | boolean | Yes | Excess alcohol criterion met in the specified score. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HasBledResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.score` | integer | Yes | Unrounded score in the specified method. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/has-bled \
  -H 'Content-Type: application/json' \
  -d '{
  "confirmed_af": true,
  "age_years": 65,
  "uncontrolled_hypertension": false,
  "abnormal_renal": true,
  "abnormal_liver": false,
  "stroke_history": false,
  "bleeding_history_or_predisposition": false,
  "labile_inr": false,
  "bleeding_risk_drugs": false,
  "excess_alcohol": false
}'
```

```python
from biomathkit import calculate

inputs = {'abnormal_liver': False,
 'abnormal_renal': True,
 'age_years': 65,
 'bleeding_history_or_predisposition': False,
 'bleeding_risk_drugs': False,
 'confirmed_af': True,
 'excess_alcohol': False,
 'labile_inr': False,
 'stroke_history': False,
 'uncontrolled_hypertension': False}
print(calculate("has-bled", include_specialist=True, **inputs))
```

```json
{
  "calculator": "has-bled",
  "method": "acc-af-2023",
  "method_version": "1.0.0",
  "result": {
    "score": 2
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "af-criteria",
      "has-bled"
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

## hillier-sodium

`POST /v2/calculate/hillier-sodium` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**hillier-1999** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

Measured sodium + 2.4 × (glucose mg/dL − 100) / 100.

Experimental mean correction for elevated glucose. The relationship is nonlinear at high glucose, especially above 400 mg/dL. No treatment inference.



Sources include [hillier](../references.md#hillier).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `sodium_mmol_l` | number | Yes | Serum sodium in mmol/L. ≤ `10000000.0`, > `0` |
| `glucose_mg_dl` | number | Yes | Glucose in mg/dL. > `100` |
| `same_draw` | `true` | Yes | Confirm one blood draw. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HillierSodiumResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.estimated_sodium_mmol_l` | number | Yes | Estimated sodium after glucose correction in mmol/L. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/hillier-sodium \
  -H 'Content-Type: application/json' \
  -d '{
  "same_draw": true,
  "glucose_mg_dl": 300,
  "sodium_mmol_l": 132
}'
```

```python
from biomathkit import calculate

inputs = {'glucose_mg_dl': 300, 'same_draw': True, 'sodium_mmol_l': 132}
print(calculate("hillier-sodium", include_specialist=True, **inputs))
```

```json
{
  "calculator": "hillier-sodium",
  "method": "hillier-1999",
  "method_version": "1.0.0",
  "result": {
    "estimated_sodium_mmol_l": 136.8
  },
  "warnings": [],
  "notes": [
    "The sodium estimate uses the average Hillier correction."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "hillier"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": [
      "estimated_sodium_mmol_l"
    ]
  }
}
```

## qtc-rautaharju

`POST /v2/calculate/qtc-rautaharju` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**rautaharju-2014** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

QTc = QT × (120 + heart rate in beats per minute) / 180.

Adult rate correction only. No risk category or medication guidance.



Sources include [rautaharju](../references.md#rautaharju).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `qt_ms` | number | Yes | Measured QT interval in milliseconds. ≤ `10000000.0`, > `0` |
| `heart_rate_bpm` | number | Yes | Heart rate in beats per minute from the same observation. ≤ `300`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | QtcRautaharjuResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.rautaharju_ms` | number | Yes | Rate-corrected QT in milliseconds. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/qtc-rautaharju \
  -H 'Content-Type: application/json' \
  -d '{
  "qt_ms": 360,
  "heart_rate_bpm": 90
}'
```

```python
from biomathkit import calculate

inputs = {'heart_rate_bpm': 90, 'qt_ms': 360}
print(calculate("qtc-rautaharju", include_specialist=True, **inputs))
```

```json
{
  "calculator": "qtc-rautaharju",
  "method": "rautaharju-2014",
  "method_version": "1.0.0",
  "result": {
    "rautaharju_ms": 420.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "rautaharju"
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
