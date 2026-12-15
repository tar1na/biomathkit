# Trends calculations

BioMathKit 3.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[measurement-trend](#measurement-trend) · [reference-change](#reference-change)

## measurement-trend

`POST /v2/calculate/measurement-trend` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**dated-observations** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Endpoint change, daily, monthly and yearly rates, least squares and Theil–Sen daily slopes, sample CV, raw MAD and trailing summaries.

Confirm same analyte, units, specimen and comparable assays. One point per day. Use ratio scales for relative changes and CV. Nulls invalidate affected windows. No clinical significance inferred.



Sources include [sample-cv](../references.md#sample-cv), [linregress](../references.md#linregress), [theil-sen](../references.md#theil-sen), [mad](../references.md#mad), [lab-limits](../references.md#lab-limits).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `analyte` | string | Yes | Quantity shared by all observations. |
| `unit` | string | Yes | Unit of the accompanying measurement. |
| `comparable` | `true` | Yes | Confirm matching specimen, assay, unit and measurement conventions. |
| `observations` | array of Point | Yes | Ordered observations. Preserve nulls and original qualifiers. min items `2`, max items `256` |
| `observations[].day` | string | Yes | ISO calendar date, YYYY-MM-DD. pattern `^\d{4}-\d{2}-\d{2}$` |
| `observations[].value` | number or null | Yes | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0` |
| `window` | integer | No | Trailing number of records including missing values. ≥ `2`, ≤ `256`, default `2` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MeasurementTrendResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.analyte` | string | Yes | Substance whose conversion factor to use. |
| `result.unit` | string | Yes | Unit of the accompanying measurement. |
| `result.change` | number | Yes | Last minus first in the original unit. |
| `result.relative_percent` | number or null | Yes | Relative change from a nonzero baseline in percent. |
| `result.percentage_points` | number or null | Yes | Difference in points for measurements in percent only. |
| `result.elapsed_days` | integer | Yes | Calendar days between endpoints. |
| `result.per_day` | number | Yes | Endpoint change divided by elapsed calendar days. |
| `result.per_month` | number | Yes | Daily rate multiplied by 365.2425/12. |
| `result.per_year` | number | Yes | Daily rate multiplied by 365.2425. |
| `result.ols_per_day` | number | Yes | Ordinary least squares slope in measurement units per day. |
| `result.theil_sen_per_day` | number | Yes | Median of pairwise slopes per day. |
| `result.cv_percent` | number or null | Yes | Population standard deviation divided by the mean times 100. |
| `result.mad` | number | Yes | Median absolute deviation from the median, unscaled. |
| `result.rolling` | array of Window | Yes | Trailing windows. Incomplete windows have null summaries. |
| `result.rolling[].day` | string | Yes | ISO calendar date, YYYY-MM-DD. |
| `result.rolling[].mean` | number or null | Yes | Arithmetic mean for a complete window. |
| `result.rolling[].median` | number or null | Yes | Median of a complete trailing window. |
| `result.observed_count` | integer | Yes | Number of numeric observations. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/measurement-trend \
  -H 'Content-Type: application/json' \
  -d '{
  "analyte": "hematocrit",
  "unit": "%",
  "comparable": true,
  "observations": [
    {
      "day": "2025-01-01",
      "value": 40
    },
    {
      "day": "2025-02-01",
      "value": 42
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'analyte': 'hematocrit',
 'comparable': True,
 'observations': [{'day': '2025-01-01', 'value': 40},
                  {'day': '2025-02-01', 'value': 42}],
 'unit': '%'}
print(calculate("measurement-trend", **inputs))
```

```json
{
  "calculator": "measurement-trend",
  "method": "dated-observations",
  "method_version": "1.0.0",
  "result": {
    "analyte": "hematocrit",
    "unit": "%",
    "change": 2.0,
    "relative_percent": 5.0,
    "percentage_points": 2.0,
    "elapsed_days": 31,
    "per_day": 0.06451612903225806,
    "per_month": 1.9636693548387096,
    "per_year": 23.564032258064515,
    "ols_per_day": 0.06451612903225806,
    "theil_sen_per_day": 0.06451612903225806,
    "cv_percent": 3.4493013716416954,
    "mad": 1.0,
    "rolling": [
      {
        "day": "2025-02-01",
        "mean": 41.0,
        "median": 41.0
      }
    ],
    "observed_count": 2
  },
  "warnings": [
    "Confirm same analyte, units, specimen and comparable assays. One point per day. Use ratio scales for relative changes and CV. Nulls invalidate affected windows. No clinical significance inferred."
  ],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "sample-cv",
      "linregress",
      "theil-sen",
      "mad",
      "lab-limits"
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

## reference-change

`POST /v2/calculate/reference-change` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**symmetric-rcv-95** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Two-sided 95% RCV (%) = 1.96 × √2 × hypot(CVa, CVi). Compare absolute relative change with the threshold.

Two single, independent, comparable measurements with stable analytical variation and symmetric normally distributed variation. Caller must verify coefficients and suitability. No inference of disease.



Sources include [variation](../references.md#variation).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `analyte` | string | Yes | Quantity shared by both measurements. |
| `unit` | string | Yes | Unit of the accompanying measurement. |
| `baseline` | number | Yes | Earlier point measurement in the specified unit. ≤ `10000000.0`, > `0` |
| `follow_up` | number | Yes | Later measurement in the same unit. ≥ `0`, ≤ `10000000.0` |
| `analytical_cv_percent` | number | Yes | Analytical coefficient of variation in percent for the assay. ≤ `10000000.0`, > `0` |
| `biological_cv_percent` | number | Yes | Within-person biological CV in percent. ≤ `10000000.0`, > `0` |
| `analytical_source` | string | Yes | Source of the laboratory precision estimate. |
| `biological_source` | string | Yes | Publication or other evidence for the biological CV. |
| `comparable` | `true` | Yes | Confirm matching specimen, assay, unit and measurement conventions. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | ReferenceChangeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.rcv_percent` | number | Yes | Symmetric reference change value in percent. |
| `result.relative_percent` | number | Yes | Relative change from a nonzero baseline in percent. |
| `result.exceeds` | boolean | Yes | Absolute relative change exceeds the symmetric RCV. |
| `result.assumptions` | Variation | Yes | Caller-provided measurements, coefficients and provenance. |
| `result.assumptions.analyte` | string | Yes | Quantity shared by both measurements. |
| `result.assumptions.unit` | string | Yes | Unit of the accompanying measurement. |
| `result.assumptions.baseline` | number | Yes | Earlier point measurement in the specified unit. ≤ `10000000.0`, > `0` |
| `result.assumptions.follow_up` | number | Yes | Later measurement in the same unit. ≥ `0`, ≤ `10000000.0` |
| `result.assumptions.analytical_cv_percent` | number | Yes | Analytical coefficient of variation in percent for the assay. ≤ `10000000.0`, > `0` |
| `result.assumptions.biological_cv_percent` | number | Yes | Within-person biological CV in percent. ≤ `10000000.0`, > `0` |
| `result.assumptions.analytical_source` | string | Yes | Source of the laboratory precision estimate. |
| `result.assumptions.biological_source` | string | Yes | Publication or other evidence for the biological CV. |
| `result.assumptions.comparable` | `true` | Yes | Confirm matching specimen, assay, unit and measurement conventions. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/reference-change \
  -H 'Content-Type: application/json' \
  -d '{
  "analyte": "synthetic",
  "unit": "mg/L",
  "baseline": 50,
  "follow_up": 60,
  "analytical_cv_percent": 3,
  "biological_cv_percent": 4,
  "analytical_source": "Synthetic QC",
  "biological_source": "Synthetic study",
  "comparable": true
}'
```

```python
from biomathkit import calculate

inputs = {'analyte': 'synthetic',
 'analytical_cv_percent': 3,
 'analytical_source': 'Synthetic QC',
 'baseline': 50,
 'biological_cv_percent': 4,
 'biological_source': 'Synthetic study',
 'comparable': True,
 'follow_up': 60,
 'unit': 'mg/L'}
print(calculate("reference-change", **inputs))
```

```json
{
  "calculator": "reference-change",
  "method": "symmetric-rcv-95",
  "method_version": "1.0.0",
  "result": {
    "rcv_percent": 13.85929291125633,
    "relative_percent": 20.0,
    "exceeds": true,
    "assumptions": {
      "analyte": "synthetic",
      "unit": "mg/L",
      "baseline": 50.0,
      "follow_up": 60.0,
      "analytical_cv_percent": 3.0,
      "biological_cv_percent": 4.0,
      "analytical_source": "Synthetic QC",
      "biological_source": "Synthetic study",
      "comparable": true
    }
  },
  "warnings": [
    "Two single, independent, comparable measurements with stable analytical variation and symmetric normally distributed variation. Caller must verify coefficients and suitability. No inference of disease."
  ],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "variation"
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
