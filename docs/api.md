# HTTP API reference

Generated for BioMathKit 3.1.0 from the registered methods and [OpenAPI](openapi.json).

The service has 132 HTTP operations, including 117 typed calculator endpoints. Start with the [calculator index](calculators.md), [usage guide](usage.md) or [MCP guide](mcp.md).

The ten [specialist calculations](api/specialist.md) require explicit opt-in. The default OpenAPI schema and offline explorer cover the standard catalog.

## Authentication

Local Compose listens at `http://127.0.0.1:8000`. Shared services require HTTPS and `Authorization: Bearer <key>` on every calculation and batch. Metrics require a separate operator key. The downloadable schema describes the authenticated profile. The server generates its own security requirements for the active configuration.

Send JSON using POST. Never place keys or measurements in URLs. Use the same base path when deploying under a reverse proxy. See [operations](operations.md) for origins, key rotation and rate limits.

## Errors

An application failure returns an error code with an optional request ID. The service omits submitted values. The host validator and reverse proxy may return plain text.

```json
{
  "error": {
    "code": "invalid_inputs"
  }
}
```

| Status | Meaning |
|---|---|
| 400 | Malformed request or untrusted Host header. |
| 401 | Missing or invalid bearer key for this operation. |
| 403 | Origin is not allowed. |
| 404 | Unknown resource or disabled feature. |
| 405 | Unsupported HTTP method. |
| 413 | Body exceeds the configured byte limit. |
| 415 | Use application/json for POST requests. |
| 422 | Malformed JSON, unsupported inputs or invalid batch size. |
| 429 | Rate limit reached. Wait for Retry-After seconds. |
| 500 | Unexpected failure. Report the request ID without the input. |
| 503 | Concurrent request capacity exhausted or dependency unavailable. Missing reference files return dataset_unavailable. |
| 504 | Request exceeded the configured time limit. |

Responses through the application gate carry `X-Request-ID` and `Cache-Control: no-store`. Missing credentials return a bearer challenge. Respect `Retry-After` on HTTP 429.

## Discovery and operations

