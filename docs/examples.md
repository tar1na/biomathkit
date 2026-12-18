# Worked examples

[Live demo](https://biomathkit.com/demo) · [Notebook](../examples/biomathkit-tour.ipynb) · [Usage guide](usage.md) · [Calculator index](calculators.md)

Each example uses synthetic data. Install the [Python library](../README.md#python-library) first. For a first example, compare [three LDL estimates from one lipid panel](../README.md#compare-the-equations).

## What changed in my daily routine?

Suppose you slept 6, 8 and 6.5 hours on three recorded days and missed a night of tracking. How far below the age-specific minimum were the short nights? A long night can hide them in an average.

```python
from biomathkit import calculate

sleep = calculate("sleep-duration", age_years=35, daily_hours=[6, 8, None, 6.5])
print(sleep["result"]["observed_days"], sleep["result"]["shortfall_hours"])
```

This returns `3 1.5`. The unrecorded night stays missing. The shortfall describes the recorded nights only. You can also compare two food diaries, count protein by meal, check overlapping supplements or track changes in weight and home blood pressure. [Try the preventive examples](prevention.md).

## Check a lab report before the AI explains it

A report says CRP is below 0.5 mg/L. What should the AI say in mg/dL?

```python
from biomathkit import calculate

answer = calculate(
    "lab-conversion", analyte="crp", value=0.5, comparator="<", unit="mg/L", target="mg/dL"
)
row = answer["result"]["observation"]
print(row["comparator"], row["value"], row["unit"])
# < 0.05 mg/dL
```

The less-than sign matters. The lab reported a bound. Treating 0.05 as a measured value would change the meaning of the result.

The [lab guide](laboratory.md) covers 58 measurement identifiers, mixed-unit panels, age-specific kidney equations and how to preserve missing values. Use `verify-answer` to check a number before an agent sends it.

```python
inputs = dict(
    total_cholesterol_mg_dl=241,
    hdl_mg_dl=67,
    triglycerides_mg_dl=359,
    fasting=True,
    equation="martin-hopkins",
)
check = calculate(
    "verify-answer",
    calculator="lipid-panel",
    inputs=inputs,
    field="martin_factor",
    reported_value=6.9,
    reported_unit="1",
)
print(check["result"]["expected"], check["result"]["reason"])
# 7.0 numeric_mismatch
```

The verifier recomputes the original equation. It can catch a reporting mistake even when the agent made a successful tool call. Always check the source measurements and choice of method too. The [200-question laboratory benchmark](https://github.com/tar1na/biomathkit/tree/main/benchmarks/laboratory) has an offline replay. An [earlier LDL test](https://github.com/tar1na/biomathkit/blob/v2.0.2/benchmarks/calculations/results.md#q48--laboratory) shows why this matters. BioMathKit returned 7.0 and Claude reported 6.9.

## What happens when a label leaves fiber blank?

[![Changing a blank fiber field to zero makes the total 6 g. With 2 g reported, the total is 8 g.](brand/example-meal.svg)](https://tar1na.github.io/biomathkit/#meal-nutrients)

Item A supplies 4 g of fiber per 100 g and weighs 150 g. Item B has 60 kcal **for the entire portion**. Change one field on the second label.

```python
from biomathkit import calculate

for label in ({}, {"fiber_g": 0}, {"fiber_g": 2}):
    answer = calculate(
        "meal-nutrients",
        items=[
            {
                "id": "a",
                "weight_g": 150,
                "basis": "per_100g",
                "nutrients": {"energy_kcal": 160, "fiber_g": 4},
            },
            {"id": "b", "weight_g": 50, "basis": "consumed", "nutrients": {"energy_kcal": 60, **label}},
        ],
    )
    result = answer["result"]
    print(
        result["amounts"]["energy_kcal"],
        result["amounts"]["fiber_g"],
        answer["quality"]["missing_inputs"],
    )
```

```text
300.0 None ['b/fiber_g']
300.0 6.0 []
300.0 8.0 []
```

In the first meal, `result["known"]["fiber_g"]` still holds the 6 g we can account for. If you’re building a food log, show that subtotal and flag the missing label. Run `biomathkit nutrients` to see the accepted units.

## How far apart are two bedtimes across midnight?

[![Bedtimes of 23:50 and 00:10 are 20 minutes apart on the clock. Linear standard deviation is 710 minutes and circular standard deviation is about 10 minutes.](brand/example-sleep.svg)](https://tar1na.github.io/biomathkit/#sleep-variability)

On two consecutive nights in Tallinn, sleep starts at 23:50 and 00:10. Here’s why a sleep dashboard needs circular statistics.

```python
from statistics import pstdev
from biomathkit import calculate

sleep = calculate(
    "sleep-variability",
    timezone="Europe/Tallinn",
    episodes=[
        {"start": "2026-12-01T23:50:00+02:00", "end": "2026-12-02T07:50:00+02:00"},
        {"start": "2026-12-03T00:10:00+02:00", "end": "2026-12-03T08:10:00+02:00"},
    ],
)
print(pstdev([23 * 60 + 50, 10]))
print(round(60 * sleep["result"]["onset_sd_hours"], 1))
```

The linear calculation puts the two times at opposite ends of a day. On a clock they’re 20 minutes apart, with a circular standard deviation of about 10 minutes. These two nights illustrate the arithmetic only.

## Inspect a method from the command line

```sh
biomathkit describe lipid-panel
biomathkit list --population adolescent
biomathkit verify
```

[Check the food arithmetic](verification.md) against 22,043 USDA portions and 709 Nutrition5k dishes. These comparisons use supplied weights and nutrient values. They can’t establish that a food was identified or weighed correctly.

## More examples

Expand an example for inputs and runnable Python. Every example on this page uses the base package.

<details>
<summary>Compare two portions with the same energy</summary>

The original portion contains 300 kcal. How many grams of an alternative would give the same energy, and how much would protein change?

```python
from biomathkit import calculate

swap = calculate(
    "food-substitution",
    comparison="equal_energy",
    original=dict(
        id="a", weight_g=200, basis="per_100g", nutrients={"energy_kcal": 150, "protein_g": 5}
    ),
    alternative=dict(
        id="b", weight_g=100, basis="per_100g", nutrients={"energy_kcal": 100, "protein_g": 10}
    ),
)["result"]
print(swap["alternative_g"], swap["changes"]["protein_g"])
```

The replacement weighs **300 g** and supplies **20 g more protein**. [Food substitution](api/food.md#food-substitution) also supports equal weights and the portions as supplied.

</details>

<details>
<summary>Find the retained amount per serving after cooking</summary>

```python
from biomathkit import calculate

recipe = calculate(
    "recipe-nutrients",
    cooked_g=250,
    servings=2,
    items=[
        dict(
            id="base",
            weight_g=300,
            basis="per_100g",
            preparation="raw",
            nutrients={"vitamin_c_mg": 40},
            retention={"vitamin_c_mg": 0.75},
        ),
        dict(
            id="finish",
            weight_g=10,
            basis="consumed",
            preparation="as_served",
            nutrients={"vitamin_c_mg": 2},
        ),
    ],
)["result"]
print(recipe["per_serving"]["vitamin_c_mg"])
```

The base contributes 90 mg after cooking and the finish adds 2 mg. Each serving contains **46 mg**. The 75% retention fraction is synthetic. For a documented preparation, choose an applicable [USDA code](retention.md).

</details>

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

The result is the **44.8th percentile**. Save the reference name alongside it. [Growth methods and age limits](api/growth.md)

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

The [blood chemistry model](api/longevity.md#phenoage) returns **42.63 years** for these synthetic inputs. That estimate alone can’t tell you how fast someone is aging.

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

The output is `dri-2023 1.1.0 2374.41`. With the stable installation the **package version is 3.0.2** and the **method revision is 1.1.0**. The last number is the estimated energy requirement in kcal/day.

For macronutrient ranges, pass that estimate to [dietary-reference](api/nutrition.md#dietary-reference) as `energy_kcal`. This additional step requires [the optional `dri.json` file](methods.md#optional-reference-files).

</details>

For constrained planning, install `python -m pip install "biomathkit[optimization]==3.0.2"` and try the [minimum-cost example](audit.md#optimization).

## Use the HTTP API

From the local checkout on Linux, build the server with Docker Compose. See the [deployment guide](../deploy/README.md) for network and key configuration.

```sh
docker compose up -d --build --wait
```

For a Python server, run `python -m pip install "biomathkit[api]==3.0.2"` and then `biomathkit serve`.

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
  "warnings": [],
  "notes": [],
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

There’s nothing to flag in this example. In a summary, skip empty warnings and notes. Keep both arrays in the original JSON.

- `warnings` flag issues that affect the answer, such as a missing ingredient value or an unsupported conversion.
- `notes` explain relevant assumptions, such as a portion size marked as estimated.
- To check a method’s general `limitations`, run `biomathkit describe bmi` or open the [calculator index](calculators.md).

The reference ID points to [the source for those categories](references.md#cdc-adult). An empty warning list says nothing about whether a measurement is clinically normal.

<details>
<summary>Calculate two heart rate ranges</summary>

```sh
curl -fsS http://127.0.0.1:8000/v2/calculate/target-heart-rate \
  -H 'Content-Type: application/json' \
  -d '{"age_years":40,"resting_bpm":60,"measured_max_bpm":190,"basis":"reserve","zones":[{"lower_percent":50,"upper_percent":70},{"lower_percent":70,"upper_percent":85}]}'
```

The two ranges are **125–151** and **151–170.5 beats/min**. The caller chooses the percentages. [How the basis changes the result](api/cardiovascular.md#target-heart-rate)

</details>

<details>
<summary>Send two calculations in one request</summary>

```sh
curl -fsS http://127.0.0.1:8000/v2/batch \
  -H 'Content-Type: application/json' \
  -d '[{"calculator":"bmi","inputs":{"age_years":35,"weight_kg":70,"height_cm":175}},{"calculator":"qtc","inputs":{"qt_ms":410,"rr_ms":1000}}]'
```

Results follow the input order. Check each entry for errors, even when the server returns HTTP 200. See [batch requests](usage.md#batch-requests) and the [TypeScript example](../examples/client.ts).

</details>

The local Compose setup binds to `127.0.0.1:8000`. Explore [Swagger UI](http://127.0.0.1:8000/docs) or [ReDoc](http://127.0.0.1:8000/redoc). For shared access, follow the [HTTPS and API key setup](../deploy/README.md#shared-https-with-caddy).
