# Lifestyle calculations

BioMathKit 3.0.2 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[caffeine-timing](#caffeine-timing) · [dietary-intake-summary](#dietary-intake-summary) · [glucose-monitoring](#glucose-monitoring) · [physical-activity-adherence](#physical-activity-adherence) · [sleep-regularity-index](#sleep-regularity-index) · [sleep-variability](#sleep-variability)

## caffeine-timing

`POST /v2/calculate/caffeine-timing` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**pre-bed-window** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Sum recorded caffeine from bedtime minus window_hours through bedtime, including both endpoints.

Logged doses during the preceding 24 hours only. No metabolic clearance or sleep effect is estimated.



Sources include [efsa-caffeine](../references.md#efsa-caffeine).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `bedtime` | string | Yes | Bedtime as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `window_hours` | number | Yes | Duration before bedtime in elapsed hours. ≤ `24`, > `0` |
| `doses` | array of Dose | Yes | Timestamped doses in the 24 hours ending at bedtime. min items `1`, max items `100` |
| `doses[].at` | string | Yes | At as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `doses[].mg` | number | Yes | Caffeine in milligrams. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | CaffeineTimingResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.within_window_mg` | number | Yes | Caffeine in the requested interval, in mg. |
| `result.last_dose_hours_before` | number | Yes | Elapsed hours from the latest dose to bedtime. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/caffeine-timing \
  -H 'Content-Type: application/json' \
  -d '{
  "doses": [
    {
      "at": "2026-03-20T09:00:00Z",
      "mg": 90
    },
    {
      "at": "2026-03-20T17:00:00Z",
      "mg": 65
    }
  ],
  "bedtime": "2026-03-20T23:00:00Z",
  "window_hours": 6
}'
```

```python
from biomathkit import calculate

inputs = {'bedtime': '2026-03-20T23:00:00Z',
 'doses': [{'at': '2026-03-20T09:00:00Z', 'mg': 90},
           {'at': '2026-03-20T17:00:00Z', 'mg': 65}],
 'window_hours': 6}
print(calculate("caffeine-timing", **inputs))
```

```json
{
  "calculator": "caffeine-timing",
  "method": "pre-bed-window",
  "method_version": "1.0.0",
  "result": {
    "within_window_mg": 65.0,
    "last_dose_hours_before": 6.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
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

## dietary-intake-summary

`POST /v2/calculate/dietary-intake-summary` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**recorded-days** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Mean and population SD across reported days per nutrient. Include null placeholders for missing days.

One daily total per consecutive local calendar day. Recording variability is not an estimate of physiological requirement.



Sources include [dri-assessment](../references.md#dri-assessment).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `keys` | array of string | Yes | Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients. min items `1`, max items `92` |
| `days` | array of Amounts or null | Yes | Consecutive daily nutrient totals with null for missing days. min items `1`, max items `366` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | DietaryIntakeSummaryResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.calendar_days` | integer | Yes | Days in the diary including gaps. |
| `result.summary` | map of DailyStats | Yes | Statistics by nutrient identifier. |
| `result.summary{}.observed_days` | integer | Yes | Days reporting this nutrient. |
| `result.summary{}.mean` | number or null | Yes | Mean across observed days. |
| `result.summary{}.sd` | number or null | Yes | Population standard deviation for at least two recorded days. |
| `result.summary{}.known_sum` | number or null | Yes | Sum across observed days or null without records. |
| `result.summary{}.quartiles` | array of number or null | Yes | 25th, 50th and 75th percentiles using inclusive linear interpolation, for two or more observations. |
| `result.summary{}.coverage_fraction` | number | Yes | Fraction of the defined observation window with usable data. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/dietary-intake-summary \
  -H 'Content-Type: application/json' \
  -d '{
  "days": [
    {
      "fiber_g": 23
    },
    null,
    {
      "fiber_g": 27
    }
  ],
  "keys": [
    "fiber_g"
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'days': [{'fiber_g': 23}, None, {'fiber_g': 27}],
 'keys': ['fiber_g']}
print(calculate("dietary-intake-summary", **inputs))
```

```json
{
  "calculator": "dietary-intake-summary",
  "method": "recorded-days",
  "method_version": "1.0.0",
  "result": {
    "calendar_days": 3,
    "summary": {
      "fiber_g": {
        "observed_days": 2,
        "mean": 25.0,
        "sd": 2.0,
        "known_sum": 50.0,
        "quartiles": [
          24.0,
          25.0,
          26.0
        ],
        "coverage_fraction": 0.6666666666666666
      }
    }
  },
  "warnings": [
    "Some inputs are missing. Check quality.missing_inputs before using the result."
  ],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "dri-assessment"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": false,
    "missing_inputs": [
      "fiber_g"
    ],
    "estimated_inputs": []
  }
}
```

## glucose-monitoring

`POST /v2/calculate/glucose-monitoring` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**duration-weighted** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Weight each reading by elapsed time to the next reading or exclusive end, capped by max_gap_minutes. Report population SD, CV and percentages of observed time.

Descriptive nonpregnancy bands in mg/dL. The window starts at the first reading. Unobserved time is excluded. No individual treatment targets.



Sources include [cgm-consensus](../references.md#cgm-consensus).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `readings` | array of Reading | Yes | Strictly chronological glucose measurements. min items `2`, max items `20000` |
| `readings[].at` | string | Yes | At as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `readings[].mg_dl` | number | Yes | Sensor glucose in mg/dL. ≤ `2000`, > `0` |
| `end` | string | Yes | End as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `max_gap_minutes` | integer | No | Maximum forward duration assigned to a reading in minutes. ≥ `1`, ≤ `30`, default `5` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | GlucoseMonitoringResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.mean_mg_dl` | number | Yes | Time-weighted mean glucose in mg/dL. |
| `result.sd_mg_dl` | number | Yes | Time-weighted population standard deviation in mg/dL. |
| `result.cv_percent` | number | Yes | Population standard deviation divided by the mean times 100. |
| `result.time_percent` | map of number | Yes | Mutually exclusive glucose ranges as percentages of observed time. |
| `result.observed_minutes` | number | Yes | Elapsed minutes with assigned observations. |
| `result.coverage_fraction` | number | Yes | Fraction of the defined observation window with usable data. |
| `result.window_minutes` | number | Yes | Total elapsed minutes, including gaps. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/glucose-monitoring \
  -H 'Content-Type: application/json' \
  -d '{
  "readings": [
    {
      "at": "2026-03-20T00:00:00Z",
      "mg_dl": 80
    },
    {
      "at": "2026-03-20T00:05:00Z",
      "mg_dl": 120
    }
  ],
  "end": "2026-03-20T00:10:00Z"
}'
```

```python
from biomathkit import calculate

