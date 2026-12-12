<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/wordmark-dark.svg">
    <img src="docs/brand/wordmark-light.svg" alt="BioMathKit" width="460">
  </picture>
</p>

<p align="center"><strong>Health calculations you can run locally and trace back to the equation.</strong></p>

Imagine you’re importing two cholesterol reports. The total cholesterol, HDL and triglycerides match, but the LDL numbers differ. Before you spend an afternoon debugging your importer, check which equation each lab used.

Here’s what BioMathKit returns for one synthetic fasting sample with total cholesterol of 250, HDL of 40 and triglycerides of 300, all in mg/dL.

| Equation | Estimated LDL in mg/dL |
|---|---:|
| Martin–Hopkins | 163.85 |
| Sampson–NIH | 154.18 |
| Friedewald | 150.00 |

The sample stayed the same. Changing one argument made the difference. [Try the example](#compare-the-equations) or read the [equations and their limits](docs/api/metabolism.md#lipid-panel).

BioMathKit puts 43 calculations behind a Python library, an HTTP API, a command line and an MCP server. Each answer includes the method revision, references and limitations. The scientific code and tables run offline. You can use the library without starting a server.

[Documentation site](https://tar1na.github.io/biomathkit/) · [Quick start](#quick-start) · [HTTP reference](docs/api.md) · [Calculator index](docs/calculators.md) · [MCP](docs/mcp.md) · [Deployment](deploy/README.md)

CDC BMI-for-age and the equation-based calculations work immediately. WHO growth, blood pressure below age 13 and dietary reference lookups need [optional reference files](docs/methods.md#optional-reference-files). The library never downloads them in the background.

## Quick start

**BioMathKit 1.0.0 is for research and education.** The calculations have automated test coverage and published references. They have not undergone independent scientific review or clinical validation. Use synthetic data to explore the API. The results cannot diagnose a condition or recommend treatment.

### Run locally with Docker

From the repository root on Linux with Docker Compose, run

```sh
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:8000/v1/calculate/bmi \
  -H 'Content-Type: application/json' \
  -d '{"age_years":35,"height_cm":175,"weight_kg":70}'
```

```json
{
  "calculator": "bmi",
  "method": "quetelet",
  "method_version": "1.0.0",
  "references": ["cdc-adult"],
  "result": {"bmi_kg_m2": 22.857142857142858, "category": "normal"},
  "warnings": ["CDC adult categories from age 20. Use bmi-for-age for younger people."]
}
```

The local profile binds to loopback. Open [Swagger UI](http://127.0.0.1:8000/docs) or [ReDoc](http://127.0.0.1:8000/redoc). For shared access use the [HTTPS setup with Caddy and API keys](deploy/README.md#shared-https-with-caddy).

### Install from this checkout

Use Python 3.12 through 3.14 on Linux or macOS. In a virtual environment, install the library and optional transports with

```sh
python -m pip install ".[api,mcp]"
biomathkit verify
biomathkit calculate bmi --age-years 35 --height-cm 175 --weight-kg 70
```

Use `python -m pip install .` for the library alone. To start the HTTP server without Docker, run `biomathkit serve` with the API extra installed.

### Install a published version

Choose one of these installation commands. The first installs the library in your current environment. The other two give the command line its own environment.

```sh
python -m pip install biomathkit
pipx install "biomathkit[api,mcp]"
uv tool install "biomathkit[api,mcp]"
```

## Compare the equations

```python
from biomathkit import calculate

panel = dict(total_cholesterol_mg_dl=250, hdl_mg_dl=40)
print(calculate("lipid-panel", **panel)["result"]["non_hdl_mg_dl"])

for equation in ("martin-hopkins", "sampson", "friedewald"):
    answer = calculate(
        "lipid-panel",
        **panel,
        fasting=True,
        triglycerides_mg_dl=300,
        equation=equation,
    )
    print(equation, round(answer["result"]["ldl_mg_dl"], 2))
```

The first call returns 210 mg/dL for non-HDL cholesterol. It needs only two measurements. The three LDL estimates use the same input units and retain full precision until you round them for display.

## More examples

### Compare a measurement with a growth reference

A child’s BMI needs a reference for age and sex. This example uses a synthetic 11-year-old and the CDC 2022 reference.

```python
from biomathkit import calculate

answer = calculate(
    "bmi-for-age",
    sex="female",
    reference="cdc-2022",
    age_months=132,
    weight_kg=36,
    height_cm=145,
)
print(round(answer["result"]["percentile"], 1))
```

The result is the 44.8th percentile. See [growth methods](docs/api/growth.md) for age limits, supported measurements and the optional WHO references.

Source: CDC/NCHS. The [2022 extended BMI data](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm) are freely available. Use of these data and links implies no endorsement by CDC, ATSDR, HHS or the U.S. Government.

### Go from energy to nutrient ranges

```python
from biomathkit import calculate

energy = calculate(
    "energy-requirement",
    age_years=32,
    sex="female",
    height_cm=168,
    weight_kg=64,
    activity="active",
)["result"]["kcal_day"]
nutrients = calculate(
    "dietary-reference",
    age_years=32,
    sex="female",
    energy_kcal=energy,
)["result"]
print(nutrients["amdr_grams_day"]["carbohydrate"])
```

The two daily amounts are the lower and upper ends of the reference range. See the [energy equations](docs/api/energy.md) and [nutrition reference](docs/api/nutrition.md) for life-stage differences.

### Request two heart-rate ranges

```sh
curl -fsS http://127.0.0.1:8000/v1/calculate/target-heart-rate \
  -H 'Content-Type: application/json' \
  -d '{"age_years":40,"resting_bpm":60,"measured_max_bpm":190,"basis":"reserve","zones":[{"lower_percent":50,"upper_percent":70},{"lower_percent":70,"upper_percent":85}]}'
```

For this example the two ranges are 125–151 and 151–170.5 beats/min. The caller chooses the percentages. Read [how the basis changes the result](docs/api/cardiovascular.md#target-heart-rate).

### Explore biological age

```python
from biomathkit import calculate

age = calculate(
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
print(round(age["result"]["phenoage_years"], 2))
```

This blood chemistry example uses CRP in mg/dL. [PhenoAge and KDM](docs/api/longevity.md) use different inputs and assumptions.

### Send a batch

```sh
curl -fsS http://127.0.0.1:8000/v1/batch \
  -H 'Content-Type: application/json' \
  -d '[{"calculator":"bmi","inputs":{"age_years":35,"weight_kg":70,"height_cm":175}},{"calculator":"qtc","inputs":{"qt_ms":410,"rr_ms":1000}}]'
```

Check each result in order. A valid batch can contain a mix of answers and errors. See [batch requests](docs/usage.md#batch-requests) and the [TypeScript example](examples/client.ts).

### Connect an AI agent

With the MCP extra installed, point a local MCP client at the executable and pass the following arguments.

```json
{"mcpServers":{"biomathkit":{"command":"biomathkit","args":["mcp"]}}}
```

Try asking the client to call `lipid_panel` with synthetic total cholesterol of 250 and HDL of 40 mg/dL. The [MCP guide](docs/mcp.md) explains tool names, the inputs object and remote authentication.

## Documentation

- [HTTP API](docs/api.md) · [All calculators](docs/calculators.md) · [OpenAPI](docs/openapi.json)
- [How to use BioMathKit](docs/usage.md) · [Operations](docs/operations.md) · [Deployment](deploy/README.md)
- [Scientific methods](docs/methods.md) · [Sources](docs/references.md) · [Migration register](docs/audit.md)
- [Release notes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Open `docs/index.html` in a browser to explore the examples offline. The static catalog contains synthetic data. Interactive server documentation loads external UI assets. Calculations themselves make no external calls. Keep real measurements out of shell history, screenshots, issue reports and untrusted AI clients.

Copyright © 2026 Teemu Arina. BioMathKit code is licensed under [AGPL-3.0-only](LICENSE). See [third-party notices](THIRD_PARTY.md) and the server’s `/source` route.
