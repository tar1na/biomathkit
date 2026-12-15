# Longevity calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[frailty-index](#frailty-index) · [kdm](#kdm) · [phenoage](#phenoage)

## frailty-index

`POST /v2/calculate/frailty-index` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**deficit-accumulation** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

Mean of observed deficit scores in [0,1].

Use a validated multidomain deficit set with at least 30 observed items. No universal categories.



Sources include [searle-2008](../references.md#searle-2008).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `deficits` | array of number | Yes | Observed scores from a validated multidomain set, each between zero and one. each ≥ `0`, each ≤ `1`, min items `30`, max items `200` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FrailtyIndexResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.index` | number | Yes | Mean deficit score on a 0 to 1 scale. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/frailty-index \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 76,
  "deficits": [
    1,
    1,
    1,
    1,
    1,
    1,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 76,
 'deficits': [1,
              1,
              1,
              1,
              1,
              1,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0,
              0]}
print(calculate("frailty-index", **inputs))
```

```json
{
  "calculator": "frailty-index",
  "method": "deficit-accumulation",
  "method_version": "1.0.0",
  "result": {
    "index": 0.2
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "searle-2008"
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

## kdm

`POST /v2/calculate/kdm` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**klemera-doubal** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

[Σ((x−q)k/s²)+age/variance] / [Σ(k/s)²+1/variance]

Requires externally fitted cohort parameters in matching units. No default calibration.

Use a positive residual SD for each marker and at least one nonzero slope.

Sources include [klemera-2006](../references.md#klemera-2006).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `age_variance_years2` | number | Yes | Age variance term from calibration in years squared. ≤ `10000000.0`, > `0` |
| `markers` | array of Marker | Yes | Observed biomarkers and corresponding model coefficients from the same calibration. min items `1`, max items `128` |
| `markers[].observation` | number | Yes | Measured marker value in the calibration units. |
| `markers[].intercept` | number | Yes | Fitted intercept in the marker’s units. |
| `markers[].slope` | number | Yes | Fitted change in the marker per year. |
| `markers[].residual_sd` | number | Yes | Residual standard deviation in the marker’s units. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | KdmResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.kdm_years` | number | Yes | Klemera–Doubal age estimate in years. |
| `result.difference_years` | number | Yes | Estimated age minus chronological age in years. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/kdm \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "age_variance_years2": 4,
  "markers": [
    {
      "observation": 60,
      "intercept": 0,
      "slope": 1,
      "residual_sd": 2
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_variance_years2': 4,
 'age_years': 50,
 'markers': [{'intercept': 0,
              'observation': 60,
              'residual_sd': 2,
              'slope': 1}]}
print(calculate("kdm", **inputs))
```

```json
{
  "calculator": "kdm",
  "method": "klemera-doubal",
  "method_version": "1.0.0",
  "result": {
    "kdm_years": 55.0,
    "difference_years": 5.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "klemera-2006"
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

## phenoage

`POST /v2/calculate/phenoage` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**phenoage-090165** · Revision 1.0.0 · 20 ≤ age < 85 years

**Calculation**

Evidence type `published_equation`

141.50225 + (xb + ln(0.00553 × 1.51714 / 0.0076927)) / 0.090165

Blood chemistry estimate, distinct from DNA methylation. CRP in mg/dL. The difference is arithmetic, not a residual.



Sources include [liu-2018](../references.md#liu-2018), [phenoage-coefficients](../references.md#phenoage-coefficients).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `20`, < `85` |
| `albumin_g_l` | number | Yes | Serum albumin in g/L. ≤ `10000000.0`, > `0` |
| `creatinine_umol_l` | number | Yes | Serum creatinine in µmol/L. ≤ `10000000.0`, > `0` |
| `glucose_mmol_l` | number | Yes | Blood glucose in mmol/L. ≤ `10000000.0`, > `0` |
| `crp_mg_dl` | number | Yes | C-reactive protein in mg/dL, not mg/L. ≤ `10000000.0`, > `0` |
| `lymphocytes_percent` | number | Yes | Lymphocytes as a percentage of white blood cells. ≥ `0`, ≤ `100` |
| `mcv_fl` | number | Yes | Mean corpuscular volume in fL. ≤ `10000000.0`, > `0` |
| `rdw_percent` | number | Yes | Red cell distribution width in percent. ≥ `0`, ≤ `100` |
| `alkaline_phosphatase_u_l` | number | Yes | Alkaline phosphatase activity in U/L. ≤ `10000000.0`, > `0` |
| `wbc_10e9_l` | number | Yes | White blood cell count in 10⁹/L. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | PhenoageResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.phenoage_years` | number | Yes | Blood chemistry phenotypic age estimate in years. |
| `result.difference_years` | number | Yes | Estimated age minus chronological age in years. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/phenoage \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "albumin_g_l": 43,
  "creatinine_umol_l": 80,
  "glucose_mmol_l": 5,
  "crp_mg_dl": 0.1,
  "lymphocytes_percent": 30,
  "mcv_fl": 90,
  "rdw_percent": 13,
  "alkaline_phosphatase_u_l": 70,
  "wbc_10e9_l": 6
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'albumin_g_l': 43,
 'alkaline_phosphatase_u_l': 70,
 'creatinine_umol_l': 80,
 'crp_mg_dl': 0.1,
 'glucose_mmol_l': 5,
 'lymphocytes_percent': 30,
 'mcv_fl': 90,
 'rdw_percent': 13,
 'wbc_10e9_l': 6}
print(calculate("phenoage", **inputs))
```

```json
{
  "calculator": "phenoage",
  "method": "phenoage-090165",
  "method_version": "1.0.0",
  "result": {
    "phenoage_years": 42.63435618259908,
    "difference_years": -7.365643817400922
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "liu-2018",
      "phenoage-coefficients"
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