inputs = {'end': '2026-03-20T00:10:00Z',
 'readings': [{'at': '2026-03-20T00:00:00Z', 'mg_dl': 80},
              {'at': '2026-03-20T00:05:00Z', 'mg_dl': 120}]}
print(calculate("glucose-monitoring", **inputs))
```

```json
{
  "calculator": "glucose-monitoring",
  "method": "duration-weighted",
  "method_version": "1.0.0",
  "result": {
    "mean_mg_dl": 100.0,
    "sd_mg_dl": 20.0,
    "cv_percent": 20.0,
    "time_percent": {
      "below_54": 0.0,
      "54_to_below_70": 0.0,
      "in_range": 100.0,
      "above_180_to_250": 0.0,
      "above_250": 0.0
    },
    "observed_minutes": 10.0,
    "coverage_fraction": 1.0,
    "window_minutes": 10.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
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

## physical-activity-adherence

`POST /v2/calculate/physical-activity-adherence` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**who-2020** · Revision 1.0.0 · 5 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Ages 5–17 average ≥60 moderate-to-vigorous minutes daily. Adults ≥150 moderate-equivalent minutes weekly plus strength on two days.

One complete week. For youth supply vigorous and bone-strengthening days. From 65 supply multicomponent balance and strength days. General population minimums only.

Supply one age field or both ISO dates, never both forms.

Sources include [who-activity](../references.md#who-activity).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `moderate_minutes` | number | Yes | Weekly moderate aerobic minutes, excluding vigorous activity. ≥ `0`, ≤ `10080` |
| `vigorous_minutes` | number | Yes | Weekly vigorous aerobic minutes. ≥ `0`, ≤ `10080` |
| `strength_days` | integer | Yes | Muscle strengthening days per week. ≥ `0`, ≤ `7` |
| `vigorous_days` | integer or null | No | Vigorous activity days per week for ages 5–17. ≥ `0`, ≤ `7`, default `null` |
| `bone_days` | integer or null | No | Bone strengthening days per week for ages 5–17. ≥ `0`, ≤ `7`, default `null` |
| `balance_days` | integer or null | No | Days of multicomponent balance and strength activities from age 65. ≥ `0`, ≤ `7`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | PhysicalActivityAdherenceResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.aerobic_minimum_met` | boolean | Yes | Weekly aerobic minimum reached. |
| `result.strength_met` | boolean | Yes | Strength activity minimum met, if applicable. |
| `result.vigorous_met` | boolean or null | Yes | Vigorous activity minimum met, if applicable. |
| `result.bone_met` | boolean or null | Yes | Bone activity minimum met, if applicable. |
| `result.balance_met` | boolean or null | Yes | Balance activity minimum met, if applicable. |
| `result.weekly_minutes` | number | Yes | Actual moderate plus vigorous minutes for youth, moderate-equivalent minutes for adults. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/physical-activity-adherence \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 50,
  "moderate_minutes": 90,
  "vigorous_minutes": 30,
  "strength_days": 2
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 50,
 'moderate_minutes': 90,
 'strength_days': 2,
 'vigorous_minutes': 30}
print(calculate("physical-activity-adherence", **inputs))
```

```json
{
  "calculator": "physical-activity-adherence",
  "method": "who-2020",
  "method_version": "1.0.0",
  "result": {
    "aerobic_minimum_met": true,
    "strength_met": true,
    "vigorous_met": null,
    "bone_met": null,
    "balance_met": null,
    "weekly_minutes": 150.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "who-activity"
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

## sleep-regularity-index

`POST /v2/calculate/sleep-regularity-index` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**sri** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

SRI = 200 × fraction of equal valid state pairs 24 elapsed hours apart − 100.

One state per equally spaced epoch. Use 1 for sleep, 0 for wake and ? for missing. Raw score without a minimum recording duration. Short series are illustrative.



Sources include [sri-2017](../references.md#sri-2017).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `start` | string | Yes | Start as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `epoch_seconds` | integer | Yes | Fixed sleep observation interval in elapsed seconds. Must divide one day. ≥ `1`, ≤ `3600` |
| `states` | string | Yes | Consecutive epochs encoded as 1 asleep, 0 awake or ? missing. pattern `^[01?]+$` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SleepRegularityIndexResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.score` | number | Yes | Unrounded score in the specified method. |
| `result.valid_pairs` | integer | Yes | Pairs exactly 24 hours apart with both states recorded. |
| `result.matched_pairs` | integer | Yes | Valid pairs with matching sleep states. |
| `result.coverage_fraction` | number | Yes | Fraction of the defined observation window with usable data. |
| `result.pair_days` | number | Yes | Valid paired observations expressed in days. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/sleep-regularity-index \
  -H 'Content-Type: application/json' \
  -d '{
  "start": "2026-01-01T00:00:00Z",
  "epoch_seconds": 3600,
  "states": "111111110000000000000000111111110000000000000000"
}'
```

```python
from biomathkit import calculate

inputs = {'epoch_seconds': 3600,
 'start': '2026-01-01T00:00:00Z',
 'states': '111111110000000000000000111111110000000000000000'}
print(calculate("sleep-regularity-index", **inputs))
```

```json
{
  "calculator": "sleep-regularity-index",
  "method": "sri",
  "method_version": "1.0.0",
  "result": {
    "score": 100.0,
    "valid_pairs": 24,
    "matched_pairs": 24,
    "coverage_fraction": 1.0,
    "pair_days": 1.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "sri-2017"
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

## sleep-variability

`POST /v2/calculate/sleep-variability` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**circular-clock** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Elapsed sleep intervals with population SD. Clock SD in hours is 12/π × sqrt(−2 ln mean resultant length).

One main sleep interval per night in chronological order. Duration spans onset to wake. Opposing clock times with no resultant direction return null.



Sources include [sleep-variability](../references.md#sleep-variability).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `timezone` | string | Yes | IANA time zone for local clock statistics. |
| `episodes` | array of Episode | Yes | Ordered, non-overlapping sleep intervals. min items `2`, max items `366` |
| `episodes[].start` | string | Yes | Start as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `episodes[].end` | string | Yes | End as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SleepVariabilityResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.mean_hours` | number | Yes | Mean elapsed sleep interval in hours. |
| `result.duration_sd_hours` | number | Yes | Population standard deviation of elapsed duration in hours. |
| `result.onset_sd_hours` | number or null | Yes | Circular standard deviation of local sleep onset in hours. |
| `result.wake_sd_hours` | number or null | Yes | Circular standard deviation of local wake time in hours. |
| `result.midpoint_sd_hours` | number or null | Yes | Circular standard deviation of local sleep midpoints in hours. |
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

![For 23:50 and 00:10 the circular standard deviation is about 10 minutes.](../brand/example-sleep.svg)

[Open the notebook](../../examples/biomathkit-tour.ipynb)

### Example

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/sleep-variability \
  -H 'Content-Type: application/json' \
  -d '{
  "timezone": "Europe/Tallinn",
  "episodes": [
    {
      "start": "2026-12-01T23:50:00+02:00",
      "end": "2026-12-02T07:50:00+02:00"
    },
    {
      "start": "2026-12-03T00:10:00+02:00",
      "end": "2026-12-03T08:10:00+02:00"
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'episodes': [{'end': '2026-12-02T07:50:00+02:00',
               'start': '2026-12-01T23:50:00+02:00'},
              {'end': '2026-12-03T08:10:00+02:00',
               'start': '2026-12-03T00:10:00+02:00'}],
 'timezone': 'Europe/Tallinn'}
print(calculate("sleep-variability", **inputs))
```

```json
{
  "calculator": "sleep-variability",
  "method": "circular-clock",
  "method_version": "1.0.0",
  "result": {
    "mean_hours": 8.0,
    "duration_sd_hours": 0.0,
    "onset_sd_hours": 0.16669312048410595,
    "wake_sd_hours": 0.16669312048410595,
    "midpoint_sd_hours": 0.1666931204841157
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "sleep-variability"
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
