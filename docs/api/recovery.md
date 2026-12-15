# Recovery calculations

BioMathKit 3.0.1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[energy-availability](#energy-availability) · [met-expenditure](#met-expenditure) · [one-rep-max](#one-rep-max) · [rockport-vo2max](#rockport-vo2max) · [sleep-duration](#sleep-duration) · [sleep-efficiency](#sleep-efficiency) · [sleep-midpoints](#sleep-midpoints) · [sweat-rate](#sweat-rate)

## energy-availability

`POST /v2/calculate/energy-availability` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**ioc-ea** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Daily (intake − net exercise expenditure) / fat-free mass.

Use the same day and net exercise energy above rest. No diagnostic threshold, REDs assessment or dietary prescription.



Sources include [ioc-ea](../references.md#ioc-ea).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `intake_kcal` | number | Yes | Consumed energy in kcal for that day. ≥ `0`, ≤ `10000000.0` |
| `net_exercise_kcal` | number | Yes | Exercise expenditure above rest for the same day in kcal. ≥ `0`, ≤ `10000000.0` |
| `fat_free_mass_kg` | number | Yes | Fat-free mass in kilograms. ≤ `700`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | EnergyAvailabilityResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.kcal_kg_ffm_day` | number | Yes | Energy available per kg of fat-free mass per day. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/energy-availability \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 38,
  "intake_kcal": 2400,
  "net_exercise_kcal": 400,
  "fat_free_mass_kg": 50
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 38,
 'fat_free_mass_kg': 50,
 'intake_kcal': 2400,
 'net_exercise_kcal': 400}
print(calculate("energy-availability", **inputs))
```

```json
{
  "calculator": "energy-availability",
  "method": "ioc-ea",
  "method_version": "1.0.0",
  "result": {
    "kcal_kg_ffm_day": 40.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "published_equation",
    "references": [
      "ioc-ea"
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

## met-expenditure

`POST /v2/calculate/met-expenditure` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**conventional-met** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Gross kcal = supplied MET × kg × hours. Net subtracts 1 MET for rest.

Adults. The 1 kcal/kg/hour resting convention can differ from measured metabolism. Use an activity-specific MET.



Sources include [met-energy](../references.md#met-energy).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `duration_minutes` | number | Yes | Elapsed session duration in minutes. ≤ `1440`, > `0` |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `met` | number | Yes | Caller-supplied gross metabolic equivalent for this activity. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | MetExpenditureResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.gross_kcal` | number | Yes | Estimated session kcal including rest. |
| `result.net_kcal` | number | Yes | Estimated session kcal above conventional rest. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/met-expenditure \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 24,
  "met": 6,
  "weight_kg": 70,
  "duration_minutes": 30
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 24,
 'duration_minutes': 30,
 'met': 6,
 'weight_kg': 70}
print(calculate("met-expenditure", **inputs))
```

```json
{
  "calculator": "met-expenditure",
  "method": "conventional-met",
  "method_version": "1.0.0",
  "result": {
    "gross_kcal": 210.0,
    "net_kcal": 175.0
  },
  "warnings": [],
  "notes": [
    "The net estimate subtracts 1 MET for resting expenditure."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "met-energy"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": [
      "gross_kcal",
      "net_kcal"
    ]
  }
}
```

## one-rep-max

`POST /v2/calculate/one-rep-max` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**brzycki** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Estimated 1RM = load × 36 / (37 − repetitions).

Use a recorded adult bench press set to fatigue of 1–10 repetitions. Prediction uncertainty depends on training status. No loading advice.



Sources include [brzycki](../references.md#brzycki), [bench-validation](../references.md#bench-validation).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `load_kg` | number | Yes | External load lifted in kg. ≤ `10000000.0`, > `0` |
| `repetitions` | integer | Yes | Completed repetitions in the recorded set. ≥ `1`, ≤ `10` |
| `protocol` | `"bench_press_to_fatigue"` | Yes | Confirm the named protocol and its eligibility criteria. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | OneRepMaxResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.estimated_kg` | number | Yes | Estimated maximum load for one repetition, kg. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/one-rep-max \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 30,
  "protocol": "bench_press_to_fatigue",
  "load_kg": 60,
  "repetitions": 7
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 30,
 'load_kg': 60,
 'protocol': 'bench_press_to_fatigue',
 'repetitions': 7}
