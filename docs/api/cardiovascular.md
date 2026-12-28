# Cardiovascular calculations

BioMathKit 3.1.0 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[ankle-brachial-index](#ankle-brachial-index) · [aortic-valve-area](#aortic-valve-area) · [blood-pressure](#blood-pressure) · [framingham-cvd](#framingham-cvd) · [framingham-heart-age](#framingham-heart-age) · [heart-rate-variability](#heart-rate-variability) · [qtc](#qtc) · [six-minute-walk](#six-minute-walk) · [target-heart-rate](#target-heart-rate)

## ankle-brachial-index

`POST /v2/calculate/ankle-brachial-index` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**aha-abi** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Higher ankle systolic pressure / higher brachial systolic pressure.

Calculate each leg separately. Requires compressible arteries.



Sources include [abi-2012](../references.md#abi-2012).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `left_arm_mmhg` | number | Yes | Left arm brachial systolic pressure in mmHg. ≤ `10000000.0`, > `0` |
| `right_arm_mmhg` | number | Yes | Right arm brachial systolic pressure in mmHg. ≤ `10000000.0`, > `0` |
| `dorsalis_pedis_mmhg` | number | Yes | Dorsalis pedis systolic pressure for this leg in mmHg. ≤ `10000000.0`, > `0` |
| `posterior_tibial_mmhg` | number | Yes | Posterior tibial systolic pressure for the same leg in mmHg. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | AnkleBrachialIndexResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.ratio` | number | Yes | Ankle-to-brachial pressure ratio. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/ankle-brachial-index \
  -H 'Content-Type: application/json' \
  -d '{
  "left_arm_mmhg": 110,
  "right_arm_mmhg": 120,
  "dorsalis_pedis_mmhg": 108,
  "posterior_tibial_mmhg": 100
}'
```

```python
from biomathkit import calculate

inputs = {'dorsalis_pedis_mmhg': 108,
 'left_arm_mmhg': 110,
 'posterior_tibial_mmhg': 100,
 'right_arm_mmhg': 120}
print(calculate("ankle-brachial-index", **inputs))
```

```json
{
  "calculator": "ankle-brachial-index",
  "method": "aha-abi",
  "method_version": "1.0.0",
  "result": {
    "ratio": 0.9
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "abi-2012"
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

## aortic-valve-area

`POST /v2/calculate/aortic-valve-area` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**continuity** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

π × (LVOT diameter / 2)² × LVOT VTI / aortic VTI

Assumes a circular LVOT and valid Doppler measurements.



Sources include [ase-2017](../references.md#ase-2017).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `lvot_diameter_cm` | number | Yes | Left ventricular outflow tract diameter in cm. ≤ `10000000.0`, > `0` |
| `lvot_vti_cm` | number | Yes | Outflow tract velocity-time integral in cm. ≤ `10000000.0`, > `0` |
| `aortic_vti_cm` | number | Yes | Aortic valve velocity-time integral in cm. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | AorticValveAreaResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.area_cm2` | number | Yes | Estimated valve area in square centimetres. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/aortic-valve-area \
  -H 'Content-Type: application/json' \
  -d '{
  "lvot_diameter_cm": 2,
  "lvot_vti_cm": 20,
  "aortic_vti_cm": 40
}'
```

```python
from biomathkit import calculate

inputs = {'aortic_vti_cm': 40, 'lvot_diameter_cm': 2, 'lvot_vti_cm': 20}
print(calculate("aortic-valve-area", **inputs))
```

```json
{
  "calculator": "aortic-valve-area",
  "method": "continuity",
  "method_version": "1.0.0",
  "result": {
    "area_cm2": 1.5707963267948966
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "ase-2017"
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

## blood-pressure

`POST /v2/calculate/blood-pressure` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**bp-category** · Revision 1.0.0 · 1 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Classify by the higher systolic or diastolic band. Before 13 use AAP Tables 3–5.

Single reading only. Ages 1–12 require a local aap.json, sex and a published height percentile column.

Systolic pressure must exceed diastolic. Supply sex and a height percentile column only for ages 1 through 12.

Sources include [aap-2017](../references.md#aap-2017), [aha-2025](../references.md#aha-2025).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `1`, < `125` |
| `systolic_mmhg` | integer | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `350`, > `0` |
| `diastolic_mmhg` | integer | Yes | Diastolic pressure in mmHg. ≤ `250`, > `0` |
| `sex` | `female`, `male` or null | No | Published table sex for ages 1 through 12. Omit from age 13. default `null` |
| `height_percentile` | `5`, `10`, `25`, `50`, `75`, `90`, `95` or null | No | Published height percentile column for age and sex. Required only before age 13. default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BloodPressureResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.category` | string | Yes | Classification in the cited method’s population. |
| `result.guideline` | string | Yes | Identifier of the classification guideline used. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/blood-pressure \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 1,
  "sex": "female",
  "height_percentile": 50,
  "systolic_mmhg": 103,
  "diastolic_mmhg": 58
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 1,
 'diastolic_mmhg': 58,
 'height_percentile': 50,
 'sex': 'female',
 'systolic_mmhg': 103}
print(calculate("blood-pressure", **inputs))
```

```json
{
  "calculator": "blood-pressure",
  "method": "bp-category",
  "method_version": "1.0.0",
  "result": {
    "category": "stage_1",
    "guideline": "aap-2017"
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "aap-2017",
      "aha-2025"
    ],
    "datasets": {
      "aap.json": "8b094b825b61d8792afd3f5c46a33168147ec5c54fe52e090ab137932de7befc"
    }
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## framingham-cvd

`POST /v2/calculate/framingham-cvd` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**general-cvd-2008** · Revision 1.0.0 · 30 ≤ age < 75 years

**Calculation**

Evidence type `published_equation`

10-year risk = 1 − S₀ ^ exp(βX − mean), lipid-based sex-specific coefficients.

Primary prevention in the original age band. General CVD outcome, calibration varies by population.

Requires prior_cvd=false. HDL cannot exceed total cholesterol.

Sources include [framingham-2008](../references.md#framingham-2008).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `30`, ≤ `74` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `systolic_mmhg` | number | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `10000000.0`, > `0` |
| `total_cholesterol_mg_dl` | number | Yes | Total cholesterol in mg/dL. ≤ `10000000.0`, > `0` |
| `hdl_mg_dl` | number | Yes | HDL cholesterol concentration in mg/dL. ≤ `10000000.0`, > `0` |
| `bp_treatment` | boolean | Yes | Whether blood pressure is treated. |
| `smoker` | boolean | Yes | Current cigarette smoking status. |
| `diabetes` | boolean | Yes | Whether diabetes is present. |
| `prior_cvd` | boolean | Yes | Prior cardiovascular disease excludes use of this first-event equation. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FraminghamCvdResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.ten_year_percent` | number | Yes | Estimated probability of a first general cardiovascular event over ten years, in percent. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/framingham-cvd \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "sex": "male",
  "systolic_mmhg": 120,
  "total_cholesterol_mg_dl": 200,
  "hdl_mg_dl": 50,
  "bp_treatment": false,
  "smoker": false,
  "diabetes": false,
  "prior_cvd": false
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'bp_treatment': False,
 'diabetes': False,
 'hdl_mg_dl': 50,
 'prior_cvd': False,
 'sex': 'male',
 'smoker': False,
 'systolic_mmhg': 120,
 'total_cholesterol_mg_dl': 200}
print(calculate("framingham-cvd", **inputs))
```

```json
{
  "calculator": "framingham-cvd",
  "method": "general-cvd-2008",
  "method_version": "1.0.0",
  "result": {
    "ten_year_percent": 7.236996133462398
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "framingham-2008"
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

## framingham-heart-age

`POST /v2/calculate/framingham-heart-age` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**framingham-risk-age-2008** · Revision 1.0.0 · 30 ≤ age < 75 years

**Calculation**

Evidence type `published_equation`

Match the continuous ten-year general CVD risk to a same-sex reference with untreated SBP 125 mmHg, total cholesterol 180 and HDL 45 mg/dL, no smoking or diabetes.

Risk communication for ages 30–74 without prior CVD. Report with absolute risk. Calibration varies by population. No physiological age or treatment inference.

Requires prior_cvd=false. HDL cannot exceed total cholesterol. Report the ten-year risk with the age or its bound.

Sources include [framingham-2008](../references.md#framingham-2008), [framingham-tables](../references.md#framingham-tables), [marma-2009](../references.md#marma-2009), [framingham-calibration](../references.md#framingham-calibration), [heart-age-review](../references.md#heart-age-review).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `30`, ≤ `74` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `systolic_mmhg` | number | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `10000000.0`, > `0` |
| `total_cholesterol_mg_dl` | number | Yes | Total cholesterol in mg/dL. ≤ `10000000.0`, > `0` |
| `hdl_mg_dl` | number | Yes | HDL cholesterol concentration in mg/dL. ≤ `10000000.0`, > `0` |
| `bp_treatment` | boolean | Yes | Whether blood pressure is treated. |
| `smoker` | boolean | Yes | Current cigarette smoking status. |
| `diabetes` | boolean | Yes | Whether diabetes is present. |
| `prior_cvd` | boolean | Yes | Prior cardiovascular disease excludes use of this first-event equation. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | FraminghamHeartAgeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.ten_year_percent` | number | Yes | Estimated probability of a first general cardiovascular event over ten years, in percent. |
| `result.heart_age_years` | integer or null | Yes | General cardiovascular risk-equivalent age in whole years. Null outside the reporting bounds. |
| `result.age_band` | `below_30`, `30_to_80`, `above_80` | Yes | Reporting range for the equivalent age. A bounded result must be reported as under 30 or over 80. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/framingham-heart-age \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 45,
  "sex": "male",
  "systolic_mmhg": 110,
  "total_cholesterol_mg_dl": 160,
  "hdl_mg_dl": 58,
  "bp_treatment": false,
  "smoker": false,
  "diabetes": false,
  "prior_cvd": false
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 45,
 'bp_treatment': False,
 'diabetes': False,
 'hdl_mg_dl': 58,
 'prior_cvd': False,
 'sex': 'male',
 'smoker': False,
 'systolic_mmhg': 110,
 'total_cholesterol_mg_dl': 160}
print(calculate("framingham-heart-age", **inputs))
```

```json
{
  "calculator": "framingham-heart-age",
  "method": "framingham-risk-age-2008",
  "method_version": "1.0.0",
  "result": {
    "ten_year_percent": 3.0682330658401393,
    "heart_age_years": 37,
    "age_band": "30_to_80"
  },
  "warnings": [],
  "notes": [
    "Heart age expresses the same ten-year risk in years. It does not measure arterial aging."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "framingham-2008",
      "framingham-tables",
      "marma-2009",
      "framingham-calibration",
      "heart-age-review"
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

## heart-rate-variability

`POST /v2/calculate/heart-rate-variability` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**time-domain** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Sample SD of NN, RMS successive difference, percentage of adjacent differences >50 ms.

Use artifact-corrected normal-to-normal intervals of comparable recording duration.



Sources include [hrv-1996](../references.md#hrv-1996), [pnn50](../references.md#pnn50).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `nn_ms` | array of integer | Yes | Ordered artifact-corrected normal-to-normal beat intervals in milliseconds. each ≤ `10000`, each > `0`, min items `2`, max items `50000` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HeartRateVariabilityResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.rmssd_ms` | number | Yes | Root mean square of successive differences in milliseconds. |
| `result.sdnn_ms` | number | Yes | Sample standard deviation of NN intervals in milliseconds. |
| `result.pnn50_percent` | number | Yes | Percentage of adjacent intervals differing by more than 50 ms. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/heart-rate-variability \
  -H 'Content-Type: application/json' \
  -d '{
  "nn_ms": [
    800,
    850,
    950
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'nn_ms': [800, 850, 950]}
print(calculate("heart-rate-variability", **inputs))
```

```json
{
  "calculator": "heart-rate-variability",
  "method": "time-domain",
  "method_version": "1.0.0",
  "result": {
    "rmssd_ms": 79.05694150420949,
    "sdnn_ms": 76.37626158259734,
    "pnn50_percent": 50.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "hrv-1996",
      "pnn50"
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

## qtc

`POST /v2/calculate/qtc` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**qt-correction** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

QT / √RR, QT / ∛RR, QT + 154(1 − RR), QT + 1.75(HR − 60). QT in ms and RR in seconds internally.

Rate corrections only. No risk interpretation.



Sources include [qtc-comparison](../references.md#qtc-comparison).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `qt_ms` | number | Yes | Measured QT interval in milliseconds. ≤ `10000000.0`, > `0` |
| `rr_ms` | number | Yes | Measured RR interval in milliseconds. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | QtcResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.bazett_ms` | number | Yes | Bazett corrected QT interval in milliseconds. |
| `result.fridericia_ms` | number | Yes | Fridericia corrected QT interval in milliseconds. |
| `result.framingham_ms` | number | Yes | Framingham corrected QT interval in milliseconds. |
| `result.hodges_ms` | number | Yes | Hodges corrected QT interval in milliseconds. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/qtc \
  -H 'Content-Type: application/json' \
  -d '{
  "qt_ms": 410,
  "rr_ms": 1000
}'
```

```python
from biomathkit import calculate

inputs = {'qt_ms': 410, 'rr_ms': 1000}
print(calculate("qtc", **inputs))
```

```json
{
  "calculator": "qtc",
  "method": "qt-correction",
  "method_version": "1.0.0",
  "result": {
    "bazett_ms": 410.0,
    "fridericia_ms": 410.0,
    "framingham_ms": 410.0,
    "hodges_ms": 410.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "qtc-comparison"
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

## six-minute-walk

`POST /v2/calculate/six-minute-walk` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**enright-sherrill** · Revision 1.0.0 · 40 ≤ age < 81 years

**Calculation**

Evidence type `published_equation`

Male 7.57H − 5.02A − 1.76W − 309. Female 2.11H − 2.29W − 5.78A + 667.

Healthy reference sample aged 40–80.



Sources include [enright-1998](../references.md#enright-1998).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | integer | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `40`, ≤ `80` |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `distance_m` | number | Yes | Distance walked in six minutes, in metres. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SixMinuteWalkResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.predicted_m` | number | Yes | Predicted distance in metres. |
| `result.percent_predicted` | number | Yes | Observed distance as a percentage of predicted distance. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/six-minute-walk \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "height_cm": 180,
  "weight_kg": 81,
  "sex": "male",
  "distance_m": 600
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'distance_m': 600,
 'height_cm': 180,
 'sex': 'male',
 'weight_kg': 81}
print(calculate("six-minute-walk", **inputs))
```

```json
{
  "calculator": "six-minute-walk",
  "method": "enright-sherrill",
  "method_version": "1.0.0",
  "result": {
    "predicted_m": 660.0400000000002,
    "percent_predicted": 90.90358160111506
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "enright-1998"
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

## target-heart-rate

`POST /v2/calculate/target-heart-rate` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**heart-rate-intensity** · Revision 1.1.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Maximum = measured or 208 − 0.7 × age. Reserve target = resting + fraction × reserve. Maximum target = fraction × maximum.

Adult estimates. Percent of reserve and percent of maximum are different intensity scales. The caller chooses percentages.

Supply intensity_percent or zones or both. Reserve needs resting_bpm below the maximum. Use increasing non-overlapping zone bounds.

Sources include [tanaka-2001](../references.md#tanaka-2001), [karvonen](../references.md#karvonen), [aspc-exercise](../references.md#aspc-exercise).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `basis` | `reserve`, `maximum` | No | Whether percentages refer to heart rate reserve or maximum rate. default `"reserve"` |
| `resting_bpm` | number or null | No | Resting heart rate in beats/min, required for reserve. ≤ `10000000.0`, > `0`, default `null` |
| `measured_max_bpm` | number or null | No | Measured maximum heart rate in beats/min. Omit for Tanaka prediction. ≤ `10000000.0`, > `0`, default `null` |
| `intensity_percent` | number or null | No | Requested intensity as a percentage of the selected basis. ≥ `0`, ≤ `100`, default `null` |
| `zones` | array of Zone | No | Ordered, non-overlapping intensity ranges. Adjacent boundaries may coincide. max items `20` |
| `zones[].lower_percent` | number | Yes | Lower intensity boundary in percent. ≥ `0`, ≤ `100` |
| `zones[].upper_percent` | number | Yes | Upper intensity boundary in percent. ≥ `0`, ≤ `100` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | TargetHeartRateResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.predicted_max_bpm` | number | Yes | Age-predicted maximum rate in beats/min. |
| `result.maximum_bpm` | number | Yes | Maximum rate used for the calculation in beats/min. |
| `result.maximum_source` | `measured`, `tanaka` | Yes | Whether the maximum was measured or predicted. |
| `result.reserve_bpm` | number or null | Yes | Maximum minus resting rate in beats/min, if supplied. |
| `result.basis` | `reserve`, `maximum` | Yes | Whether percentages refer to heart rate reserve or maximum rate. |
| `result.target_bpm` | number or null | Yes | Target in beats/min for the supplied percentage, otherwise null. |
| `result.zones` | array of ZoneResult | Yes | Ordered, non-overlapping intensity ranges. Adjacent boundaries may coincide. |
| `result.zones[].lower_percent` | number | Yes | Lower intensity boundary in percent. ≥ `0`, ≤ `100` |
| `result.zones[].upper_percent` | number | Yes | Upper intensity boundary in percent. ≥ `0`, ≤ `100` |
| `result.zones[].lower_bpm` | number | Yes | Lower heart rate boundary in beats/min. |
| `result.zones[].upper_bpm` | number | Yes | Upper heart rate boundary in beats/min. |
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

### Predicted maximum and reserve

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/target-heart-rate \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 40,
  "resting_bpm": 60,
  "intensity_percent": 50,
  "zones": [
    {
      "lower_percent": 50,
      "upper_percent": 70
    },
    {
      "lower_percent": 70,
      "upper_percent": 85
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 40,
 'intensity_percent': 50,
 'resting_bpm': 60,
 'zones': [{'lower_percent': 50, 'upper_percent': 70},
           {'lower_percent': 70, 'upper_percent': 85}]}
print(calculate("target-heart-rate", **inputs))
```

```json
{
  "calculator": "target-heart-rate",
  "method": "heart-rate-intensity",
  "method_version": "1.1.0",
  "result": {
    "predicted_max_bpm": 180.0,
    "maximum_bpm": 180.0,
    "maximum_source": "tanaka",
    "reserve_bpm": 120.0,
    "basis": "reserve",
    "target_bpm": 120.0,
    "zones": [
      {
        "lower_percent": 50.0,
        "upper_percent": 70.0,
        "lower_bpm": 120.0,
        "upper_bpm": 144.0
      },
      {
        "lower_percent": 70.0,
        "upper_percent": 85.0,
        "lower_bpm": 144.0,
        "upper_bpm": 162.0
      }
    ]
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "tanaka-2001",
      "karvonen",
      "aspc-exercise"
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

### Measured maximum

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/target-heart-rate \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 35,
  "basis": "maximum",
  "measured_max_bpm": 185,
  "zones": [
    {
      "lower_percent": 55,
      "upper_percent": 75
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 35,
 'basis': 'maximum',
 'measured_max_bpm': 185,
 'zones': [{'lower_percent': 55, 'upper_percent': 75}]}
print(calculate("target-heart-rate", **inputs))
```

```json
{
  "calculator": "target-heart-rate",
  "method": "heart-rate-intensity",
  "method_version": "1.1.0",
  "result": {
    "predicted_max_bpm": 183.5,
    "maximum_bpm": 185.0,
    "maximum_source": "measured",
    "reserve_bpm": null,
    "basis": "maximum",
    "target_bpm": null,
    "zones": [
      {
        "lower_percent": 55.0,
        "upper_percent": 75.0,
        "lower_bpm": 101.75000000000001,
        "upper_bpm": 138.75
      }
    ]
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "tanaka-2001",
      "karvonen",
      "aspc-exercise"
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
