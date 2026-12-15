# Chemistry calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[anion-gap](#anion-gap) · [apolipoprotein-ratio](#apolipoprotein-ratio) · [apri](#apri) · [fib-4](#fib-4) · [glucose-management-indicator](#glucose-management-indicator) · [iron-panel](#iron-panel) · [protein-panel](#protein-panel) · [red-cell-indices](#red-cell-indices) · [serum-osmolality](#serum-osmolality) · [white-cell-differential](#white-cell-differential)

## anion-gap

`POST /v2/calculate/anion-gap` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**sodium-only** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Na − (Cl + HCO₃), in mmol/L.

Same serum draw, excludes potassium. No albumin correction or interpretation.



Sources include [merck-anion](../references.md#merck-anion).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `sodium_mmol_l` | number | Yes | Serum sodium in mmol/L. ≤ `10000000.0`, > `0` |
| `chloride_mmol_l` | number | Yes | Serum chloride in mmol/L. ≤ `10000000.0`, > `0` |
| `bicarbonate_mmol_l` | number | Yes | Serum bicarbonate in mmol/L. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | AnionGapResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.gap_mmol_l` | number | Yes | Anion gap in mmol/L. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/anion-gap \
  -H 'Content-Type: application/json' \
  -d '{
  "sodium_mmol_l": 140,
  "chloride_mmol_l": 105,
  "bicarbonate_mmol_l": 24
}'
```

```python
from biomathkit import calculate

inputs = {'bicarbonate_mmol_l': 24,
 'chloride_mmol_l': 105,
 'sodium_mmol_l': 140}
print(calculate("anion-gap", **inputs))
```

```json
{
  "calculator": "anion-gap",
  "method": "sodium-only",
  "method_version": "1.0.0",
  "result": {
    "gap_mmol_l": 11.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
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

## apolipoprotein-ratio

`POST /v2/calculate/apolipoprotein-ratio` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**apo-b-a1** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Apolipoprotein B divided by apolipoprotein A1 in the same mass units.

Descriptive ratio only. No risk threshold or probability.



Sources include [interheart](../references.md#interheart).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `apob_g_l` | number | Yes | Apolipoprotein B in g/L. ≥ `0`, ≤ `10000000.0` |
| `apoa1_g_l` | number | Yes | Apolipoprotein A1 in g/L. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ApolipoproteinRatioResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/apolipoprotein-ratio \
  -H 'Content-Type: application/json' \
  -d '{
  "apob_g_l": 0.75,
  "apoa1_g_l": 1.5
}'
```

```python
from biomathkit import calculate

inputs = {'apoa1_g_l': 1.5, 'apob_g_l': 0.75}
print(calculate("apolipoprotein-ratio", **inputs))
```

```json
{
  "calculator": "apolipoprotein-ratio",
  "method": "apo-b-a1",
  "method_version": "1.0.0",
  "result": {
    "ratio": 0.5
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "interheart"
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

## apri

`POST /v2/calculate/apri` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**ast-platelet-ratio** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

100 × (AST / local AST upper limit) / platelets.

Adults with chronic HCV. Use the reporting laboratory's AST upper limit. No fibrosis classification.



Sources include [uw-fibrosis](../references.md#uw-fibrosis).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `population` | `"chronic_hcv"` | Yes | Broadest applicable population group. |
| `ast_u_l` | number | Yes | Aspartate aminotransferase activity in U/L. ≤ `10000000.0`, > `0` |
| `ast_uln_u_l` | number | Yes | Upper reference limit for AST supplied by this laboratory in U/L. ≤ `10000000.0`, > `0` |
| `platelets_10e9_l` | number | Yes | Platelet count in billions per liter. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ApriResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/apri \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "ast_u_l": 40,
  "ast_uln_u_l": 40,
  "platelets_10e9_l": 200,
  "population": "chronic_hcv"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'ast_u_l': 40,
 'ast_uln_u_l': 40,
 'platelets_10e9_l': 200,
 'population': 'chronic_hcv'}
print(calculate("apri", **inputs))
```

```json
{
  "calculator": "apri",
  "method": "ast-platelet-ratio",
  "method_version": "1.0.0",
  "result": {
    "score": 0.5
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "uw-fibrosis"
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

## fib-4

`POST /v2/calculate/fib-4` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**fibrosis-4** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_score`

Age × AST / (platelets × √ALT).

Stable adults with chronic HCV or MASLD. Less reliable below 35 and above 65. No fibrosis stage or clinical cutoffs.



Sources include [uw-fibrosis](../references.md#uw-fibrosis), [aasld-fib4](../references.md#aasld-fib4).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `ast_u_l` | number | Yes | Aspartate aminotransferase activity in U/L. ≤ `10000000.0`, > `0` |
| `platelets_10e9_l` | number | Yes | Platelet count in billions per liter. ≤ `10000000.0`, > `0` |
| `population` | `chronic_hcv`, `masld` | Yes | Broadest applicable population group. |
| `acute_illness` | `false` | Yes | Must be false for a stable outpatient estimate. |
| `alt_u_l` | number | Yes | Alanine aminotransferase activity in U/L. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | Fib4Result | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.score` | number | Yes | Unrounded score in the specified method. |
| `result.age_caution` | boolean | Yes | True below age 35 or above 65. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/fib-4 \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "ast_u_l": 30,
  "alt_u_l": 25,
  "platelets_10e9_l": 200,
  "population": "masld",
  "acute_illness": false
}'
```

```python
from biomathkit import calculate

inputs = {'acute_illness': False,
 'age_years': 50,
 'alt_u_l': 25,
 'ast_u_l': 30,
 'platelets_10e9_l': 200,
 'population': 'masld'}
print(calculate("fib-4", **inputs))
```

```json
{
  "calculator": "fib-4",
  "method": "fibrosis-4",
  "method_version": "1.0.0",
  "result": {
    "score": 1.5,
    "age_caution": false
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_score",
    "references": [
      "uw-fibrosis",
      "aasld-fib4"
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

## glucose-management-indicator

`POST /v2/calculate/glucose-management-indicator` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**bergenstal-2018** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

GMI (%) = 3.31 + 0.02392 × mean sensor glucose (mg/dL).

Adults using CGM. Require at least 70% coverage and a 14–90 day reporting window. GMI can differ substantially from laboratory HbA1c.



Sources include [gmi-2018](../references.md#gmi-2018), [gmi-consensus](../references.md#gmi-consensus), [cgm-consensus](../references.md#cgm-consensus).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `mean_sensor_mg_dl` | number | Yes | Mean sensor glucose over this period in mg/dL. ≤ `10000000.0`, > `0` |
| `coverage_percent` | number | Yes | Percentage of the reporting period with observed sensor measurements. ≥ `70`, ≤ `100` |
| `window_days` | integer | Yes | Number of days in the CGM reporting period. ≥ `14`, ≤ `90` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | GlucoseManagementIndicatorResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.gmi_percent` | number | Yes | CGM-derived indicator in percent, distinct from measured HbA1c. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/glucose-management-indicator \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 40,
  "mean_sensor_mg_dl": 150,
  "coverage_percent": 90,
  "window_days": 14
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 40,
 'coverage_percent': 90,
 'mean_sensor_mg_dl': 150,
 'window_days': 14}
print(calculate("glucose-management-indicator", **inputs))
```

```json
{
  "calculator": "glucose-management-indicator",
  "method": "bergenstal-2018",
  "method_version": "1.0.0",
  "result": {
    "gmi_percent": 6.898
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "gmi-2018",
      "gmi-consensus",
      "cgm-consensus"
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

## iron-panel

`POST /v2/calculate/iron-panel` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**transferrin-saturation** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

TIBC = serum iron + UIBC. Transferrin saturation (%) = 100 × iron / TIBC.

Supply serum iron and exactly one binding capacity from the same draw in µg/dL. Do not substitute ferritin.



Sources include [cdc-iron](../references.md#cdc-iron).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `iron_ug_dl` | number | Yes | Serum iron in µg/dL. ≥ `0`, ≤ `10000000.0` |
| `uibc_ug_dl` | number or null | No | Unsaturated iron binding capacity in µg/dL. ≥ `0`, ≤ `10000000.0`, default `null` |
| `tibc_ug_dl` | number or null | No | Total iron binding capacity in µg/dL. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | IronPanelResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.tibc_ug_dl` | number | Yes | Total iron binding capacity in µg/dL. |
| `result.saturation_percent` | number | Yes | Transferrin saturation in percent. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/iron-panel \
  -H 'Content-Type: application/json' \
  -d '{
  "iron_ug_dl": 80,
  "uibc_ug_dl": 240
}'
```

```python
from biomathkit import calculate

inputs = {'iron_ug_dl': 80, 'uibc_ug_dl': 240}
print(calculate("iron-panel", **inputs))
```

```json
{
  "calculator": "iron-panel",
  "method": "transferrin-saturation",
  "method_version": "1.0.0",
  "result": {
    "tibc_ug_dl": 320.0,
    "saturation_percent": 25.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "cdc-iron"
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

## protein-panel

`POST /v2/calculate/protein-panel` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**albumin-globulin** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Calculated globulin = total protein − albumin. A/G = albumin / globulin.

Same serum specimen. Calculated globulin includes multiple protein fractions.



Sources include [proteins](../references.md#proteins).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `albumin_g_l` | number | Yes | Serum albumin in g/L. ≤ `10000000.0`, > `0` |
| `total_protein_g_l` | number | Yes | Serum total protein in g/L. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ProteinPanelResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.globulin_g_l` | number | Yes | Calculated serum globulin in g/L. |
| `result.albumin_globulin_ratio` | number | Yes | Serum albumin divided by calculated globulin. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/protein-panel \
  -H 'Content-Type: application/json' \
  -d '{
  "total_protein_g_l": 70,
  "albumin_g_l": 42
}'
```

```python
from biomathkit import calculate

inputs = {'albumin_g_l': 42, 'total_protein_g_l': 70}
print(calculate("protein-panel", **inputs))
```

```json
{
  "calculator": "protein-panel",
  "method": "albumin-globulin",
  "method_version": "1.0.0",
  "result": {
    "globulin_g_l": 28.0,
    "albumin_globulin_ratio": 1.5
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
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

## red-cell-indices

`POST /v2/calculate/red-cell-indices` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**wintrobe-indices** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

MCV = 10 Hct / RBC, MCH = 10 Hb / RBC, MCHC = 100 Hb / Hct.

Use hematocrit in percent, hemoglobin in g/dL and RBC in trillions per liter. Computed and instrument values can differ.



Sources include [cbc-indices](../references.md#cbc-indices).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `rbc_10e12_l` | number | Yes | Red blood cells in trillions per liter. ≤ `10000000.0`, > `0` |
| `hemoglobin_g_dl` | number | Yes | Hemoglobin in g/dL. ≤ `10000000.0`, > `0` |
| `hematocrit_percent` | number | Yes | Hematocrit in percent. ≤ `100`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | RedCellIndicesResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.mcv_fl` | number | Yes | Mean corpuscular volume in fL. |
| `result.mch_pg` | number | Yes | Mean corpuscular hemoglobin in pg. |
| `result.mchc_g_dl` | number | Yes | Mean corpuscular hemoglobin concentration in g/dL. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/red-cell-indices \
  -H 'Content-Type: application/json' \
  -d '{
  "hemoglobin_g_dl": 15,
  "hematocrit_percent": 45,
  "rbc_10e12_l": 5
}'
```

```python
from biomathkit import calculate

inputs = {'hematocrit_percent': 45,
 'hemoglobin_g_dl': 15,
 'rbc_10e12_l': 5}
print(calculate("red-cell-indices", **inputs))
```

```json
{
  "calculator": "red-cell-indices",
  "method": "wintrobe-indices",
  "method_version": "1.0.0",
  "result": {
    "mcv_fl": 90.0,
    "mch_pg": 30.0,
    "mchc_g_dl": 33.333333333333336
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "cbc-indices"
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

## serum-osmolality

`POST /v2/calculate/serum-osmolality` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**ucsf-osmolality** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `published_equation`

2 Na + glucose/18 + BUN/2.8 + ethanol/4.6. Gap = measured − calculated.

Explicit ethanol required. Zero denotes confirmed absence. Same draw. Formula-specific estimate in mOsm/kg.



Sources include [ucsf-osm](../references.md#ucsf-osm).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `sodium_mmol_l` | number | Yes | Serum sodium in mmol/L. ≤ `10000000.0`, > `0` |
| `glucose_mg_dl` | number | Yes | Glucose in mg/dL. ≥ `0`, ≤ `10000000.0` |
| `bun_mg_dl` | number | Yes | Blood urea nitrogen in mg/dL, expressed as nitrogen. ≥ `0`, ≤ `10000000.0` |
| `ethanol_mg_dl` | number | Yes | Serum ethanol in mg/dL. Zero only if confirmed. ≥ `0`, ≤ `10000000.0` |
| `measured_mosm_kg` | number or null | No | Measured serum osmolality in mOsm/kg. ≤ `10000000.0`, > `0`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SerumOsmolalityResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.calculated_mosm_kg` | number | Yes | Estimated serum osmolality in mOsm/kg. |
| `result.gap_mosm_kg` | number or null | Yes | Measured minus calculated osmolality in mOsm/kg. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/serum-osmolality \
  -H 'Content-Type: application/json' \
  -d '{
  "sodium_mmol_l": 140,
  "glucose_mg_dl": 90,
  "bun_mg_dl": 14,
  "ethanol_mg_dl": 0,
  "measured_mosm_kg": 293
}'
```

```python
from biomathkit import calculate

inputs = {'bun_mg_dl': 14,
 'ethanol_mg_dl': 0,
 'glucose_mg_dl': 90,
 'measured_mosm_kg': 293,
 'sodium_mmol_l': 140}
print(calculate("serum-osmolality", **inputs))
```

```json
{
  "calculator": "serum-osmolality",
  "method": "ucsf-osmolality",
  "method_version": "1.0.0",
  "result": {
    "calculated_mosm_kg": 290.0,
    "gap_mosm_kg": 3.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "ucsf-osm"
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

## white-cell-differential

`POST /v2/calculate/white-cell-differential` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**absolute-differential** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Absolute count = WBC × percent / 100. NLR = neutrophils / lymphocytes where available.

Use disjoint cell classes. No added bands in NLR. Absent percentages stay absent. No disease cutoffs.



Sources include [differential](../references.md#differential), [nlr](../references.md#nlr).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `wbc_10e9_l` | number | Yes | White blood cell count in 10⁹/L. ≤ `10000000.0`, > `0` |
| `percentages` | map of number | Yes | Disjoint cell classes and reported percentages. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WhiteCellDifferentialResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.absolute_10e9_l` | map of number | Yes | Absolute counts in billions per liter for reported cell classes. |
| `result.nlr` | number or null | Yes | Neutrophil-to-lymphocyte ratio when calculable. |
| `result.reported_percent` | number | Yes | Sum of supplied differential percentages. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/white-cell-differential \
  -H 'Content-Type: application/json' \
  -d '{
  "wbc_10e9_l": 6,
  "percentages": {
    "neutrophils": 60,
    "lymphocytes": 30
  }
}'
```

```python
from biomathkit import calculate

inputs = {'percentages': {'lymphocytes': 30, 'neutrophils': 60},
 'wbc_10e9_l': 6}
print(calculate("white-cell-differential", **inputs))
```

```json
{
  "calculator": "white-cell-differential",
  "method": "absolute-differential",
  "method_version": "1.0.0",
  "result": {
    "absolute_10e9_l": {
      "neutrophils": 3.6,
      "lymphocytes": 1.8
    },
    "nlr": 2.0,
    "reported_percent": 90.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "differential",
      "nlr"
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
