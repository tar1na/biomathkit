# Prevention calculations

BioMathKit 3.0.0rc1 · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)

Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.

[body-composition-change](#body-composition-change) · [home-blood-pressure](#home-blood-pressure) · [pregnancy-dates](#pregnancy-dates) · [pressure-summary](#pressure-summary) · [weight-at-bmi](#weight-at-bmi) · [weight-trend](#weight-trend)

## body-composition-change

`POST /v2/calculate/body-composition-change` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**two-compartment-change** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `descriptive_statistic`

Fat mass = weight × fat fraction. Fat-free mass is the remainder. Changes use final minus initial.

Use comparable measurements. Shares are undefined at zero net change and can exceed 100% when components move in opposite directions. Fat-free mass includes water.



Sources include [body-components](../references.md#body-components).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `comparable` | `true` | Yes | Confirm comparable body composition measurements and conditions. |
| `initial_kg` | number | Yes | Baseline body mass in kg. ≤ `700`, > `0` |
| `final_kg` | number | Yes | Follow-up body mass in kg. ≤ `700`, > `0` |
| `initial_fat_percent` | number | Yes | Baseline body fat percentage. ≥ `0`, ≤ `100` |
| `final_fat_percent` | number | Yes | Follow-up body fat percentage. ≥ `0`, ≤ `100` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | BodyCompositionChangeResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.change_kg` | number | Yes | Final minus initial body mass in kg. |
| `result.fat_change_kg` | number | Yes | Change in fat mass in kg. |
| `result.fat_free_change_kg` | number | Yes | Change in fat-free mass in kg. |
| `result.fat_share_percent` | number or null | Yes | Signed fat change divided by net change, in percent. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/body-composition-change \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 40,
  "comparable": true,
  "initial_kg": 80,
  "final_kg": 75,
  "initial_fat_percent": 25,
  "final_fat_percent": 20
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 40,
 'comparable': True,
 'final_fat_percent': 20,
 'final_kg': 75,
 'initial_fat_percent': 25,
 'initial_kg': 80}
print(calculate("body-composition-change", **inputs))
```

```json
{
  "calculator": "body-composition-change",
  "method": "two-compartment-change",
  "method_version": "1.0.0",
  "result": {
    "change_kg": -5.0,
    "fat_change_kg": -5.0,
    "fat_free_change_kg": 0.0,
    "fat_share_percent": 100.0
  },
  "warnings": [
    "Use comparable measurements. Shares are undefined at zero net change and can exceed 100% when components move in opposite directions. Fat-free mass includes water."
  ],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "body-components"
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

## home-blood-pressure

`POST /v2/calculate/home-blood-pressure` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**nice-ng136-1.2.7** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `descriptive_statistic`

Average the paired morning and evening readings after discarding the first day of a consecutive 4–7 day log.

Adult seated measurements at least one minute apart per pair. Seven days preferred. No diagnosis or treatment advice.

Provide four to seven consecutive calendar days. Each morning and evening requires two seated readings at least one minute apart.

Sources include [nice-hbpm](../references.md#nice-hbpm).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `seated` | `true` | Yes | Confirm readings were taken seated. |
| `at_least_one_minute_apart` | `true` | Yes | Confirm at least one minute between paired readings. |
| `days` | array of PressureDay | Yes | Consecutive dated days with morning and evening pairs. min items `4`, max items `7` |
| `days[].day` | string | Yes | ISO calendar date, YYYY-MM-DD. pattern `^\d{4}-\d{2}-\d{2}$` |
| `days[].morning` | array of Reading | Yes | Two morning readings in sequence. min items `2`, max items `2` |
| `days[].morning[].systolic_mmhg` | number | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `350`, > `0` |
| `days[].morning[].diastolic_mmhg` | number | Yes | Diastolic pressure in mmHg. ≤ `250`, > `0` |
| `days[].evening` | array of Reading | Yes | Two evening readings in sequence. min items `2`, max items `2` |
| `days[].evening[].systolic_mmhg` | number | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `350`, > `0` |
| `days[].evening[].diastolic_mmhg` | number | Yes | Diastolic pressure in mmHg. ≤ `250`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | HomeBloodPressureResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.mean_systolic_mmhg` | number | Yes | Average retained systolic pressure in mmHg. |
| `result.mean_diastolic_mmhg` | number | Yes | Average retained diastolic pressure in mmHg. |
| `result.readings_used` | integer | Yes | Readings retained after day one. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/home-blood-pressure \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 45,
  "seated": true,
  "at_least_one_minute_apart": true,
  "days": [
    {
      "day": "2026-03-01",
      "morning": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ],
      "evening": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ]
    },
    {
      "day": "2026-03-02",
      "morning": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ],
      "evening": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ]
    },
    {
      "day": "2026-03-03",
      "morning": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ],
      "evening": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ]
    },
    {
      "day": "2026-03-04",
      "morning": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ],
      "evening": [
        {
          "systolic_mmhg": 118,
          "diastolic_mmhg": 76
        },
        {
          "systolic_mmhg": 122,
          "diastolic_mmhg": 80
        }
      ]
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 45,
 'at_least_one_minute_apart': True,
 'days': [{'day': '2026-03-01',
           'evening': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}],
           'morning': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}]},
          {'day': '2026-03-02',
           'evening': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}],
           'morning': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}]},
          {'day': '2026-03-03',
           'evening': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}],
           'morning': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}]},
          {'day': '2026-03-04',
           'evening': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}],
           'morning': [{'diastolic_mmhg': 76,
                        'systolic_mmhg': 118},
                       {'diastolic_mmhg': 80,
                        'systolic_mmhg': 122}]}],
 'seated': True}
