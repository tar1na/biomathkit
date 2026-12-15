# Metabolism calculations

BioMathKit 3.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[ada-risk](#ada-risk) · [estimated-average-glucose](#estimated-average-glucose) · [findrisc](#findrisc) · [friedewald](#friedewald) · [homa1](#homa1) · [lipid-panel](#lipid-panel) · [lipid-ratios](#lipid-ratios) · [metabolic-criteria](#metabolic-criteria) · [quicki](#quicki)

## ada-risk

`POST /v2/calculate/ada-risk` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**ada-seven-item** · Revision 1.1.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

Add age, sex, history, activity and weight points. Flag scores of five or more.

Adults without diagnosed diabetes. Supply weight points from the ADA chart. Screening only. The original Bang model excluded gestational diabetes.

Use the official weight-chart points. Gestational diabetes must be false for the male questionnaire.

Sources include [ada-risk](../references.md#ada-risk).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `gestational_diabetes` | boolean | Yes | Prior gestational diabetes. |
| `parent_or_sibling_history` | boolean | Yes | Diabetes in a parent or sibling. |
| `hypertension` | boolean | Yes | History of high blood pressure. |
| `physically_active` | boolean | Yes | Physical activity response on the ADA form. |
| `weight_chart_points` | `0`, `1`, `2`, `3` | Yes | Points from item seven of the official ADA form. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | AdaRiskResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.points` | integer | Yes | Total screening score. |
| `result.increased_risk` | boolean | Yes | Whether the screening score reaches the instrument threshold. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/ada-risk \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "sex": "male",
  "gestational_diabetes": false,
  "parent_or_sibling_history": true,
  "hypertension": false,
  "physically_active": true,
  "weight_chart_points": 1
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'gestational_diabetes': False,
 'hypertension': False,
 'parent_or_sibling_history': True,
 'physically_active': True,
 'sex': 'male',
 'weight_chart_points': 1}
print(calculate("ada-risk", **inputs))
```

```json
{
  "calculator": "ada-risk",
  "method": "ada-seven-item",
  "method_version": "1.1.0",
  "result": {
    "points": 5,
    "increased_risk": true
  },
  "warnings": [
    "Adults without diagnosed diabetes. Supply weight points from the ADA chart. Screening only. The original Bang model excluded gestational diabetes."
  ],
  "evidence": {
    "type": "published_score",
    "references": [
      "ada-risk"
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

## estimated-average-glucose

`POST /v2/calculate/estimated-average-glucose` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**adag** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

28.7 × HbA1c − 46.7 mg/dL. SI regression 1.59 × HbA1c − 2.59.

Adult ADAG estimate. Altered erythrocyte turnover may invalidate it.



Sources include [adag-2008](../references.md#adag-2008).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `hba1c_percent` | number | Yes | HbA1c on the NGSP percentage scale. ≥ `4`, ≤ `12` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EstimatedAverageGlucoseResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.mg_dl` | number | Yes | Estimated average glucose in mg/dL. |
| `result.mmol_l` | number | Yes | Estimated average glucose in mmol/L. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/estimated-average-glucose \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "hba1c_percent": 6
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50, 'hba1c_percent': 6}
print(calculate("estimated-average-glucose", **inputs))
```

```json
{
  "calculator": "estimated-average-glucose",
  "method": "adag",
  "method_version": "1.0.0",
  "result": {
    "mg_dl": 125.49999999999999,
    "mmol_l": 6.950000000000001
  },
  "warnings": [
    "Adult ADAG estimate. Altered erythrocyte turnover may invalidate it."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "adag-2008"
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

## findrisc

`POST /v2/calculate/findrisc` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**finnish-eight-item** · Revision 1.1.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

Sum eight questionnaire items, bands at 7, 12, 15, 21.

Eight-item screening score for adults without diagnosed diabetes. The original 2003 study evaluated a different version. No individual probability is inferred.

If relatives in both groups have diabetes, use first_degree. Use the reference form for eligibility.

Sources include [findrisc-form](../references.md#findrisc-form), [findrisc-guidance](../references.md#findrisc-guidance), [findrisc-2003](../references.md#findrisc-2003).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `waist_cm` | number | Yes | Waist circumference in centimetres, using the specified protocol. ≤ `10000000.0`, > `0` |
| `daily_activity_30_min` | boolean | Yes | At least 30 minutes of activity per day. |
| `daily_fruit_or_vegetables` | boolean | Yes | Daily intake of vegetables, berries or fruit. |
| `bp_medication` | boolean | Yes | History of regular medication for high blood pressure. |
| `high_glucose_history` | boolean | Yes | Previous elevated blood glucose reading. |
| `family` | `none`, `extended`, `first_degree` | Yes | Select first_degree for a parent, sibling or child with diabetes. Otherwise select extended for a grandparent, aunt, uncle or first cousin. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FindriscResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.points` | integer | Yes | Total screening score. |
| `result.band` | string | Yes | FINDRISC screening band. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/findrisc \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "height_cm": 180,
  "weight_kg": 81,
  "sex": "male",
  "waist_cm": 90,
  "daily_activity_30_min": true,
  "daily_fruit_or_vegetables": true,
  "bp_medication": false,
  "high_glucose_history": false,
  "family": "none"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'bp_medication': False,
 'daily_activity_30_min': True,
 'daily_fruit_or_vegetables': True,
 'family': 'none',
 'height_cm': 180,
 'high_glucose_history': False,
 'sex': 'male',
 'waist_cm': 90,
 'weight_kg': 81}
print(calculate("findrisc", **inputs))
```

```json
{
  "calculator": "findrisc",
  "method": "finnish-eight-item",
  "method_version": "1.1.0",
  "result": {
    "points": 3,
    "band": "low"
  },
  "warnings": [
    "Eight-item screening score for adults without diagnosed diabetes. The original 2003 study evaluated a different version. No individual probability is inferred."
  ],
  "evidence": {
    "type": "published_score",
    "references": [
      "findrisc-form",
      "findrisc-guidance",
      "findrisc-2003"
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

## friedewald

`POST /v2/calculate/friedewald` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**friedewald-1972** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

VLDL-C = TG/5. LDL-C = TC − HDL-C − VLDL-C.

Fasting sample, TG below 400 mg/dL. Unreliable at low LDL and high TG. Exclude dysbetalipoproteinemia.



Sources include [friedewald-1972](../references.md#friedewald-1972).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `hdl_mg_dl` | number | Yes | HDL cholesterol concentration in mg/dL. ≤ `10000000.0`, > `0` |
| `total_cholesterol_mg_dl` | number | Yes | Total cholesterol in mg/dL. ≤ `10000000.0`, > `0` |
| `fasting_triglycerides_mg_dl` | number | Yes | Triglycerides in a fasting sample in mg/dL. > `0`, < `400` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FriedewaldResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.ldl_mg_dl` | number | Yes | LDL cholesterol in mg/dL. A lipid panel returns null without an equation. |
| `result.vldl_mg_dl` | number | Yes | Estimated VLDL cholesterol in mg/dL, when calculated. |
| `result.non_hdl_mg_dl` | number | Yes | Total minus HDL cholesterol in mg/dL, if both were supplied. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/friedewald \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 45,
  "hdl_mg_dl": 50,
  "total_cholesterol_mg_dl": 200,
  "fasting_triglycerides_mg_dl": 150
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 45,
 'fasting_triglycerides_mg_dl': 150,
 'hdl_mg_dl': 50,
 'total_cholesterol_mg_dl': 200}
print(calculate("friedewald", **inputs))
```

```json
{
  "calculator": "friedewald",
  "method": "friedewald-1972",
  "method_version": "1.0.0",
  "result": {
    "ldl_mg_dl": 120.0,
    "vldl_mg_dl": 30.0,
    "non_hdl_mg_dl": 150.0
  },
  "warnings": [
    "Fasting sample, TG below 400 mg/dL. Unreliable at low LDL and high TG. Exclude dysbetalipoproteinemia."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "friedewald-1972"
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

## homa1

`POST /v2/calculate/homa1` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**matthews-homa1** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

IR = GI/405, %S = 100/IR, %B = 360I/(G−63).

Fasting steady state only. HOMA1 approximation. Beta unavailable at glucose ≤63 mg/dL.



Sources include [matthews-1985](../references.md#matthews-1985).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `fasting_glucose_mg_dl` | number | Yes | Fasting plasma glucose in mg/dL. ≤ `10000000.0`, > `0` |
| `fasting_insulin_uiu_ml` | number | Yes | Fasting insulin in µIU/mL. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | Homa1Result | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.ir` | number | Yes | Fasting HOMA1 insulin resistance index. |
| `result.sensitivity_percent` | number | Yes | HOMA1 sensitivity as a percentage. |
| `result.beta_percent` | number or null | Yes | HOMA1 beta-cell function percentage, null when glucose is at most 63 mg/dL. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/homa1 \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "fasting_insulin_uiu_ml": 10,
  "fasting_glucose_mg_dl": 90
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'fasting_glucose_mg_dl': 90,
 'fasting_insulin_uiu_ml': 10}
print(calculate("homa1", **inputs))
```

```json
{
  "calculator": "homa1",
  "method": "matthews-homa1",
  "method_version": "1.0.0",
  "result": {
    "ir": 2.2222222222222223,
    "sensitivity_percent": 45.0,
    "beta_percent": 133.33333333333334
  },
  "warnings": [
    "Fasting steady state only. HOMA1 approximation. Beta unavailable at glucose ≤63 mg/dL."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "matthews-1985"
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

## lipid-panel

`POST /v2/calculate/lipid-panel` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**lipid-panel** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

Non-HDL = TC − HDL. Martin–Hopkins uses TG / stratum factor. Sampson uses the NIH quadratic regression. All concentrations in mg/dL.

Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories.

TC must cover HDL. Omit equation to skip estimation. For LDL include triglycerides and the chosen equation. Invalid estimates are rejected.

Sources include [acc-lipids-2026](../references.md#acc-lipids-2026), [sampson-2020](../references.md#sampson-2020), [martin-2013](../references.md#martin-2013), [friedewald-1972](../references.md#friedewald-1972), [lipid-ratios](../references.md#lipid-ratios).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `total_cholesterol_mg_dl` | number | Yes | Total cholesterol in mg/dL. ≤ `10000000.0`, > `0` |
| `hdl_mg_dl` | number | Yes | HDL cholesterol concentration in mg/dL. ≤ `10000000.0`, > `0` |
| `triglycerides_mg_dl` | number or null | No | Triglycerides in mg/dL. ≤ `10000000.0`, > `0`, default `null` |
| `equation` | `sampson`, `martin-hopkins`, `friedewald` or null | No | Selected equation. Omit for a lipid panel without an LDL estimate. default `null` |
| `fasting` | boolean or null | No | Whether the sample was taken fasting. default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | LipidPanelResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.non_hdl_mg_dl` | number | Yes | Total minus HDL cholesterol in mg/dL, if both were supplied. |
| `result.ldl_mg_dl` | number or null | Yes | LDL cholesterol in mg/dL. A lipid panel returns null without an equation. |
| `result.vldl_mg_dl` | number or null | Yes | Estimated VLDL cholesterol in mg/dL, when calculated. |
| `result.equation` | string or null | Yes | Selected equation. Omit for a lipid panel without an LDL estimate. |
| `result.martin_factor` | number or null | Yes | TG to VLDL-C factor from the selected stratum, only for Martin–Hopkins. |
| `result.ratios` | map of number | Yes | Ratios to HDL computed from the available concentrations in mg/dL. |
| `warnings` | array of string | Yes | Applicability and interpretation limits for this method. |
| `evidence` | Evidence | Yes | Method classification, source IDs and exact reference files used. |
| `evidence.type` | string | Yes | Category of evidence supporting the method. |
| `evidence.references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |
| `evidence.datasets` | map of string | Yes | Reference filenames mapped to SHA-256 checksums used for this result. |
| `quality` | Quality | Yes | Completeness of requested inputs, independent of clinical validity. |
| `quality.complete` | boolean | Yes | No required contribution to the requested quantities is missing. |
| `quality.missing_inputs` | array of string | Yes | Missing contributions or intervals. |
| `quality.estimated_inputs` | array of string | Yes | Contributions explicitly marked as estimated by the caller. |

### Worked comparison

![The three LDL estimates span 150.00 to 163.85 mg/dL for the same synthetic fasting panel.](../brand/example-ldl.svg)

[Open the notebook](../../examples/biomathkit-tour.ipynb)

### Friedewald

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \
  -H 'Content-Type: application/json' \
  -d '{
  "total_cholesterol_mg_dl": 250,
  "hdl_mg_dl": 40,
  "triglycerides_mg_dl": 300,
  "fasting": true,
  "equation": "friedewald"
}'
```

```python
from biomathkit import calculate

inputs = {'equation': 'friedewald',
 'fasting': True,
 'hdl_mg_dl': 40,
 'total_cholesterol_mg_dl': 250,
 'triglycerides_mg_dl': 300}
print(calculate("lipid-panel", **inputs))
```

```json
{
  "calculator": "lipid-panel",
  "method": "lipid-panel",
  "method_version": "1.0.0",
  "result": {
    "non_hdl_mg_dl": 210.0,
    "ldl_mg_dl": 150.0,
    "vldl_mg_dl": 60.0,
    "equation": "friedewald",
    "martin_factor": null,
    "ratios": {
      "ldl_hdl": 3.75,
      "tc_hdl": 6.25,
      "tg_hdl": 7.5
    }
  },
  "warnings": [
    "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "acc-lipids-2026",
      "sampson-2020",
      "martin-2013",
      "friedewald-1972",
      "lipid-ratios"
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

### Sampson–NIH

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \
  -H 'Content-Type: application/json' \
  -d '{
  "total_cholesterol_mg_dl": 250,
  "hdl_mg_dl": 40,
  "triglycerides_mg_dl": 300,
  "fasting": true,
  "equation": "sampson"
}'
```

```python
from biomathkit import calculate

inputs = {'equation': 'sampson',
 'fasting': True,
 'hdl_mg_dl': 40,
 'total_cholesterol_mg_dl': 250,
 'triglycerides_mg_dl': 300}
print(calculate("lipid-panel", **inputs))
```

```json
{
  "calculator": "lipid-panel",
  "method": "lipid-panel",
  "method_version": "1.0.0",
  "result": {
    "non_hdl_mg_dl": 210.0,
    "ldl_mg_dl": 154.18251627597692,
    "vldl_mg_dl": 58.89591919660997,
    "equation": "sampson",
    "martin_factor": null,
    "ratios": {
      "ldl_hdl": 3.854562906899423,
      "tc_hdl": 6.25,
      "tg_hdl": 7.5
    }
  },
  "warnings": [
    "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "acc-lipids-2026",
      "sampson-2020",
      "martin-2013",
      "friedewald-1972",
      "lipid-ratios"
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

### Martin–Hopkins

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \
  -H 'Content-Type: application/json' \
  -d '{
  "total_cholesterol_mg_dl": 250,
  "hdl_mg_dl": 40,
  "triglycerides_mg_dl": 300,
  "fasting": true,
  "equation": "martin-hopkins"
}'
```

```python
from biomathkit import calculate

inputs = {'equation': 'martin-hopkins',
 'fasting': True,
 'hdl_mg_dl': 40,
 'total_cholesterol_mg_dl': 250,
 'triglycerides_mg_dl': 300}
print(calculate("lipid-panel", **inputs))
```

```json
{
  "calculator": "lipid-panel",
  "method": "lipid-panel",
  "method_version": "1.0.0",
  "result": {
    "non_hdl_mg_dl": 210.0,
    "ldl_mg_dl": 163.84615384615384,
    "vldl_mg_dl": 46.15384615384615,
    "equation": "martin-hopkins",
    "martin_factor": 6.5,
    "ratios": {
      "ldl_hdl": 4.096153846153846,
      "tc_hdl": 6.25,
      "tg_hdl": 7.5
    }
  },
  "warnings": [
    "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "acc-lipids-2026",
      "sampson-2020",
      "martin-2013",
      "friedewald-1972",
      "lipid-ratios"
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

### Non-HDL only

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \
  -H 'Content-Type: application/json' \
  -d '{
  "total_cholesterol_mg_dl": 250,
  "hdl_mg_dl": 40,
  "triglycerides_mg_dl": 300,
  "fasting": true
}'
```

```python
from biomathkit import calculate

inputs = {'fasting': True,
 'hdl_mg_dl': 40,
 'total_cholesterol_mg_dl': 250,
 'triglycerides_mg_dl': 300}
print(calculate("lipid-panel", **inputs))
```

```json
{
  "calculator": "lipid-panel",
  "method": "lipid-panel",
  "method_version": "1.0.0",
  "result": {
    "non_hdl_mg_dl": 210.0,
    "ldl_mg_dl": null,
    "vldl_mg_dl": null,
    "equation": null,
    "martin_factor": null,
    "ratios": {
      "tc_hdl": 6.25,
      "tg_hdl": 7.5
    }
  },
  "warnings": [
    "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "acc-lipids-2026",
      "sampson-2020",
      "martin-2013",
      "friedewald-1972",
      "lipid-ratios"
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

## lipid-ratios

`POST /v2/calculate/lipid-ratios` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**lipid-ratios** · Revision 1.1.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Divide each supplied lipid concentration by HDL-C.

TG/HDL depends on concentration units. Use mg/dL.

Supply at least one of LDL, total cholesterol or triglycerides in addition to HDL.

Sources include [lipid-ratios](../references.md#lipid-ratios), [acc-lipids-2026](../references.md#acc-lipids-2026).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `hdl_mg_dl` | number | Yes | HDL cholesterol concentration in mg/dL. ≤ `10000000.0`, > `0` |
| `ldl_mg_dl` | number or null | No | Measured LDL cholesterol in mg/dL. ≤ `10000000.0`, > `0`, default `null` |
| `total_cholesterol_mg_dl` | number or null | No | Total cholesterol in mg/dL. ≤ `10000000.0`, > `0`, default `null` |
| `triglycerides_mg_dl` | number or null | No | Triglycerides in mg/dL. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | LipidRatiosResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.non_hdl_mg_dl` | number or null | Yes | Total minus HDL cholesterol in mg/dL, if both were supplied. |
| `result.ratios` | map of number | Yes | Ratios to HDL computed from the available concentrations in mg/dL. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-ratios \
  -H 'Content-Type: application/json' \
  -d '{
  "hdl_mg_dl": 50,
  "total_cholesterol_mg_dl": 200
}'
```

```python
from biomathkit import calculate

inputs = {'hdl_mg_dl': 50, 'total_cholesterol_mg_dl': 200}
print(calculate("lipid-ratios", **inputs))
```

```json
{
  "calculator": "lipid-ratios",
  "method": "lipid-ratios",
  "method_version": "1.1.0",
  "result": {
    "non_hdl_mg_dl": 150.0,
    "ratios": {
      "tc_hdl": 4.0
    }
  },
  "warnings": [
    "TG/HDL depends on concentration units. Use mg/dL."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "lipid-ratios",
      "acc-lipids-2026"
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

## metabolic-criteria

`POST /v2/calculate/metabolic-criteria` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**harmonized-2009** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Count waist, TG ≥150, low HDL, BP ≥130 or ≥85, glucose ≥100 including applicable treatment.

Provide the population- and sex-specific waist threshold from your guideline. Criteria count only.

Systolic pressure must exceed diastolic. Provide the appropriate waist threshold for the population.

Sources include [metabolic-2009](../references.md#metabolic-2009).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `waist_cm` | number | Yes | Waist circumference in centimetres, using the specified protocol. ≤ `10000000.0`, > `0` |
| `waist_cutoff_cm` | number | Yes | Population-specific waist threshold in centimetres, supplied by the caller. ≤ `10000000.0`, > `0` |
| `triglycerides_mg_dl` | number | Yes | Triglycerides in mg/dL. ≤ `10000000.0`, > `0` |
| `hdl_mg_dl` | number | Yes | HDL cholesterol concentration in mg/dL. ≤ `10000000.0`, > `0` |
| `systolic_mmhg` | number | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `10000000.0`, > `0` |
| `diastolic_mmhg` | number | Yes | Diastolic pressure in mmHg. ≤ `10000000.0`, > `0` |
| `fasting_glucose_mg_dl` | number | Yes | Fasting plasma glucose in mg/dL. ≤ `10000000.0`, > `0` |
| `treated_high_tg` | boolean | Yes | Treatment for high triglycerides. |
| `treated_low_hdl` | boolean | Yes | Treatment for low HDL. |
| `treated_hypertension` | boolean | Yes | Treatment for high blood pressure. |
| `treated_hyperglycemia` | boolean | Yes | Treatment for high glucose. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MetabolicCriteriaResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.criteria_met` | integer | Yes | Number of criteria met out of five. |
| `result.criteria` | map of boolean | Yes | Flags for individual metabolic criteria. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/metabolic-criteria \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "sex": "male",
  "waist_cm": 102,
  "waist_cutoff_cm": 102,
  "triglycerides_mg_dl": 150,
  "hdl_mg_dl": 40,
  "systolic_mmhg": 130,
  "diastolic_mmhg": 80,
  "fasting_glucose_mg_dl": 90,
  "treated_high_tg": false,
  "treated_low_hdl": false,
  "treated_hypertension": false,
  "treated_hyperglycemia": false
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'diastolic_mmhg': 80,
 'fasting_glucose_mg_dl': 90,
 'hdl_mg_dl': 40,
 'sex': 'male',
 'systolic_mmhg': 130,
 'treated_high_tg': False,
 'treated_hyperglycemia': False,
 'treated_hypertension': False,
 'treated_low_hdl': False,
 'triglycerides_mg_dl': 150,
 'waist_cm': 102,
 'waist_cutoff_cm': 102}
print(calculate("metabolic-criteria", **inputs))
```

```json
{
  "calculator": "metabolic-criteria",
  "method": "harmonized-2009",
  "method_version": "1.0.0",
  "result": {
    "criteria_met": 3,
    "criteria": {
      "waist": true,
      "triglycerides": true,
      "hdl": false,
      "pressure": true,
      "glucose": false
    }
  },
  "warnings": [
    "Provide the population- and sex-specific waist threshold from your guideline. Criteria count only."
  ],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "metabolic-2009"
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

## quicki

`POST /v2/calculate/quicki` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**katz** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

1 / (log10 fasting insulin + log10 fasting glucose)

Use µIU/mL and mg/dL.

The sum of the two logarithms must be positive.

Sources include [katz-2000](../references.md#katz-2000).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `fasting_glucose_mg_dl` | number | Yes | Fasting plasma glucose in mg/dL. ≤ `10000000.0`, > `0` |
| `fasting_insulin_uiu_ml` | number | Yes | Fasting insulin in µIU/mL. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | QuickiResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.quicki` | number | Yes | Quantitative insulin sensitivity check index. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/quicki \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "fasting_insulin_uiu_ml": 10,
  "fasting_glucose_mg_dl": 100
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'fasting_glucose_mg_dl': 100,
 'fasting_insulin_uiu_ml': 10}
print(calculate("quicki", **inputs))
```

```json
{
  "calculator": "quicki",
  "method": "katz",
  "method_version": "1.0.0",
  "result": {
    "quicki": 0.3333333333333333
  },
  "warnings": [
    "Use µIU/mL and mg/dL."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "katz-2000"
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