print(calculate("one-rep-max", **inputs))
```

```json
{
  "calculator": "one-rep-max",
  "method": "brzycki",
  "method_version": "1.0.0",
  "result": {
    "estimated_kg": 72.0
  },
  "warnings": [],
  "notes": [
    "The maximum load is an estimate based on repetitions to fatigue."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "brzycki",
      "bench-validation"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": [
      "estimated_kg"
    ]
  }
}
```

## rockport-vo2max

`POST /v2/calculate/rockport-vo2max` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**rockport-relative** · Revision 1.0.0 · 30 ≤ age < 70 years

**Calculation**

Evidence type `published_equation`

132.853 − 0.0769 × lb − 0.3877 × years + 6.315 × male − 3.2649 × minutes − 0.1565 × bpm.

Age 30–69. Recorded one-mile track walk only. A regression estimate cannot replace direct gas exchange testing.



Sources include [rockport](../references.md#rockport), [rockport-relative](../references.md#rockport-relative).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `30`, < `70` |
| `sex` | `female`, `male` | Yes | Sex category used by the source equation or reference table. |
| `weight_kg` | number | Yes | Measured body mass in kilograms. ≤ `700`, > `0` |
| `mile_seconds` | number | Yes | Elapsed seconds for the one-mile walk. ≤ `86400`, > `0` |
| `finish_bpm` | number | Yes | Heart rate at walk completion in beats/minute. ≤ `300`, > `0` |
| `protocol` | `"rockport_one_mile_walk"` | Yes | Confirm the named protocol and its eligibility criteria. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | RockportVo2MaxResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.vo2_ml_kg_min` | number | Yes | Estimated peak oxygen uptake in mL/kg/min. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/rockport-vo2max \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 40,
  "weight_kg": 72.5747792,
  "sex": "male",
  "mile_seconds": 900,
  "finish_bpm": 140,
  "protocol": "rockport_one_mile_walk"
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 40,
 'finish_bpm': 140,
 'mile_seconds': 900,
 'protocol': 'rockport_one_mile_walk',
 'sex': 'male',
 'weight_kg': 72.5747792}
print(calculate("rockport-vo2max", **inputs))
```

```json
{
  "calculator": "rockport-vo2max",
  "method": "rockport-relative",
  "method_version": "1.0.0",
  "result": {
    "vo2_ml_kg_min": 40.47250000000001
  },
  "warnings": [],
  "notes": [
    "VO₂max was estimated from the one-mile walk."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "rockport",
      "rockport-relative"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": [
      "vo2_ml_kg_min"
    ]
  }
}
```

## sleep-duration

`POST /v2/calculate/sleep-duration` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**cdc-sleep** · Revision 1.0.0 · 0 ≤ age < 125 years

**Calculation**

Evidence type `guideline_comparison`

Compare each 24-hour total with the age-band minimum and sum recorded shortfalls.

Include naps. Use one age band per series. The adult 18–60 recommendation specifies a minimum only. Observed shortfall does not measure physiological sleep debt.

Supply one age field or both ISO dates, never both forms.

Sources include [sleep-age](../references.md#sleep-age).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_days` | integer or null | No | Elapsed days at the measurement. Supply just one age or the date pair. ≥ `0`, < `45657`, default `null` |
| `age_months` | number or null | No | Age in months, including fractions. Supply just one age or the date pair. ≥ `0`, < `1500`, default `null` |
| `age_years` | number or null | No | Age at measurement in years. For integer inputs use completed years. ≥ `0`, < `125`, default `null` |
| `birth_date` | string or null | No | ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `measurement_date` | string or null | No | ISO measurement date (YYYY-MM-DD). Requires birth_date. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `daily_hours` | array of number or null | Yes | Chronological sleep hours per 24 h including naps. Use null for an unobserved day. min items `1`, max items `366` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SleepDurationResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.minimum_hours` | integer | Yes | Age-specific lower reference in hours. |
| `result.maximum_hours` | integer or null | Yes | Upper reference in hours when specified. |
| `result.mean_hours` | number or null | Yes | Mean elapsed sleep interval in hours. |
| `result.observed_days` | integer | Yes | Days reporting this nutrient. |
| `result.shortfall_hours` | number or null | Yes | Sum of observed daily shortfalls in hours. |
| `result.below_days` | integer | Yes | Count of observed days below minimum. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/sleep-duration \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 15,
  "daily_hours": [
    8,
    7.5,
    null,
    9
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 15, 'daily_hours': [8, 7.5, None, 9]}
print(calculate("sleep-duration", **inputs))
```

