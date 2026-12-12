# HTTP API reference

Generated for BioMathKit 1.0.0rc6 from the registered methods and [OpenAPI](openapi.json).

The service has 56 HTTP operations, including 43 typed calculator endpoints. Start with the [calculator index](calculators.md), [usage guide](usage.md) or [MCP guide](mcp.md).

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

### GET `/v1/calculators`

Public. List the enabled methods. Filters combine by intersection. Age ranges are discovery hints. Each request still checks its own population and input requirements.

- `category` (query, string or null) Exact category, for example growth.
- `population` (query, string or null) Population name, for example adolescent or older_adult.
- `age_years` (query, number or null) Age in years, matched to the catalog age interval.
- `reference` (query, string or null) Exact source ID from /v1/references.

HTTP 200 · `application/json` · array of Record

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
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
| `references` | array of string | Yes | Source identifiers resolved by GET /v1/references. |

### GET `/v1/calculators/{calculator}`

Public. Read one method and its complete request and response JSON Schemas.

- `calculator` (path, string) Exact calculator ID from the catalog.

HTTP 200 · `application/json` · RecordDetail

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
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
| `references` | array of string | Yes | Source identifiers resolved by GET /v1/references. |
| `inputs` | Data | Yes | Input object or its JSON Schema in calculator discovery. |
| `outputs` | Data | Yes | JSON Schema of the full response envelope. |

### GET `/v1/references`

Public. Resolve scientific source IDs to URLs or bibliographic citations.

HTTP 200 · `application/json` · map of string

### GET `/v1/datasets`

Public. List reference files with availability, SHA-256 checksums and source URLs.

HTTP 200 · `application/json` · map of Dataset

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `available` | boolean | Yes | Whether this server has the reference file installed. |
| `sha256` | string | Yes | Expected SHA-256 of the normalized file. |
| `sources` | array of string | Yes | Upstream source URLs. |

### GET `/v1/activity-levels`

Public. Read the distinct FAO and DRI physical activity bands and age boundaries.

HTTP 200 · `application/json` · ActivityLevels

| Field | Type or choices | Required | Meaning and constraints |
|---|---|---|---|
| `fao` | AdultLevels | Yes | FAO adult activity levels. |
| `fao.calculator` | string | Yes | Registry ID used in /v1/calculate/{id}. |
| `fao.reference` | string | Yes | Source identifier for adult PAL. |
| `fao.min_age_years` | integer | Yes | Inclusive lower endpoint in years. |
| `fao.bands` | array of ActivityBand | Yes | Ordered activity levels. |
| `fao.bands[].category` | string | Yes | Activity label accepted by this method. |
| `fao.bands[].lower_inclusive` | number | Yes | Inclusive lower PAL bound. |
| `fao.bands[].upper` | number | Yes | Upper PAL bound. |
| `fao.bands[].upper_inclusive` | boolean | Yes | Whether the upper PAL bound is included. |
| `dri` | DriLevels | Yes | Dietary reference intake activity levels. |
| `dri.calculator` | string | Yes | Registry ID used in /v1/calculate/{id}. |
| `dri.reference` | string | Yes | Source identifier for age-specific PAL. |
| `dri.age_groups` | array of AgeGroup | Yes | Age-specific activity thresholds. |
| `dri.age_groups[].min_age_years` | integer | Yes | Inclusive lower endpoint in years. |
| `dri.age_groups[].max_age_years_exclusive` | integer | Yes | Exclusive age limit in years. |
| `dri.age_groups[].bands` | array of ActivityBand | Yes | Ordered activity levels. |
| `dri.age_groups[].bands[].category` | string | Yes | Activity label accepted by this method. |
| `dri.age_groups[].bands[].lower_inclusive` | number | Yes | Inclusive lower PAL bound. |
| `dri.age_groups[].bands[].upper` | number | Yes | Upper PAL bound. |
| `dri.age_groups[].bands[].upper_inclusive` | boolean | Yes | Whether the upper PAL bound is included. |

### GET `/v1/units`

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

### GET `/metrics`

Operator key. Read aggregate Prometheus metrics with an operator key. Disabled or unconfigured metrics return HTTP 404.

HTTP 200 · `text/plain` · string

### POST `/v1/batch`

