# Using BioMathKit

[Live demo](https://biomathkit.com/demo) · [Calculator index](calculators.md) · [HTTP API](api.md) · [MCP](mcp.md) · [Operations](operations.md)

Explore [three worked examples in the notebook](../examples/biomathkit-tour.ipynb) or go straight to [LDL estimates](api/metabolism.md#lipid-panel), [meal totals](api/food.md#meal-nutrients) or [bedtimes across midnight](api/lifestyle.md#sleep-variability). All three run with the base installation.

## Local tools on Windows and Mac

Follow [the installation guide](mcp.md#install-once) for PowerShell and Terminal commands, including time-zone support. The same setup works for the CLI, a local HTTP API and [AI agent connections](mcp.md#codex). Use the [Python library instructions](../README.md#python-library) to import BioMathKit in an existing project.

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
curl -fsS 'http://127.0.0.1:8000/v2/calculators?category=growth&age_years=11'
curl -fsS http://127.0.0.1:8000/v2/calculators/bmi-for-age
curl -fsS http://127.0.0.1:8000/v2/activity-levels
```

Use the exact field names and units in the [reference](api.md). Omit optional measurements you do not have. An unknown property, an unsupported age or a string in a numeric field can return HTTP 422. For a shared service supply the client bearer header over HTTPS. See [server configuration](../deploy/README.md).

## Batch requests

Send one JSON array to POST /v2/batch with between 1 and 100 items by default. Each item must have a string calculator ID and an inputs object. A bad envelope returns HTTP 422. The application charges each accepted entry against the rate budget, including invalid calculations.

```json
[{"calculator":"qtc","inputs":{"qt_ms":410,"rr_ms":1000}},{"calculator":"qtc","inputs":{}}]
```

This request returns HTTP 200. Its first entry contains four QT corrections of 410 ms. Its second entry contains `{"error":{"code":"invalid_inputs"}}`. An unknown ID produces `unknown_calculator`. Preserve the original list positions when reconciling results.

## Reproduce a result

Keep the method ID, method version, reference IDs, build revision and applicable dataset checksums with your own test fixtures. Round at display time. GET /version identifies the build, GET /v2/datasets reports SHA-256 values and GET /v2/references resolves citations.

## Evidence and quality

Every successful result carries `calculator`, `method`, `method_version`, `result`, `evidence`, `quality` `warnings` and `notes`. Source IDs are in `evidence.references`. The `evidence.datasets` map records only reference files read by that calculation, including cached reads. Save your supplied measurement values, assumptions and provenance alongside this record.

### When to show a warning

Both message arrays are always present in the structured response. When presenting results in prose, skip empty sections.

| Field | When it matters | Example |
|---|---|---|
| `warnings` | A specific problem affects what can be reported or interpreted. | A nutrient total is incomplete, a conversion is unavailable or a reported number differs from the original calculation. |
| `notes` | An assumption or estimate helps explain the answer. | A portion was estimated, or a method assumes a resting energy expenditure of one MET. |
| `limitations` | Check general applicability when choosing a calculator. | Read the method record returned by `GET /v2/calculators/{id}`, `biomathkit describe` or MCP discovery. |

For a creatinine conversion from 1.1 mg/dL to 97.24 µmol/L, both lists are empty. A bound such as `<` must stay attached to the value. Treat a null value as unavailable. Check the structured `issue`, `issues`, `quality` and method-specific status fields even when a summary omits a section. A successful calculation does not establish clinical safety.

When verifying an answer, the result preserves `original_warnings` and `original_notes`. The top-level lists also carry these messages. A comparison failure adds a warning explaining the mismatch. Display each message once.

The [nutrient catalog](nutrients.md) defines accepted composition keys. Check [the worked food examples](audit.md) before interpreting a partial total. The [evidence registry](evidence.json) identifies the expected example field and comparison tolerance for each method.

For larger requests pipe one JSON object into the CLI. This example uses synthetic data.

```sh
printf '%s' '{"weight_g":150,"basis":"per_100g","nutrients":{"energy_kcal":296}}' | biomathkit calculate food-portion --stdin
```

Include at most one optimizer call in an HTTP batch. The Python package requires the optimization extra for solver requests. A missing or busy solver returns HTTP 503 with `solver_unavailable` or the corresponding per-item error. An infeasible set of constraints is a mathematical result with status `infeasible` and no allocation.
