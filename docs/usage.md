# Using BioMathKit

[Calculator index](calculators.md) · [HTTP API](api.md) · [MCP](mcp.md) · [Operations](operations.md)

## Choose an interface

Python calls run in your own process. Install the base wheel to call `calculate` and inspect `REGISTRY`. Use the API extra for a long-running HTTP service. Use the MCP extra to run an agent tool process. The [README](../README.md) shows how to install each option.

The same calculation ID works across these interfaces. MCP replaces hyphens with underscores. On the CLI replace underscores in input names with hyphens and supply JSON for arrays, booleans and objects.

```sh
biomathkit list --population adolescent
biomathkit describe bmi-for-age
biomathkit calculate concentration --analyte glucose --value 100 --unit mg/dL
```

## Discover a method

The public catalog returns calculator IDs, age intervals, categories, revisions and reference IDs. Filters intersect. A matching age is an initial check. Individual methods may also require a specific reference, measurement protocol, life stage or other input.

```sh
curl -fsS 'http://127.0.0.1:8000/v1/calculators?category=growth&age_years=11'
curl -fsS http://127.0.0.1:8000/v1/calculators/bmi-for-age
curl -fsS http://127.0.0.1:8000/v1/activity-levels
```

Use the exact field names and units in the [reference](api.md). Omit optional measurements you do not have. An unknown property, an unsupported age or a string in a numeric field can return HTTP 422. For a shared service supply the client bearer header over HTTPS. See [server configuration](../deploy/README.md).

## Batch requests

Send one JSON array to POST /v1/batch with between 1 and 100 items by default. Each item must have a string calculator ID and an inputs object. A bad envelope returns HTTP 422. The application charges each accepted entry against the rate budget, including invalid calculations.

```json
[{"calculator":"qtc","inputs":{"qt_ms":410,"rr_ms":1000}},{"calculator":"qtc","inputs":{}}]
```

This request returns HTTP 200. Its first entry contains four QT corrections of 410 ms. Its second entry contains `{"error":{"code":"invalid_inputs"}}`. An unknown ID produces `unknown_calculator`. Preserve the original list positions when reconciling results.

## Reproduce a result

Keep the method ID, method version, reference IDs, build revision and applicable dataset checksums with your own test fixtures. Round at display time. GET /version identifies the build, GET /v1/datasets reports SHA-256 values and GET /v1/references resolves citations.