print(calculate("home-blood-pressure", **inputs))
```

```json
{
  "calculator": "home-blood-pressure",
  "method": "nice-ng136-1.2.7",
  "method_version": "1.0.0",
  "result": {
    "mean_systolic_mmhg": 120.0,
    "mean_diastolic_mmhg": 78.0,
    "readings_used": 12
  },
  "warnings": [
    "Adult seated measurements at least one minute apart per pair. Seven days preferred. No diagnosis or treatment advice."
  ],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "nice-hbpm"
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

## pregnancy-dates

`POST /v2/calculate/pregnancy-dates` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**obstetric-calendar** · Revision 1.0.0 · No age parameter

**Calculation**

Evidence type `arithmetic`

Due date = last period + 280 days + (regular cycle length − 28 days), or the clinician-established due date. Estimated conception = due date − 266 days.

Calendar estimates only. Use clinical dating for irregular cycles or assisted reproduction. The calculated conception date cannot establish fertilization or paternity.

Use as_of and either clinical_due_date alone or last_period with a confirmed regular cycle of 21–35 days. Use ISO dates. Other cycles need an established due date.

Sources include [acog-dating](../references.md#acog-dating), [nhs-dating](../references.md#nhs-dating), [nhs-cycle](../references.md#nhs-cycle), [dating-limit](../references.md#dating-limit).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `as_of` | string | Yes | Reference calendar date (YYYY-MM-DD). pattern `^\d{4}-\d{2}-\d{2}$` |
| `last_period` | string or null | No | First day of last menstrual period (YYYY-MM-DD). Supply cycle_days. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |
| `cycle_days` | integer or null | No | Confirmed usual regular cycle length in days. ≥ `21`, ≤ `35`, default `null` |
| `clinical_due_date` | string or null | No | Clinician-established due date (YYYY-MM-DD). Omit period and cycle fields. pattern `^\d{4}-\d{2}-\d{2}$`, default `null` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | PregnancyDatesResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.dating_basis` | string | Yes | Dating convention used. |
| `result.due_date` | string | Yes | Estimated due date (YYYY-MM-DD). |
| `result.estimated_conception` | string | Yes | Calendar estimate (YYYY-MM-DD). |
| `result.gestational_days` | integer | Yes | Elapsed days on the selected gestational clock. |
| `result.weeks` | integer | Yes | Completed gestational weeks. |
| `result.days_remainder` | integer | Yes | Additional gestational days from 0 to 6. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/pregnancy-dates \
  -H 'Content-Type: application/json' \
  -d '{
  "last_period": "2024-01-01",
  "cycle_days": 28,
  "as_of": "2024-03-01"
}'
```

```python
from biomathkit import calculate

inputs = {'as_of': '2024-03-01',
 'cycle_days': 28,
 'last_period': '2024-01-01'}
print(calculate("pregnancy-dates", **inputs))
```

```json
{
  "calculator": "pregnancy-dates",
  "method": "obstetric-calendar",
  "method_version": "1.0.0",
  "result": {
    "dating_basis": "cycle_adjusted_lmp",
    "due_date": "2024-10-07",
    "estimated_conception": "2024-01-15",
    "gestational_days": 60,
    "weeks": 8,
    "days_remainder": 4
  },
  "warnings": [
    "Calendar estimates only. Use clinical dating for irregular cycles or assisted reproduction. The calculated conception date cannot establish fertilization or paternity."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "acog-dating",
      "nhs-dating",
      "nhs-cycle",
      "dating-limit"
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

## pressure-summary

`POST /v2/calculate/pressure-summary` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**resting-map** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `published_equation`

Pulse pressure = systolic minus diastolic. Estimated MAP = diastolic + pulse pressure / 3.

One resting adult cuff reading. This approximation is sensitive to heart rate and waveform and cannot replace a measured arterial pressure.



Sources include [map-estimate](../references.md#map-estimate).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `systolic_mmhg` | number | Yes | Systolic pressure in mmHg, above the diastolic value. ≤ `350`, > `0` |
| `diastolic_mmhg` | number | Yes | Diastolic pressure in mmHg. ≤ `250`, > `0` |
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `resting` | `true` | Yes | Confirm resting cuff measurement. |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | PressureSummaryResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.map_mmhg` | number | Yes | Estimated mean arterial pressure in mmHg. |
| `result.pulse_pressure_mmhg` | number | Yes | Systolic minus diastolic in mmHg. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/pressure-summary \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 45,
  "resting": true,
  "systolic_mmhg": 120,
  "diastolic_mmhg": 75
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 45,
 'diastolic_mmhg': 75,
 'resting': True,
 'systolic_mmhg': 120}
print(calculate("pressure-summary", **inputs))
```

```json
{
  "calculator": "pressure-summary",
  "method": "resting-map",
  "method_version": "1.0.0",
  "result": {
    "map_mmhg": 90.0,
    "pulse_pressure_mmhg": 45.0
  },
  "warnings": [
    "One resting adult cuff reading. This approximation is sensitive to heart rate and waveform and cannot replace a measured arterial pressure."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "map-estimate"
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

## weight-at-bmi

`POST /v2/calculate/weight-at-bmi` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**inverse-bmi** · Revision 1.0.0 · 20 ≤ age < 125 years

**Calculation**

Evidence type `arithmetic`

Weight in kg = supplied BMI × height in metres squared.

Adult arithmetic scenario only. The supplied BMI is not a recommended weight goal.



Sources include [cdc-adult](../references.md#cdc-adult).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `20`, < `125` |
| `height_cm` | number | Yes | Standing height in centimetres. ≤ `300`, > `0` |
| `target_bmi` | number | Yes | Caller-specified adult BMI in kg/m² for a hypothetical scenario. ≤ `10000000.0`, > `0` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WeightAtBmiResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.weight_kg` | number | Yes | Measured body mass in kilograms. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/weight-at-bmi \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 35,
  "height_cm": 180,
  "target_bmi": 22
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 35, 'height_cm': 180, 'target_bmi': 22}
print(calculate("weight-at-bmi", **inputs))
```

```json
{
  "calculator": "weight-at-bmi",
  "method": "inverse-bmi",
  "method_version": "1.0.0",
  "result": {
    "weight_kg": 71.28
  },
  "warnings": [
    "Adult arithmetic scenario only. The supplied BMI is not a recommended weight goal."
  ],
  "evidence": {
    "type": "arithmetic",
    "references": [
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

## weight-trend

`POST /v2/calculate/weight-trend` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)

**dated-weight** · Revision 1.0.0 · 18 ≤ age < 125 years

**Calculation**

Evidence type `descriptive_statistic`

Weekly slope = seven times median daily slope. Mean weekly change uses the endpoints and elapsed days.

Use dates in ascending order, comparable weigh-ins in kg and nulls for missing readings. Rolling windows count observations. Short-term changes include water.



Sources include [theil-sen](../references.md#theil-sen), [sample-cv](../references.md#sample-cv), [linregress](../references.md#linregress).

### Inputs

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `age_years` | number | Yes | Age at measurement in years. For integer inputs use completed years. ≥ `18`, < `125` |
| `comparable` | `true` | Yes | Confirm comparable scales and weighing conditions. |
| `observations` | array of Point | Yes | Chronological weight observations in kg with dates and nulls for missing readings. min items `2`, max items `256` |
| `observations[].day` | string | Yes | ISO calendar date, YYYY-MM-DD. pattern `^\d{4}-\d{2}-\d{2}$` |
| `observations[].value` | number or null | Yes | Numeric measurement in the indicated unit. ≥ `0`, ≤ `10000000.0` |
| `window` | integer | No | Trailing number of records including missing values. ≥ `2`, ≤ `256`, default `7` |

### Response

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `result` | WeightTrendResult | Yes | Method-specific output. Keep full precision for subsequent calculations. |
| `result.kg_per_week` | number | Yes | Weekly rate between endpoints in kg. |
| `result.robust_kg_per_week` | number | Yes | Theil–Sen slope in kg/week. |
| `result.relative_percent` | number | Yes | Relative change from a nonzero baseline in percent. |
| `result.cv_percent` | number | Yes | Population standard deviation divided by the mean times 100. |
| `result.rolling_means_kg` | array of number or null | Yes | Window means in kg with nulls for incomplete windows. |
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
curl -fsS http://127.0.0.1:8000/v2/calculate/weight-trend \
  -H 'Content-Type: application/json' \
  -d '{
  "age_years": 25,
  "comparable": true,
  "window": 2,
  "observations": [
    {
      "day": "2026-01-01",
      "value": 75
    },
    {
      "day": "2026-01-08",
      "value": 74
    },
    {
      "day": "2026-01-15",
      "value": 73
    }
  ]
}'
```

```python
from biomathkit import calculate

inputs = {'age_years': 25,
 'comparable': True,
 'observations': [{'day': '2026-01-01', 'value': 75},
                  {'day': '2026-01-08', 'value': 74},
                  {'day': '2026-01-15', 'value': 73}],
 'window': 2}
print(calculate("weight-trend", **inputs))
```

```json
{
  "calculator": "weight-trend",
  "method": "dated-weight",
  "method_version": "1.0.0",
  "result": {
    "kg_per_week": -1.0,
    "robust_kg_per_week": -1.0,
    "relative_percent": -2.6666666666666665,
    "cv_percent": 1.3513513513513513,
    "rolling_means_kg": [
      74.5,
      73.5
    ]
  },
  "warnings": [
    "Use dates in ascending order, comparable weigh-ins in kg and nulls for missing readings. Rolling windows count observations. Short-term changes include water."
  ],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "theil-sen",
      "sample-cv",
      "linregress"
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