Shared client key. Send an ordered JSON array. Each entry consumes one calculation. Invalid envelopes fail as a whole. A failed calculation inside a valid envelope returns an error in its original position.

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
| `POST /v1/calculate/ada-risk` | [ada-risk](api/metabolism.md#ada-risk) |
| `POST /v1/calculate/ankle-brachial-index` | [ankle-brachial-index](api/cardiovascular.md#ankle-brachial-index) |
| `POST /v1/calculate/aortic-valve-area` | [aortic-valve-area](api/cardiovascular.md#aortic-valve-area) |
| `POST /v1/calculate/blood-pressure` | [blood-pressure](api/cardiovascular.md#blood-pressure) |
| `POST /v1/calculate/bmi` | [bmi](api/anthropometry.md#bmi) |
| `POST /v1/calculate/bmi-for-age` | [bmi-for-age](api/growth.md#bmi-for-age) |
| `POST /v1/calculate/body-adiposity-index` | [body-adiposity-index](api/anthropometry.md#body-adiposity-index) |
| `POST /v1/calculate/body-fat` | [body-fat](api/anthropometry.md#body-fat) |
| `POST /v1/calculate/body-shape` | [body-shape](api/anthropometry.md#body-shape) |
| `POST /v1/calculate/body-surface-area` | [body-surface-area](api/anthropometry.md#body-surface-area) |
| `POST /v1/calculate/concentration` | [concentration](api/conversion.md#concentration) |
| `POST /v1/calculate/dietary-reference` | [dietary-reference](api/nutrition.md#dietary-reference) |
| `POST /v1/calculate/energy-requirement` | [energy-requirement](api/energy.md#energy-requirement) |
| `POST /v1/calculate/estimated-average-glucose` | [estimated-average-glucose](api/metabolism.md#estimated-average-glucose) |
| `POST /v1/calculate/fat-free-mass-index` | [fat-free-mass-index](api/anthropometry.md#fat-free-mass-index) |
| `POST /v1/calculate/findrisc` | [findrisc](api/metabolism.md#findrisc) |
| `POST /v1/calculate/frailty-index` | [frailty-index](api/longevity.md#frailty-index) |
| `POST /v1/calculate/framingham-cvd` | [framingham-cvd](api/cardiovascular.md#framingham-cvd) |
| `POST /v1/calculate/free-sugars` | [free-sugars](api/nutrition.md#free-sugars) |
| `POST /v1/calculate/friedewald` | [friedewald](api/metabolism.md#friedewald) |
| `POST /v1/calculate/head-circumference-for-age` | [head-circumference-for-age](api/growth.md#head-circumference-for-age) |
| `POST /v1/calculate/heart-rate-variability` | [heart-rate-variability](api/cardiovascular.md#heart-rate-variability) |
| `POST /v1/calculate/height-for-age` | [height-for-age](api/growth.md#height-for-age) |
| `POST /v1/calculate/homa1` | [homa1](api/metabolism.md#homa1) |
| `POST /v1/calculate/kdm` | [kdm](api/longevity.md#kdm) |
| `POST /v1/calculate/lean-body-mass` | [lean-body-mass](api/anthropometry.md#lean-body-mass) |
| `POST /v1/calculate/lipid-panel` | [lipid-panel](api/metabolism.md#lipid-panel) |
| `POST /v1/calculate/lipid-ratios` | [lipid-ratios](api/metabolism.md#lipid-ratios) |
| `POST /v1/calculate/macronutrients` | [macronutrients](api/nutrition.md#macronutrients) |
| `POST /v1/calculate/meal-energy` | [meal-energy](api/nutrition.md#meal-energy) |
| `POST /v1/calculate/metabolic-criteria` | [metabolic-criteria](api/metabolism.md#metabolic-criteria) |
| `POST /v1/calculate/phenoage` | [phenoage](api/longevity.md#phenoage) |
| `POST /v1/calculate/qtc` | [qtc](api/cardiovascular.md#qtc) |
| `POST /v1/calculate/quicki` | [quicki](api/metabolism.md#quicki) |
| `POST /v1/calculate/reference-weight` | [reference-weight](api/anthropometry.md#reference-weight) |
| `POST /v1/calculate/resting-energy` | [resting-energy](api/energy.md#resting-energy) |
| `POST /v1/calculate/salt-sodium` | [salt-sodium](api/conversion.md#salt-sodium) |
| `POST /v1/calculate/six-minute-walk` | [six-minute-walk](api/cardiovascular.md#six-minute-walk) |
| `POST /v1/calculate/target-heart-rate` | [target-heart-rate](api/cardiovascular.md#target-heart-rate) |
| `POST /v1/calculate/tdee` | [tdee](api/energy.md#tdee) |
| `POST /v1/calculate/waist-ratios` | [waist-ratios](api/anthropometry.md#waist-ratios) |
| `POST /v1/calculate/weight-for-age` | [weight-for-age](api/growth.md#weight-for-age) |
| `POST /v1/calculate/weight-for-length-height` | [weight-for-length-height](api/growth.md#weight-for-length-height) |
