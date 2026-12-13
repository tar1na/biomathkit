<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/wordmark-dark.svg">
    <img src="docs/brand/wordmark-light.svg" alt="BioMathKit" width="460">
  </picture>
</p>

<p align="center"><strong>Health calculations you can run locally and trace back to the equation.</strong></p>

[Quick start](#quick-start) · [2.0 documentation](https://tar1na.github.io/biomathkit/v2/) · [74 calculators](docs/calculators.md) · [Methods](docs/methods.md) · [HTTP API](docs/api.md) · [MCP](docs/mcp.md)

**2.0.0rc2 · Research preview.** The HTTP API uses `/v2`. This checkout includes nutrient, recipe, diet quality, wearable and meal planning calculations. Start with the [input guide](docs/audit.md) or [reference checks](docs/verification.md).

## One lipid panel, three LDL estimates

A lab reports an estimated LDL cholesterol of **150 mg/dL**. Can I reproduce that number from the rest of the report?

Take one synthetic fasting sample with total cholesterol of 250, HDL of 40 and triglycerides of 300, all in mg/dL. Here’s what BioMathKit returns.

| Equation | Estimated LDL (mg/dL) |
|---|---:|
| Martin–Hopkins | 163.85 |
| Sampson–NIH | 154.18 |
| Friedewald | 150.00 |

Friedewald reproduces the lab’s estimate. Martin–Hopkins gives me **13.85 mg/dL more** from the same three measurements. That’s why I save the equation in my spreadsheet right next to the result.

If I leave out the equation, BioMathKit still calculates non-HDL cholesterol (210 mg/dL here). It leaves LDL empty until I choose a method.

BioMathKit is an offline Python library with 74 health calculators. Each result includes the method, its revision, reference IDs and any warnings. You can also use the command line, HTTP API or MCP.

> **For research and education.** BioMathKit has automated tests. It hasn’t undergone independent scientific review or clinical validation. The examples use synthetic data. Results can’t diagnose a condition or recommend treatment.

## Quick start

Use Python 3.12–3.14 on Linux or macOS. In a virtual environment, explicitly select the preview to use this guide. Unpinned stable installs use the 1.x API.

```sh
python -m pip install "biomathkit==2.0.0rc2"
biomathkit verify
```

For meal planning, install `python -m pip install "biomathkit[optimization]==2.0.0rc2"`. The [published package](https://pypi.org/project/biomathkit/) and [documentation site](https://tar1na.github.io/biomathkit/) track stable releases.

### Sum a meal even when some values are unknown

```python
from biomathkit import calculate

answer = calculate(
    "meal-nutrients",
    items=[
        {
            "id": "a",
            "weight_g": 150,
            "basis": "per_100g",
            "nutrients": {"energy_kcal": 160, "fiber_g": 4},
        },
        {"id": "b", "weight_g": 50, "basis": "consumed", "nutrients": {"energy_kcal": 60}},
    ],
)
print(answer["result"]["amounts"])
print(answer["quality"]["missing_inputs"])
```

The two portions supply 300 kcal. The first provides 6 g of fiber. The second has no fiber entry, so the meal’s fiber total is null. The response preserves the known 6 g separately. Run `biomathkit nutrients` for the supported units.

### Compare the equations

```python
from biomathkit import calculate

panel = {
    "total_cholesterol_mg_dl": 250,
    "hdl_mg_dl": 40,
    "triglycerides_mg_dl": 300,
    "fasting": True,
}

for equation in ("martin-hopkins", "sampson", "friedewald"):
    answer = calculate("lipid-panel", equation=equation, **panel)
    result = answer["result"]
    print(f"{result['equation']} {result['ldl_mg_dl']:.2f}")

without_equation = calculate("lipid-panel", **panel)["result"]
print(without_equation["non_hdl_mg_dl"], without_equation["ldl_mg_dl"])
```

```text
martin-hopkins 163.85
sampson 154.18
friedewald 150.00
210.0 None
```

All three estimates have `"method": "lipid-panel"`. Save **`answer["result"]["equation"]`** alongside the unrounded result and `answer["method_version"]` to tell them apart.

[How the equations differ](docs/api/metabolism.md#lipid-panel) · [What to save to reproduce a result](docs/usage.md#reproduce-a-result)

### Inspect a method from the command line

```sh
biomathkit describe lipid-panel
biomathkit list --population adolescent
biomathkit verify
```

On a fresh install of 2.0.0rc2, `74 contracts and 2/13 datasets verified` means the check passed. The contracts describe the inputs and outputs of all 74 calculators. The package includes the CDC BMI-for-age reference and USDA cooking retention factors.

## What can I calculate?

| Area | Examples |
|---|---|
| [Food](docs/api/food.md) | Portions, cooking yield, recipes, missing nutrients and food swaps |
| [Assessment](docs/api/assessment.md) | Intake comparisons and supplement exposure |
| [Diet](docs/api/diet.md) | HEI, regional comparisons, caffeine and protein |
| [Lifestyle](docs/api/lifestyle.md) | Sleep, activity, glucose and intake summaries |
| [Optimization](docs/api/optimization.md) | Constrained diet and meal plans |
| [Metabolism](docs/api/metabolism.md) | LDL estimates, HOMA1, QUICKI, ADA and FINDRISC scores |
| [Growth](docs/api/growth.md) | BMI, height, weight and head circumference for age |
| [Cardiovascular](docs/api/cardiovascular.md) | Heart rate variability, QT correction, blood pressure categories |
| [Longevity](docs/api/longevity.md) | Blood-based PhenoAge, Klemera–Doubal method, frailty index |
| [Body measurements](docs/api/anthropometry.md) | BMI, body surface area, waist ratios and body composition estimates |
| [Energy](docs/api/energy.md) | Resting energy, daily expenditure and energy requirements |
| [Nutrition](docs/api/nutrition.md) | Meal energy, macronutrient amounts and dietary reference values |
| [Unit conversions](docs/api/conversion.md) | Glucose and other blood markers, salt and sodium |

**Which files do I need?** The quick start runs with the bundled data. WHO growth, blood pressure for ages 1–12 and dietary reference values need [additional files](docs/methods.md#optional-reference-files). If a file is missing, Python raises `DatasetUnavailable`. BioMathKit never downloads a table or substitutes another reference.

**Source: CDC/NCHS.** The [2022 extended BMI data](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm) are freely available. Use of these data and links implies no endorsement by CDC, ATSDR, HHS or the U.S. Government.

## More examples

Expand an example to see the inputs, the Python code and the result.

<details>
<summary>BMI for age · Which growth reference did you use?</summary>

This example uses the CDC 2022 reference and an age of 132 months.

```python
from biomathkit import calculate

answer = calculate(
    "bmi-for-age",
    reference="cdc-2022",
    sex="female",
    age_months=132,
    height_cm=145,
    weight_kg=36,
)
print(round(answer["result"]["percentile"], 1))
```

The result is the **44.8th percentile**. Save the reference name alongside it. [Growth methods and age limits](docs/api/growth.md)

</details>

<details>
<summary>PhenoAge · What unit does the equation expect for CRP?</summary>

Check the unit for C-reactive protein. For this equation, 1 mg/L goes in as `crp_mg_dl=0.1`.

```python
from biomathkit import calculate

answer = calculate(
    "phenoage",
    age_years=50,
    albumin_g_l=43,
    creatinine_umol_l=80,
    glucose_mmol_l=5,
    crp_mg_dl=0.1,
    lymphocytes_percent=30,
    mcv_fl=90,
    rdw_percent=13,
    alkaline_phosphatase_u_l=70,
    wbc_10e9_l=6,
)
print(round(answer["result"]["phenoage_years"], 2))
```

The [blood chemistry model](docs/api/longevity.md#phenoage) returns **42.63 years** for these synthetic inputs. That estimate alone can’t tell you how fast someone is aging.

</details>

<details>
<summary>Daily energy needs · Why save the method version too?</summary>

```python
from biomathkit import calculate

answer = calculate(
    "energy-requirement",
    age_years=32,
    sex="female",
    height_cm=168,
    weight_kg=64,
    activity="active",
)
print(answer["method"], answer["method_version"], answer["result"]["kcal_day"])
```

The output is `dri-2023 1.1.0 2374.41`. Here the **package version is 2.0.0rc2** and the **method revision is 1.1.0**. The last number is the estimated energy requirement in kcal/day.

For macronutrient ranges, pass that estimate to [dietary-reference](docs/api/nutrition.md#dietary-reference) as `energy_kcal`. This additional step requires [the optional `dri.json` file](docs/methods.md#optional-reference-files).

</details>

## Use the HTTP API

From the v2 checkout on Linux, start the server with Docker Compose. The [release](https://github.com/tar1na/biomathkit/releases/tag/v2.0.0rc2) includes the tested deployment kit for AMD64 and ARM64.

```sh
docker compose up -d --build --wait
```

For a Python server, run `python -m pip install "biomathkit[api]==2.0.0rc2"` and then `biomathkit serve`.

### Inspect a complete response

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/bmi \
  -H 'Content-Type: application/json' \
  -d '{"age_years":35,"height_cm":175,"weight_kg":70}'
```

```json
{
  "calculator": "bmi",
  "method": "quetelet",
  "method_version": "1.0.0",
  "result": {
    "bmi_kg_m2": 22.857142857142858,
    "category": "normal"
  },
  "warnings": [
    "CDC adult categories from age 20. Use bmi-for-age for younger people."
  ],
  "evidence": {
    "type": "published_equation",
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

The warning tells you where the method applies. The reference ID points to [the source for those categories](docs/references.md#cdc-adult).

<details>
<summary>Calculate two heart rate ranges</summary>

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/target-heart-rate \
  -H 'Content-Type: application/json' \
  -d '{"age_years":40,"resting_bpm":60,"measured_max_bpm":190,"basis":"reserve","zones":[{"lower_percent":50,"upper_percent":70},{"lower_percent":70,"upper_percent":85}]}'
```

The two ranges are **125–151** and **151–170.5 beats/min**. The caller chooses the percentages. [How the basis changes the result](docs/api/cardiovascular.md#target-heart-rate)

</details>

<details>
<summary>Send two calculations in one request</summary>

```sh
curl -fsS http://127.0.0.1:8000/v2/batch \
  -H 'Content-Type: application/json' \
  -d '[{"calculator":"bmi","inputs":{"age_years":35,"weight_kg":70,"height_cm":175}},{"calculator":"qtc","inputs":{"qt_ms":410,"rr_ms":1000}}]'
```

Results follow the input order. Check each entry for errors, even when the server returns HTTP 200. See [batch requests](docs/usage.md#batch-requests) and the [TypeScript example](examples/client.ts).

</details>

The local Compose setup binds to `127.0.0.1:8000`. Explore [Swagger UI](http://127.0.0.1:8000/docs) or [ReDoc](http://127.0.0.1:8000/redoc). For shared access, follow the [HTTPS and API key setup](deploy/README.md#shared-https-with-caddy).

## Connect an AI agent

Run `python -m pip install "biomathkit[mcp]==2.0.0rc2"` in your virtual environment. Add this configuration to your MCP client, using the full path to `biomathkit` if needed.

```json
{
  "mcpServers": {
    "biomathkit": {"command": "biomathkit", "args": ["mcp"]}
  }
}
```

Try this prompt with the [local MCP tools](docs/mcp.md).

> Call `lipid_panel` three times with the same synthetic fasting sample. Total cholesterol is 250, HDL is 40 and triglycerides are 300, all in mg/dL. Use `martin-hopkins`, `sampson` and `friedewald` in turn. Show the estimated LDL, equation and method version for each call. Include the warnings from the tool.

Local MCP tools call Python directly. Your AI client or model provider may still store prompts and tool calls. Keep personal measurements out of prompts, issues, screenshots and shell history.

## Documentation

- [Calculator index](docs/calculators.md) · [Method notes](docs/methods.md) · [Sources](docs/references.md)
- [Usage guide](docs/usage.md) · [HTTP API](docs/api.md) · [OpenAPI](docs/openapi.json) · [MCP](docs/mcp.md)
- [Deployment](deploy/README.md) · [Operations](docs/operations.md) · [Nutrient and planning guide](docs/audit.md)
- [Release notes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Open `docs/index.html` to explore the catalog offline. Interactive API docs load external assets. The calculations make no network requests.

Copyright © 2026 Teemu Arina. BioMathKit code is licensed under [AGPL-3.0-only](LICENSE). See [third-party notices](THIRD_PARTY.md) and the server’s `/source` route.