```json
{
  "calculator": "sleep-duration",
  "method": "cdc-sleep",
  "method_version": "1.0.0",
  "result": {
    "minimum_hours": 8,
    "maximum_hours": 10,
    "mean_hours": 8.166666666666666,
    "observed_days": 3,
    "shortfall_hours": 0.5,
    "below_days": 1
  },
  "warnings": [
    "Some inputs are missing. Check quality.missing_inputs before using the result."
  ],
  "notes": [],
  "evidence": {
    "type": "guideline_comparison",
    "references": [
      "sleep-age"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": false,
    "missing_inputs": [
      "day 3"
    ],
    "estimated_inputs": []
  }
}
```

## sleep-efficiency

`POST /v2/calculate/sleep-efficiency` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**time-in-bed** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

100 × total sleep time / time in bed.

Use one interval with measured sleep minutes. Time between onset and waking can include wakefulness.



Sources include [sleep-efficiency](../references.md#sleep-efficiency).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `in_bed_minutes` | number | Yes | Elapsed time in bed for this interval in minutes. ≤ `1440`, > `0` |
| `asleep_minutes` | number | Yes | Actual sleep minutes excluding waking time. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SleepEfficiencyResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.efficiency_percent` | number | Yes | Percent of time in bed spent asleep. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/sleep-efficiency \
  -H 'Content-Type: application/json' \
  -d '{
  "in_bed_minutes": 480,
  "asleep_minutes": 420
}'
```

```python
from biomathkit import calculate

inputs = {'asleep_minutes': 420, 'in_bed_minutes': 480}
print(calculate("sleep-efficiency", **inputs))
```

```json
{
  "calculator": "sleep-efficiency",
  "method": "time-in-bed",
  "method_version": "1.0.0",
  "result": {
    "efficiency_percent": 87.5
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "sleep-efficiency"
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

## sleep-midpoints

`POST /v2/calculate/sleep-midpoints` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**social-jetlag** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `descriptive_statistic`

Midpoint in elapsed time, expressed locally. Social jetlag is the shortest absolute clock distance between work and free circular mean midpoints.

Use a main sleep per night and label by wake day. Both groups need defined means for social jetlag. No sleep-debt adjustment.

Supply offset-aware timestamps in chronological order and an IANA zone. The midpoint uses elapsed time across clock changes.

Sources include [social-jetlag](../references.md#social-jetlag), [jetlag-definition](../references.md#jetlag-definition), [sleep-variability](../references.md#sleep-variability).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `timezone` | string | Yes | IANA time zone for local clock statistics. |
| `episodes` | array of SleepEpisode | Yes | Ordered main sleep intervals, with offsets and work/free labels. min items `1`, max items `366` |
| `episodes[].start` | string | Yes | Start as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `episodes[].end` | string | Yes | End as an ISO timestamp with explicit UTC offset or Z. pattern `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?(Z&#124;[+-][0-9]{2}:[0-9]{2})$` |
| `episodes[].day_type` | `work`, `free` | Yes | Work or free day based on the wake date. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SleepMidpointsResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.midpoints` | array of string | Yes | Midpoint timestamps in the requested time zone. |
| `result.work_mean_hour` | number or null | Yes | Circular mean workday midpoint in local decimal hours. |
| `result.free_mean_hour` | number or null | Yes | Circular mean free-day midpoint in local decimal hours. |
| `result.social_jetlag_hours` | number or null | Yes | Shortest clock distance between group means in hours. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/sleep-midpoints \
  -H 'Content-Type: application/json' \
  -d '{
  "timezone": "UTC",
  "episodes": [
    {
      "start": "2026-01-01T22:00Z",
      "end": "2026-01-02T06:00Z",
      "day_type": "work"
    },
    {
      "start": "2026-01-03T00:00Z",
      "end": "2026-01-03T08:00Z",
      "day_type": "free"
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'episodes': [{'day_type': 'work',
               'end': '2026-01-02T06:00Z',
               'start': '2026-01-01T22:00Z'},
              {'day_type': 'free',
               'end': '2026-01-03T08:00Z',
               'start': '2026-01-03T00:00Z'}],
 'timezone': 'UTC'}
print(calculate("sleep-midpoints", **inputs))
```

```json
{
  "calculator": "sleep-midpoints",
  "method": "social-jetlag",
  "method_version": "1.0.0",
  "result": {
    "midpoints": [
      "2026-01-02T02:00:00+00:00",
      "2026-01-03T04:00:00+00:00"
    ],
    "work_mean_hour": 2.0,
    "free_mean_hour": 4.0,
    "social_jetlag_hours": 2.0
  },
  "warnings": [],
  "notes": [],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "social-jetlag",
      "jetlag-definition",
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

## sweat-rate

`POST /v2/calculate/sweat-rate` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**exercise-fluid-balance** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Estimated sweat L = pre minus post kg + fluid consumed L − urine L. Divide by elapsed hours.

Assumes 1 kg/L and comparable dry measurements. Other mass changes affect estimates. No fluid prescription.



Sources include [sweat-rate](../references.md#sweat-rate).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `duration_minutes` | number | Yes | Elapsed session duration in minutes. ≤ `1440`, > `0` |
| `before_kg` | number | Yes | Pre-exercise dry weight in kg. ≤ `700`, > `0` |
| `after_kg` | number | Yes | Post-exercise dry weight in kg. ≤ `700`, > `0` |
| `fluid_l` | number | Yes | Litres consumed during exercise. ≥ `0`, ≤ `10000000.0` |
| `urine_l` | number | Yes | Litres of urine during exercise. ≥ `0`, ≤ `10000000.0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | SweatRateResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.sweat_l` | number | Yes | Estimated sweat loss in litres. |
| `result.sweat_l_h` | number | Yes | Estimated sweat loss rate in litres per hour. |
| `result.change_percent` | number | Yes | Signed change relative to starting weight, percent. |
| `result.change_kg` | number | Yes | Final minus initial body mass in kg. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/sweat-rate \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 35,
  "before_kg": 80,
  "after_kg": 79,
  "fluid_l": 0.6,
  "urine_l": 0.1,
  "duration_minutes": 90
}'
```

```python
from biomathkit import calculate

inputs = {'after_kg': 79,
 'age_years': 35,
 'before_kg': 80,
 'duration_minutes': 90,
 'fluid_l': 0.6,
 'urine_l': 0.1}
print(calculate("sweat-rate", **inputs))
```

```json
{
  "calculator": "sweat-rate",
  "method": "exercise-fluid-balance",
  "method_version": "1.0.0",
  "result": {
    "sweat_l": 1.5,
    "sweat_l_h": 1.0,
    "change_percent": -1.25,
    "change_kg": -1.0
  },
  "warnings": [],
  "notes": [
    "The sweat estimate treats 1 kg of mass change as 1 L of fluid."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "sweat-rate"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": [
      "sweat_l"
    ]
  }
}
```