Interactive endpoints include [Swagger UI](http://127.0.0.1:8000/docs), [ReDoc](http://127.0.0.1:8000/redoc) and [the running schema](http://127.0.0.1:8000/openapi.json). The optional MCP mount has its [own protocol](mcp.md).

### GET `/`

Public. Discover the local documentation and corresponding source routes.

HTTP 200 · `application/json` · Root

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `name` | string | Yes | Name of the service. |
| `docs` | string | Yes | Relative location of interactive Swagger UI. |
| `source` | string | Yes | Corresponding source archive or relative source route. |

### GET `/health`

Public. Check process liveness. This public probe does not test dependencies.

HTTP 200 · `application/json` · Health

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `status` | string | Yes | Liveness status. |

### GET `/ready`

Public. Check readiness, including Redis when configured. An unavailable dependency returns HTTP 503 with ready set to false.

HTTP 200 · `application/json` · Readiness

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `ready` | boolean | Yes | Whether this instance can accept requests. |

### GET `/version`

Public. Read the running package, registry and source revision.

HTTP 200 · `application/json` · Build

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `version` | string | Yes | Installed package version. |
| `revision` | string | Yes | Source revision supplied at build time. |
| `registry_version` | string | Yes | Calculator catalog version. |

### GET `/source`

Public. Find the AGPL source archive for this deployment.

HTTP 200 · `application/json` · Source

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `license` | string | Yes | SPDX identifier for the service code. |
| `source` | string | Yes | Corresponding source archive or relative source route. |

### GET `/v2/calculators`

Public. List the enabled methods. Filters combine by intersection. Age ranges are discovery hints. Each request still checks its own population and input requirements.

- `category` (query, string or null) Exact category, for example growth.
- `population` (query, string or null) Population name, for example adolescent or older_adult.
- `age_years` (query, number or null) Age in years, matched to the catalog age interval.
- `reference` (query, string or null) Exact source ID from /v2/references.

HTTP 200 · `application/json` · array of Record

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `aliases` | array of string | Yes | Other names for this calculation. |
| `specialist` | boolean | Yes | Requires explicit specialist access on this instance. |
| `reference_files` | array of string | Yes | Files the selected method may read, depending on the inputs. |
| `result_units` | map of string | Yes | Fixed units for named outputs of the selected method. |
| `primary_reference` | string | Yes | Primary source ID for this method. |
| `evidence_type` | string | Yes | Scientific basis of the calculation. |
| `id` | string | Yes | Stable calculator ID. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `category` | string | Yes | Calculator category used by the discovery filter. |
| `population` | string | Yes | Broadest applicable population group. |
| `populations` | array of string | Yes | Population filters whose age ranges overlap the method. |
| `min_years` | number | Yes | Inclusive minimum age in years. |
| `max_years_exclusive` | number | Yes | Exclusive age limit in years. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `formula` | string | Yes | Equation or calculation rule. |
| `limitations` | string | Yes | Conditions and population limits. |
| `references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |

### GET `/v2/calculators/{calculator}`

Public. Read one method and its complete request and response JSON Schemas.

- `calculator` (path, string) Exact calculator ID from the catalog.

HTTP 200 · `application/json` · RecordDetail

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `aliases` | array of string | Yes | Other names for this calculation. |
| `specialist` | boolean | Yes | Requires explicit specialist access on this instance. |
| `reference_files` | array of string | Yes | Files the selected method may read, depending on the inputs. |
| `result_units` | map of string | Yes | Fixed units for named outputs of the selected method. |
| `primary_reference` | string | Yes | Primary source ID for this method. |
| `evidence_type` | string | Yes | Scientific basis of the calculation. |
| `id` | string | Yes | Stable calculator ID. |
| `method` | string | Yes | Scientific method or family of equations used. |
| `category` | string | Yes | Calculator category used by the discovery filter. |
| `population` | string | Yes | Broadest applicable population group. |
| `populations` | array of string | Yes | Population filters whose age ranges overlap the method. |
| `min_years` | number | Yes | Inclusive minimum age in years. |
| `max_years_exclusive` | number | Yes | Exclusive age limit in years. |
| `method_version` | string | Yes | Revision of the calculation, independent of the package version. |
| `formula` | string | Yes | Equation or calculation rule. |
| `limitations` | string | Yes | Conditions and population limits. |
| `references` | array of string | Yes | Source identifiers resolved by GET /v2/references. |
| `inputs` | Data | Yes | Input object or its JSON Schema in calculator discovery. |
| `outputs` | Data | Yes | JSON Schema of the full response envelope. |

### GET `/v2/references`

Public. Resolve scientific source IDs to URLs or bibliographic citations.

HTTP 200 · `application/json` · map of string

### GET `/v2/datasets`

Public. List reference files with availability, SHA-256 checksums and source URLs.

HTTP 200 · `application/json` · map of Dataset

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `edition` | string | Yes | Reference edition for this table. |
| `calculators` | array of string | Yes | Calculation IDs that can use this file. |
| `bundled` | boolean | Yes | Whether the package includes this file. |
| `available` | boolean | Yes | Whether this server has the reference file installed. |
| `sha256` | string | Yes | Expected SHA-256 of the normalized file. |
| `sources` | array of string | Yes | Upstream source URLs. |

### GET `/v2/activity-levels`

Public. Read the distinct FAO and DRI physical activity bands and age boundaries.

HTTP 200 · `application/json` · ActivityLevels

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `fao` | AdultLevels | Yes | FAO adult activity levels. |
| `fao.calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `fao.reference` | string | Yes | Source identifier for adult PAL. |
| `fao.min_age_years` | integer | Yes | Inclusive lower endpoint in years. |
| `fao.bands` | array of ActivityBand | Yes | Ordered activity levels. |
| `fao.bands[].category` | string | Yes | Activity label accepted by this method. |
| `fao.bands[].lower_inclusive` | number | Yes | Inclusive lower PAL bound. |
| `fao.bands[].upper` | number | Yes | Upper laboratory reference limit in the accompanying unit. |
| `fao.bands[].upper_inclusive` | boolean | Yes | Whether the upper PAL bound is included. |
| `dri` | DriLevels | Yes | Dietary reference intake activity levels. |
| `dri.calculator` | string | Yes | Registry ID used in /v2/calculate/{id}. |
| `dri.reference` | string | Yes | Source identifier for age-specific PAL. |
| `dri.age_groups` | array of AgeGroup | Yes | Age-specific activity thresholds. |
| `dri.age_groups[].min_age_years` | integer | Yes | Inclusive lower endpoint in years. |
| `dri.age_groups[].max_age_years_exclusive` | integer | Yes | Exclusive age limit in years. |
| `dri.age_groups[].bands` | array of ActivityBand | Yes | Ordered activity levels. |
| `dri.age_groups[].bands[].category` | string | Yes | Activity label accepted by this method. |
| `dri.age_groups[].bands[].lower_inclusive` | number | Yes | Inclusive lower PAL bound. |
| `dri.age_groups[].bands[].upper` | number | Yes | Upper laboratory reference limit in the accompanying unit. |
| `dri.age_groups[].bands[].upper_inclusive` | boolean | Yes | Whether the upper PAL bound is included. |

### GET `/v2/nutrients`

Public. Canonical nutrient identifiers and units for caller-supplied amounts.

HTTP 200 · `application/json` · map of string

### GET `/v2/populations`

Public. Population discovery ranges in years, inclusive start and exclusive end. Methods validate their exact boundaries.

HTTP 200 · `application/json` · map of [number, number]

### GET `/v2/units`

Public. List common units and analyte-specific concentration factors. Use each method’s exact field names.

HTTP 200 · `application/json` · Units

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `mass` | array of string | Yes | Unit labels for mass. |
| `length` | array of string | Yes | Unit labels for length. |
| `age` | array of string | Yes | Unit labels for age. |
| `energy` | array of string | Yes | Unit labels for energy. |
| `pressure` | array of string | Yes | Unit labels for pressure. |
| `interval` | array of string | Yes | Unit labels for interval. |
| `mg_dl_to_mmol_l` | map of number | Yes | Multiply by the analyte-specific factor for mmol/L. |
| `laboratory` | map of LabRule | Yes | Supported analyte IDs and unit conventions. |
| `laboratory{}.conventional` | string | Yes | Conventional display unit. |
| `laboratory{}.si` | string | Yes | SI or standard international display unit. |
| `laboratory{}.factor` | number | Yes | Multiplier for the registered forward direction. |
| `laboratory{}.offset` | number | No | Offset added after multiplication in the registered direction. default `0` |
| `laboratory{}.direction` | `conventional_to_si`, `si_to_conventional` | No | Apply the factor and offset in this direction. For the inverse, subtract offset before dividing. default `"conventional_to_si"` |
| `laboratory{}.source` | string | Yes | Source ID for this conversion. |
| `laboratory{}.note` | string | No | Measurement convention for this conversion. default `""` |
| `laboratory{}.specimen` | string | No | Specimen type from the report. default `"serum"` |

### GET `/metrics`

Operator key. Read aggregate Prometheus metrics with an operator key. Disabled or unconfigured metrics return HTTP 404.

HTTP 200 · `text/plain` · string

### POST `/v2/batch`

Shared client key. Send an ordered JSON array. Each entry consumes one calculation. Include at most one optimization. Invalid envelopes fail as a whole. A failed calculation inside a valid envelope returns an error in its original position.

HTTP 200 · `application/json` · array of BatchSuccess or ApiError

Use 1 to 100 items by default, each with a string `calculator` ID and its `inputs` object. A bad item produces `invalid_inputs` or `unknown_calculator`. Bad envelopes return HTTP 422.

```json
[
  {
    "calculator": "bmi",
    "inputs": {
      "age_years": 35,
      "height_cm": 175,
      "weight_kg": 70
    }
  },
  {
    "calculator": "qtc",
    "inputs": {}
  }
]
```

See [batch examples](usage.md#batch-requests) for the individual response formats.

## Calculations

Each link includes input and output types, measurement units, defaults, population, constraints, citations, Python and curl code and the computed JSON response.

| Operation | Reference |
|---|---|
| `POST /v2/calculate/ada-risk` | [ada-risk](api/metabolism.md#ada-risk) |
| `POST /v2/calculate/anion-gap` | [anion-gap](api/chemistry.md#anion-gap) |
| `POST /v2/calculate/ankle-brachial-index` | [ankle-brachial-index](api/cardiovascular.md#ankle-brachial-index) |
| `POST /v2/calculate/aortic-valve-area` | [aortic-valve-area](api/cardiovascular.md#aortic-valve-area) |
| `POST /v2/calculate/apolipoprotein-ratio` | [apolipoprotein-ratio](api/chemistry.md#apolipoprotein-ratio) |
| `POST /v2/calculate/apri` | [apri](api/chemistry.md#apri) |
| `POST /v2/calculate/blood-pressure` | [blood-pressure](api/cardiovascular.md#blood-pressure) |
| `POST /v2/calculate/bmi` | [bmi](api/anthropometry.md#bmi) |
| `POST /v2/calculate/bmi-for-age` | [bmi-for-age](api/growth.md#bmi-for-age) |
| `POST /v2/calculate/body-adiposity-index` | [body-adiposity-index](api/anthropometry.md#body-adiposity-index) |
| `POST /v2/calculate/body-composition-change` | [body-composition-change](api/prevention.md#body-composition-change) |
| `POST /v2/calculate/body-fat` | [body-fat](api/anthropometry.md#body-fat) |
| `POST /v2/calculate/body-shape` | [body-shape](api/anthropometry.md#body-shape) |
| `POST /v2/calculate/body-surface-area` | [body-surface-area](api/anthropometry.md#body-surface-area) |
| `POST /v2/calculate/caffeine-exposure` | [caffeine-exposure](api/diet.md#caffeine-exposure) |
| `POST /v2/calculate/caffeine-timing` | [caffeine-timing](api/lifestyle.md#caffeine-timing) |
| `POST /v2/calculate/concentration` | [concentration](api/conversion.md#concentration) |
| `POST /v2/calculate/cooking-yield` | [cooking-yield](api/food.md#cooking-yield) |
| `POST /v2/calculate/daily-intake` | [daily-intake](api/supplements.md#daily-intake) |
| `POST /v2/calculate/diet-optimization` | [diet-optimization](api/optimization.md#diet-optimization) |
| `POST /v2/calculate/dietary-change` | [dietary-change](api/diaries.md#dietary-change) |
| `POST /v2/calculate/dietary-intake-summary` | [dietary-intake-summary](api/lifestyle.md#dietary-intake-summary) |
| `POST /v2/calculate/dietary-reference` | [dietary-reference](api/nutrition.md#dietary-reference) |
| `POST /v2/calculate/edible-portion` | [edible-portion](api/food.md#edible-portion) |
| `POST /v2/calculate/efsa-water` | [efsa-water](api/nutrition.md#efsa-water) |
| `POST /v2/calculate/egfr` | [egfr](api/renal.md#egfr) |
| `POST /v2/calculate/egfr-u25` | [egfr-u25](api/renal.md#egfr-u25) |
| `POST /v2/calculate/energy-availability` | [energy-availability](api/recovery.md#energy-availability) |
| `POST /v2/calculate/energy-balance` | [energy-balance](api/diaries.md#energy-balance) |
| `POST /v2/calculate/energy-requirement` | [energy-requirement](api/energy.md#energy-requirement) |
| `POST /v2/calculate/estimated-average-glucose` | [estimated-average-glucose](api/metabolism.md#estimated-average-glucose) |
| `POST /v2/calculate/fat-free-mass-index` | [fat-free-mass-index](api/anthropometry.md#fat-free-mass-index) |
| `POST /v2/calculate/fhir-observation` | [fhir-observation](api/agents.md#fhir-observation) |
| `POST /v2/calculate/fib-4` | [fib-4](api/chemistry.md#fib-4) |
| `POST /v2/calculate/fiber-density` | [fiber-density](api/diet.md#fiber-density) |
| `POST /v2/calculate/findrisc` | [findrisc](api/metabolism.md#findrisc) |
| `POST /v2/calculate/food-label-energy` | [food-label-energy](api/food.md#food-label-energy) |
| `POST /v2/calculate/food-portion` | [food-portion](api/food.md#food-portion) |
| `POST /v2/calculate/food-substitution` | [food-substitution](api/food.md#food-substitution) |
| `POST /v2/calculate/frailty-index` | [frailty-index](api/longevity.md#frailty-index) |
| `POST /v2/calculate/framingham-cvd` | [framingham-cvd](api/cardiovascular.md#framingham-cvd) |
| `POST /v2/calculate/framingham-heart-age` | [framingham-heart-age](api/cardiovascular.md#framingham-heart-age) |
| `POST /v2/calculate/free-sugars` | [free-sugars](api/nutrition.md#free-sugars) |
| `POST /v2/calculate/friedewald` | [friedewald](api/metabolism.md#friedewald) |
| `POST /v2/calculate/fruit-vegetable-intake` | [fruit-vegetable-intake](api/diet.md#fruit-vegetable-intake) |
| `POST /v2/calculate/glucose-management-indicator` | [glucose-management-indicator](api/chemistry.md#glucose-management-indicator) |
| `POST /v2/calculate/glucose-monitoring` | [glucose-monitoring](api/lifestyle.md#glucose-monitoring) |
| `POST /v2/calculate/glycemic-load` | [glycemic-load](api/diet.md#glycemic-load) |
| `POST /v2/calculate/head-circumference-for-age` | [head-circumference-for-age](api/growth.md#head-circumference-for-age) |
| `POST /v2/calculate/healthy-eating-index` | [healthy-eating-index](api/diet.md#healthy-eating-index) |
| `POST /v2/calculate/healthy-eating-index-toddler` | [healthy-eating-index-toddler](api/diet.md#healthy-eating-index-toddler) |
| `POST /v2/calculate/heart-rate-variability` | [heart-rate-variability](api/cardiovascular.md#heart-rate-variability) |
| `POST /v2/calculate/height-for-age` | [height-for-age](api/growth.md#height-for-age) |
| `POST /v2/calculate/homa1` | [homa1](api/metabolism.md#homa1) |
| `POST /v2/calculate/home-blood-pressure` | [home-blood-pressure](api/prevention.md#home-blood-pressure) |
| `POST /v2/calculate/iron-panel` | [iron-panel](api/chemistry.md#iron-panel) |
| `POST /v2/calculate/kdm` | [kdm](api/longevity.md#kdm) |
| `POST /v2/calculate/lab-conversion` | [lab-conversion](api/laboratory.md#lab-conversion) |
| `POST /v2/calculate/lab-panel` | [lab-panel](api/laboratory.md#lab-panel) |
| `POST /v2/calculate/lean-body-mass` | [lean-body-mass](api/anthropometry.md#lean-body-mass) |
| `POST /v2/calculate/lipid-panel` | [lipid-panel](api/metabolism.md#lipid-panel) |
| `POST /v2/calculate/lipid-ratios` | [lipid-ratios](api/metabolism.md#lipid-ratios) |
| `POST /v2/calculate/macronutrients` | [macronutrients](api/nutrition.md#macronutrients) |
| `POST /v2/calculate/meal-energy` | [meal-energy](api/nutrition.md#meal-energy) |
| `POST /v2/calculate/meal-nutrients` | [meal-nutrients](api/food.md#meal-nutrients) |
| `POST /v2/calculate/meal-plan-optimization` | [meal-plan-optimization](api/optimization.md#meal-plan-optimization) |
| `POST /v2/calculate/measurement-trend` | [measurement-trend](api/trends.md#measurement-trend) |
| `POST /v2/calculate/met-expenditure` | [met-expenditure](api/recovery.md#met-expenditure) |
| `POST /v2/calculate/metabolic-criteria` | [metabolic-criteria](api/metabolism.md#metabolic-criteria) |
| `POST /v2/calculate/mineral-equivalents` | [mineral-equivalents](api/supplements.md#mineral-equivalents) |
| `POST /v2/calculate/nordic-diet-adherence` | [nordic-diet-adherence](api/diet.md#nordic-diet-adherence) |
| `POST /v2/calculate/nutrient-adequacy` | [nutrient-adequacy](api/assessment.md#nutrient-adequacy) |
| `POST /v2/calculate/nutrient-conversion` | [nutrient-conversion](api/food.md#nutrient-conversion) |
| `POST /v2/calculate/nutrient-coverage` | [nutrient-coverage](api/food.md#nutrient-coverage) |
| `POST /v2/calculate/nutrient-density` | [nutrient-density](api/food.md#nutrient-density) |
| `POST /v2/calculate/nutrient-gaps` | [nutrient-gaps](api/diaries.md#nutrient-gaps) |
| `POST /v2/calculate/nutrient-retention` | [nutrient-retention](api/food.md#nutrient-retention) |
| `POST /v2/calculate/one-rep-max` | [one-rep-max](api/recovery.md#one-rep-max) |
| `POST /v2/calculate/phenoage` | [phenoage](api/longevity.md#phenoage) |
| `POST /v2/calculate/physical-activity-adherence` | [physical-activity-adherence](api/lifestyle.md#physical-activity-adherence) |
| `POST /v2/calculate/portion-conversion` | [portion-conversion](api/food.md#portion-conversion) |
| `POST /v2/calculate/pregnancy-dates` | [pregnancy-dates](api/prevention.md#pregnancy-dates) |
| `POST /v2/calculate/pressure-summary` | [pressure-summary](api/prevention.md#pressure-summary) |
| `POST /v2/calculate/protein-distribution` | [protein-distribution](api/diaries.md#protein-distribution) |
| `POST /v2/calculate/protein-panel` | [protein-panel](api/chemistry.md#protein-panel) |
| `POST /v2/calculate/protein-requirement` | [protein-requirement](api/diet.md#protein-requirement) |
| `POST /v2/calculate/qtc` | [qtc](api/cardiovascular.md#qtc) |
| `POST /v2/calculate/quicki` | [quicki](api/metabolism.md#quicki) |
| `POST /v2/calculate/recipe-nutrients` | [recipe-nutrients](api/food.md#recipe-nutrients) |
| `POST /v2/calculate/red-cell-indices` | [red-cell-indices](api/chemistry.md#red-cell-indices) |
| `POST /v2/calculate/reference-change` | [reference-change](api/trends.md#reference-change) |
| `POST /v2/calculate/reference-weight` | [reference-weight](api/anthropometry.md#reference-weight) |
| `POST /v2/calculate/resting-energy` | [resting-energy](api/energy.md#resting-energy) |
| `POST /v2/calculate/resting-energy-ffm` | [resting-energy-ffm](api/energy.md#resting-energy-ffm) |
| `POST /v2/calculate/rockport-vo2max` | [rockport-vo2max](api/recovery.md#rockport-vo2max) |
| `POST /v2/calculate/salt-sodium` | [salt-sodium](api/conversion.md#salt-sodium) |
| `POST /v2/calculate/serum-osmolality` | [serum-osmolality](api/chemistry.md#serum-osmolality) |
| `POST /v2/calculate/six-minute-walk` | [six-minute-walk](api/cardiovascular.md#six-minute-walk) |
| `POST /v2/calculate/sleep-duration` | [sleep-duration](api/recovery.md#sleep-duration) |
| `POST /v2/calculate/sleep-efficiency` | [sleep-efficiency](api/recovery.md#sleep-efficiency) |
| `POST /v2/calculate/sleep-midpoints` | [sleep-midpoints](api/recovery.md#sleep-midpoints) |
| `POST /v2/calculate/sleep-regularity-index` | [sleep-regularity-index](api/lifestyle.md#sleep-regularity-index) |
| `POST /v2/calculate/sleep-variability` | [sleep-variability](api/lifestyle.md#sleep-variability) |
| `POST /v2/calculate/supplement-exposure` | [supplement-exposure](api/assessment.md#supplement-exposure) |
| `POST /v2/calculate/supplement-schedule` | [supplement-schedule](api/diaries.md#supplement-schedule) |
| `POST /v2/calculate/sweat-rate` | [sweat-rate](api/recovery.md#sweat-rate) |
| `POST /v2/calculate/target-heart-rate` | [target-heart-rate](api/cardiovascular.md#target-heart-rate) |
| `POST /v2/calculate/tdee` | [tdee](api/energy.md#tdee) |
| `POST /v2/calculate/urine-acr` | [urine-acr](api/renal.md#urine-acr) |
| `POST /v2/calculate/verify-answer` | [verify-answer](api/agents.md#verify-answer) |
| `POST /v2/calculate/waist-ratios` | [waist-ratios](api/anthropometry.md#waist-ratios) |
| `POST /v2/calculate/weight-at-bmi` | [weight-at-bmi](api/prevention.md#weight-at-bmi) |
| `POST /v2/calculate/weight-for-age` | [weight-for-age](api/growth.md#weight-for-age) |
| `POST /v2/calculate/weight-for-length-height` | [weight-for-length-height](api/growth.md#weight-for-length-height) |
| `POST /v2/calculate/weight-trend` | [weight-trend](api/prevention.md#weight-trend) |
| `POST /v2/calculate/white-cell-differential` | [white-cell-differential](api/chemistry.md#white-cell-differential) |
| `POST /v2/calculate/who-diet-adherence` | [who-diet-adherence](api/diet.md#who-diet-adherence) |
