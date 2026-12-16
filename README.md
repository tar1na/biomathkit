<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/wordmark-dark.svg">
    <img src="docs/brand/wordmark-light.svg" alt="BioMathKit" width="380">
  </picture>
</p>

<p align="center"><strong>Health calculations you can run locally and trace back to the equation.</strong></p>

<p align="center">
  <a href="https://glama.ai/mcp/servers/tar1na/biomathkit"><img src="https://glama.ai/mcp/servers/tar1na/biomathkit/badges/score.svg" alt="Glama MCP server"></a>
  <a href="https://github.com/tar1na/biomathkit/actions/workflows/check.yml?query=branch%3Amain"><img src="https://github.com/tar1na/biomathkit/actions/workflows/check.yml/badge.svg?branch=main" alt="Build status"></a>
  <a href="https://pypi.org/project/biomathkit/"><img src="https://img.shields.io/pypi/v/biomathkit" alt="PyPI version"></a>
  <a href="https://pypi.org/project/biomathkit/"><img src="https://img.shields.io/pypi/pyversions/biomathkit" alt="Supported Python versions"></a>
  <a href="https://pypi.org/project/biomathkit/"><img src="https://img.shields.io/pypi/dm/biomathkit" alt="PyPI downloads per month"></a>
  <a href="https://github.com/tar1na/biomathkit/releases/latest"><img src="https://img.shields.io/github/v/release/tar1na/biomathkit" alt="GitHub release"></a>
  <a href="https://github.com/tar1na/biomathkit/blob/main/LICENSE"><img src="https://img.shields.io/pypi/l/biomathkit" alt="License"></a>
  <a href="https://github.com/tar1na/biomathkit/commits/main"><img src="https://img.shields.io/github/last-commit/tar1na/biomathkit" alt="Last commit"></a>
  <a href="https://github.com/tar1na/biomathkit/blob/main/CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen" alt="PRs welcome"></a>
</p>

<p align="center">
  <a href="#claude"><img src="https://img.shields.io/badge/Claude-Desktop%20%C2%B7%20Code-D97757" alt="Works with Claude Desktop and Claude Code"></a>
  <a href="#codex"><img src="https://img.shields.io/badge/Codex-CLI%20%C2%B7%20desktop-000000" alt="Works with Codex CLI and desktop"></a>
  <a href="#grok-build"><img src="https://img.shields.io/badge/Grok_Build-Terminal%20%C2%B7%20Agents%20Window-000000" alt="Works with Grok Build Terminal and Agents Window"></a>
</p>

<p align="center">
  <a href="https://biomathkit.com/demo"><img src="https://biomathkit.com/assets/biomathkit-demo.gif?story=food" width="880" alt="A seven-year-old ate 218 g of fruit and vegetables. GPT alone said 182 g more would reach the WHO daily minimum. With BioMathKit it used the 350 g minimum for ages 6–9 and answered 132 g more."></a>
</p>

<p align="center">
  <a href="https://biomathkit.com/demo"><strong>Try the live demo</strong></a> ·
  <a href="https://biomathkit.com/">Website</a> ·
  <a href="https://github.com/tar1na/biomathkit/blob/main/examples/biomathkit-tour.ipynb">Open the notebook</a> ·
  <a href="#quick-start">Install locally</a> ·
  <a href="#connect-an-ai-agent">Connect an AI agent</a> ·
  <a href="https://tar1na.github.io/biomathkit/">Explore calculators</a>
</p>

People use AI to make sense of lab results, food logs and wearable data. But an AI can hallucinate a formula, mix up units or make an arithmetic error and still sound confident.

For health and bioinformatics questions that depend on a calculation, [giving an AI access to a dedicated calculator can improve accuracy](https://pubmed.ncbi.nlm.nih.gov/40097720/). [Connect your AI to BioMathKit](#connect-an-ai-agent) and ask it to run the numbers, show the inputs and units, and name the equation it used. You can then reproduce the result yourself.

[Install BioMathKit](#quick-start) · [Claude Desktop extension](#claude) · [One-command client setup](#install-biomathkit-for-mcp)

BioMathKit 3.0.2 provides 114 calculators for Python, the command line, HTTP and MCP. The default MCP interface groups them into 21 tools. For the individual tool names from 2.5.0, use `biomathkit mcp --mode full`. The calculations run offline. Each result identifies the method revision and sources. Warnings flag issues with the specific result.

### What changed in my daily routine?

Suppose you slept 6, 8 and 6.5 hours on three recorded days and missed a night of tracking. How far below the age-specific minimum were the short nights? A long night can hide them in an average.

```python
from biomathkit import calculate

sleep = calculate("sleep-duration", age_years=35, daily_hours=[6, 8, None, 6.5])
print(sleep["result"]["observed_days"], sleep["result"]["shortfall_hours"])
```

This returns `3 1.5`. The unrecorded night stays missing. The shortfall describes the recorded nights only. You can also compare two food diaries, count protein by meal, check overlapping supplements or track changes in weight and home blood pressure. [Try the preventive examples](docs/prevention.md).

Ten additional [specialist methods](docs/api/specialist.md) are disabled by default. Enabling them is a separate choice for each server.


## Where did AI make fewer mistakes?

**Unit conversion accuracy rose from 33.3% to 100.0%.** GPT‑6.2 Sol, Claude Opus 5.5 and Gemma 4 each answered 39 synthetic unit conversions. Across 117 answers per condition, the models got 39 right alone, 116 with BioMathKit and 117 with the skill and verification.

| Question type | AI alone | With BioMathKit | With skill and verification |
|---|---:|---:|---:|
| Unit conversions | 33.3% | 99.1% | 100.0% |
| Mixed units | 24.0% | 100.0% | 100.0% |
| Multiple calculations | 24.6% | 86.0% | 82.5% |
| Changes over time | 73.3% | 91.7% | 86.7% |
| Nutrient forms | 63.3% | 98.3% | 96.7% |

Both tool conditions used BioMathKit 2.6.1 in full MCP mode with all 95 calculators. These percentages pool the three models’ answers. [See all nine categories and sample sizes](docs/benchmark.md#results-by-question-type).

**Running a local AI model?** On 198 lab questions, Gemma 4 26B A4B IT (AWQ) went from **16.7%** alone to **74.2%** with full MCP and **78.3%** with the skill and verification. To give your agent direct access to all 114 calculators, start the server with `biomathkit mcp --mode full`. [Compare the four MCP layouts](docs/benchmark.md#gemma-4-across-mcp-layouts).

[Try the interactive examples](https://biomathkit.com/#examples) with a synthetic cholesterol panel, a meal with missing fiber data or two bedtimes across midnight.

## How often did calculator access improve the answer?

**All three models answered more questions correctly with BioMathKit.** Each score uses the same 198 synthetic laboratory questions. Completion measures how many scheduled trials returned a response. An unusable response counts as a miss.

| Model | AI alone | With BioMathKit | With BioMathKit, skill and verification | Completion |
|---|---:|---:|---:|---:|
| GPT‑6.2 Sol | 72.7% | **100.0%** | **100.0%** | 100.0% |
| Claude Opus 5.5 | 60.6% | **99.5%** | **99.5%** | 100.0% |
| Gemma 4 26B A4B IT (AWQ) | 16.7% | 74.2% | **78.3%** | 100.0% |

**What happens when conversion is impossible?** On 20 unsupported requests per model, accuracy was **65.0%** alone, **68.3%** with tools and **71.7%** with the skill and verification. The scorer required an explicit unsupported qualifier and a null number and unit.

The third condition includes every final reply, even when a draft check could not run. A successful check confirms agreement with the selected calculation and inputs. It cannot establish that the agent copied the original report correctly. The benchmark cannot establish clinical validity.

[Read the results and limitations](docs/benchmark.md) · [Inspect each answer](https://tar1na.github.io/biomathkit/benchmark-explorer.html) · [Replay the study](https://github.com/tar1na/biomathkit/tree/main/benchmarks/laboratory)

## Preventive health benchmark

**All three models scored 100.0% with compact MCP in the primary run.** They answered the same 500 questions with and without access to BioMathKit’s five tools. Topics included fiber per 1,000 kcal and changes in daily step counts. Inputs came from published data, including USDA food records, CDC surveys and tracker summaries.

| Model | AI alone | With BioMathKit | Change |
|---|---:|---:|---:|
| Claude Opus 5.5 | 92.8% | 100.0% | +7.2 pp |
| GPT-6.2 Sol | 99.6% | 100.0% | +0.4 pp |
| Gemma 4 26B A4B IT (AWQ) | 33.2% | 100.0% | +66.8 pp |

Of Claude’s 36 unaided misses, 25 failed the JSON format check and 11 were incorrect numbers. GPT missed two percentage changes. The largest gain was on the local Gemma 4 deployment. A second run scored **34.0% alone** and **99.8% with tools**. Changes are in percentage points (pp).

We tested **BioMathKit 3.0.0rc1**, a development preview. We refined discovery with Gemma on these questions before testing Claude and GPT. All models received the same strict JSON instructions. An unparseable reply or a stop counted as a miss. This measures the complete interaction and cannot establish clinical accuracy.

[Inspect the questions, results by subject and scoring rules](https://github.com/tar1na/biomathkit/tree/main/benchmarks/wellness) · [Compare models on the website](https://biomathkit.com/#preventive-benchmark)

## What’s the cheapest lunch?

[Download menu A](https://biomathkit.com/downloads/nutrition/Lunch-menu-A.pdf) and ask your AI assistant the two questions below. The prices and nutrition targets are fictional.

> I’m picking up lunch at this bowl bar.
>
> 1. What’s the cheapest bowl I can order that meets all the targets on my sheet?
> 2. If they’re out of chicken, what’s the cheapest bowl that still works, and how much more would I pay?
>
> Please put the two orders side by side in one table. Show the grams of each ingredient, the total price, calories, protein, fiber and sodium.

We tried five menus, each with 220,500 possible orders. We checked every combination independently. Each model had five fresh chats per menu in each condition. A pass required both cheapest orders, their prices, the extra cost and the nutrition totals.

| Model | AI alone | With BioMathKit |
|---|---:|---:|
| Claude Opus 5.5 | 20% | 100% |
| GPT-6.2 Sol | 84% | 100% |
| Gemma 4 26B A4B IT (AWQ) | 0% | 100% |

- **Claude** hit the 12,288-token response limit in 20 of 25 unaided chats. All five that finished passed. Unfinished answers count as misses.
- **GPT** found both cheapest orders every time. In four unaided chats on menu A, it reported 560.75 kcal for a bowl that adds up to 568.25 kcal.
- **Gemma** originally scored 0% with tools. We used those failures to improve [MCP discovery](https://github.com/tar1na/biomathkit/commit/9766cc9a1444775f93552121c47b0f776924ea33), then repeated both Gemma conditions on the same menus. Gemma selected the optimizer in all 25 assisted chats. Claude and GPT results use the earlier build.

This test used compact MCP with the optional optimizer. The [Claude Desktop extension](#claude-desktop) includes the optimizer. For a CLI installation, run `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp,optimization]==3.0.2"` and start `biomathkit mcp --mode compact`.

[Explore the nutrition benchmark](https://biomathkit.com/#nutrition-benchmark) · [Read the report](https://biomathkit.com/downloads/nutrition/Nutrition-benchmark.pdf) · [Download all runs and scoring code](https://biomathkit.com/downloads/nutrition/Nutrition-evidence.zip)

## Health and nutrition benchmark

In a separate comparison covering 60 questions and 45 calculators, **11 of 12 models** answered more questions correctly with BioMathKit. Gemma 4 used full MCP in 2.6.1 and the other models used the 2.0.0 calculator menu. There were 716 matched pairs. [See the health and nutrition comparison](https://biomathkit.com/#health-benchmark).

## Can you reproduce the number?

A synthetic lab report gives an estimated LDL cholesterol of **150 mg/dL**. Which equation reproduces it? Start with the same fasting sample for all three estimates.

[![The same synthetic fasting panel gives LDL estimates of 150.00 mg/dL with Friedewald, 154.18 with Sampson–NIH and 163.85 with Martin–Hopkins.](docs/brand/example-ldl.svg)](examples/biomathkit-tour.ipynb)

Friedewald reproduces the reported value. Martin–Hopkins gives **13.85 mg/dL more**. The measurements stayed the same. Without a measured LDL value we can’t tell which estimate is closest.

<details>
<summary>Read the sample and results as text</summary>

Total cholesterol is 250, HDL is 40 and triglycerides are 300, all in mg/dL.

| Equation | Estimated LDL (mg/dL) |
|---|---:|
| Friedewald | 150.00 |
| Sampson–NIH | 154.18 |
| Martin–Hopkins | 163.85 |

</details>

> **For research and education.** The examples use synthetic data. BioMathKit has automated tests and has not undergone independent scientific review or clinical validation.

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

The [lab guide](docs/laboratory.md) covers 58 measurement identifiers, mixed-unit panels, age-specific kidney equations and how to preserve missing values. Use `verify-answer` to check a number before an agent sends it.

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

## Quick start

**Using Claude Desktop?** [Install the extension](#claude) directly. For the CLI, HTTP server or another client, install stable BioMathKit 3.0.2 below, then [connect your agent](#connect-an-ai-agent).

### Mac and Linux

With Homebrew on macOS, skip the first line if `uv --version` already works. On Linux or a Mac without Homebrew, [install uv](https://docs.astral.sh/uv/getting-started/installation/) first and start at the second line.

```sh
brew install uv
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.0.2"
uv tool update-shell
```

Open a **new terminal** so the shell picks up the tool directory.

```sh
biomathkit verify
command -v biomathkit
```

Save the path printed by the last command. Desktop apps sometimes have a different search path. On Intel Macs, see [build prerequisites](docs/mcp.md#troubleshooting) if the first install takes several minutes.

### Windows

In PowerShell, install [uv with WinGet](https://docs.astral.sh/uv/getting-started/installation/#winget) if needed.

```powershell
winget install --id astral-sh.uv -e
```

Reopen PowerShell before continuing.

```powershell
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.0.2"
uv tool update-shell
```

Open a **new PowerShell window** and check the installation.

```powershell
biomathkit verify
(Get-Command biomathkit).Source
```

The last line prints the path to `biomathkit.exe`. The extra `tzdata` supplies the time zones used in sleep calculations.

### Check the installation

Try this synthetic example in either terminal. The result should contain a BMI of about **22.86 kg/m²**.

```sh
biomathkit calculate bmi --age-years 35 --height-cm 175 --weight-kg 70
```

To explore the HTTP API, run `biomathkit serve` and open [the interactive documentation](http://127.0.0.1:8000/docs). Press Ctrl+C to stop the server. Your AI client can use MCP while the HTTP server is stopped.

### Python library

For Python code or the [notebook examples](examples/biomathkit-tour.ipynb), install the [package](https://pypi.org/project/biomathkit/) in your project’s own Python 3.12–3.14 environment. The isolated uv tool installation does not make the library importable in a notebook.

```sh
python -m pip install "biomathkit==3.0.2" tzdata
biomathkit verify
```

On a fresh install you’ll see

```text
114 calculation contracts verified
2/2 bundled datasets verified
11 optional datasets available for installation
```

Both bundled files passed. You have the CDC BMI-for-age reference and the USDA cooking retention factors. The [optional references](docs/methods.md#optional-reference-files) cover WHO growth, pediatric blood pressure below age 13 and US/Canada dietary reference values.

### Compare the equations

```python
from biomathkit import calculate

panel = {
    "total_cholesterol_mg_dl": 250,
    "hdl_mg_dl": 40,
    "triglycerides_mg_dl": 300,
    "fasting": True,
}

for equation in ("friedewald", "sampson", "martin-hopkins"):
    answer = calculate("lipid-panel", equation=equation, **panel)
    result = answer["result"]
    print(f"{result['equation']} {result['ldl_mg_dl']:.2f}")

without_equation = calculate("lipid-panel", **panel)["result"]
print(without_equation["non_hdl_mg_dl"], without_equation["ldl_mg_dl"])
```

```text
friedewald 150.00
sampson 154.18
martin-hopkins 163.85
210.0 None
```

All three responses use the same method ID, `lipid-panel`. To reproduce your result, keep the inputs, units, package version, `answer["result"]["equation"]`, `answer["method_version"]` and warnings with the unrounded estimate.

[How the equations differ](docs/api/metabolism.md#lipid-panel) · [What to save](docs/usage.md#reproduce-a-result)

Omit the equation and the last line shows **210 mg/dL non-HDL** and `None` for LDL. Try [switching equations in the explorer](https://tar1na.github.io/biomathkit/#lipid-panel).

## What happens when a label leaves fiber blank?

[![Changing a blank fiber field to zero makes the total 6 g. With 2 g reported, the total is 8 g.](docs/brand/example-meal.svg)](https://tar1na.github.io/biomathkit/#meal-nutrients)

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

[![Bedtimes of 23:50 and 00:10 are 20 minutes apart on the clock. Linear standard deviation is 710 minutes and circular standard deviation is about 10 minutes.](docs/brand/example-sleep.svg)](https://tar1na.github.io/biomathkit/#sleep-variability)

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

[Check the food arithmetic](docs/verification.md) against 22,043 USDA portions and 709 Nutrition5k dishes. These comparisons use supplied weights and nutrient values. They can’t establish that a food was identified or weighed correctly.

## What can I calculate?

| Area | Examples |
|---|---|
| [Laboratory](docs/laboratory.md) | Unit conversion, reference intervals and preparing panels for equations |
| [Kidney](docs/api/renal.md) | Adult and U25 estimates, urine albumin-to-creatinine ratio |
| [Chemistry](docs/api/chemistry.md) | Iron, liver, blood count and CGM calculations |
| [Trends](docs/api/trends.md) | Rolling statistics, robust slopes and reference change |
| [Supplements](docs/api/supplements.md) | Elemental mass and daily exposure per kg |
| [Agents](docs/api/agents.md) | FHIR observation import and numeric answer verification |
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

Expand an example for inputs and runnable Python. The three examples above and the examples below use the base package.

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

The replacement weighs **300 g** and supplies **20 g more protein**. [Food substitution](docs/api/food.md#food-substitution) also supports equal weights and the portions as supplied.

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

The base contributes 90 mg after cooking and the finish adds 2 mg. Each serving contains **46 mg**. The 75% retention fraction is synthetic. For a documented preparation, choose an applicable [USDA code](docs/retention.md).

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

The output is `dri-2023 1.1.0 2374.41`. With the stable installation the **package version is 3.0.2** and the **method revision is 1.1.0**. The last number is the estimated energy requirement in kcal/day.

For macronutrient ranges, pass that estimate to [dietary-reference](docs/api/nutrition.md#dietary-reference) as `energy_kcal`. This additional step requires [the optional `dri.json` file](docs/methods.md#optional-reference-files).

</details>

For constrained planning, install `python -m pip install "biomathkit[optimization]==3.0.2"` and try the [minimum-cost example](docs/audit.md#optimization).

## Use the HTTP API

From the local checkout on Linux, build the server with Docker Compose. See the [deployment guide](deploy/README.md) for network and key configuration.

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
- To check a method’s general `limitations`, run `biomathkit describe bmi` or open the [calculator index](docs/calculators.md).

The reference ID points to [the source for those categories](docs/references.md#cdc-adult). An empty warning list says nothing about whether a measurement is clinically normal.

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

[Install BioMathKit](#install-biomathkit-for-mcp) · [Codex](#codex) · [Claude](#claude) · [Grok Build](#grok-build) · [Test a calculation](#mcp-examples)

### Choose an MCP layout

BioMathKit 3.0.2 advertises **21 MCP tools covering all 114 calculators**. Each domain lists its methods and fields up front. For example, call `calculate_lipids` with `method="lipid_panel"` and the panel under `inputs`. Use `find_calculator` for exact schemas and age-specific options. No search is needed when you know the method.

**Upgrading an existing client?** To keep direct access to all 114 individual tools, change the server arguments from `["mcp"]` to `["mcp", "--mode", "full"]`. The command is `biomathkit mcp --mode full`. The spelling `--model full` works too. Restart your client after a change. For smaller tool lists use `--mode compact` (five tools) or `--mode search` (two). [See the mode guide](docs/mcp.md#choose-a-tool-layout) and [the four-mode pilot](benchmarks/mcp/README.md).

**Using a smaller local model?** In 3.0.2, `biomathkit mcp --mode compact` shows five tools. The agent can see the available calculator IDs before its first search. [See the compact setup and JSON instructions](docs/mcp.md#compact-mcp-for-local-models).

### Install BioMathKit for MCP

The Model Context Protocol (MCP) lets your agent call BioMathKit on your computer. The client starts a local process when it needs one. You don’t need Docker, a web server or a BioMathKit API key.

Use the [Claude Desktop extension](#claude) or [install the CLI](#quick-start). If upgrading from a previous uv installation, run `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp]==3.0.2"` and restart your client.

**One-command setup.** Close your client and choose one command below. Skip this step if you installed the Claude Desktop extension.

| Client | Command |
|---|---|
| Claude Desktop, manual configuration | `biomathkit install claude-desktop` |
| Claude Code | `biomathkit install claude-code` |
| Codex CLI and desktop | `biomathkit install codex` |
| Grok Build Terminal | `biomathkit install grok-build` |
| Grok Build Agents Window (formerly Cursor) | `biomathkit install grok-build-desktop` |

Add `--dry-run` to preview the file and command, or `--mode full` for direct access. This updates your user settings, saves a backup before changing an existing file and stops on a conflicting registration. Restart the client. Skip the corresponding manual setup below. [See paths and rollback](docs/mcp.md#one-command-client-setup).

### Codex

Install the [Codex CLI](https://developers.openai.com/codex/cli/) with Node.js if needed.

```sh
npm install -g @openai/codex
```

In Terminal or PowerShell, register the server and inspect the saved command.

```sh
codex mcp add biomathkit -- biomathkit mcp
codex mcp get biomathkit
```

Start `codex`, sign in if prompted and enter `/mcp`. Check that BioMathKit is enabled. The app, CLI and IDE extension share [MCP configuration](https://developers.openai.com/codex/mcp/). If you prefer the app, open **Settings → MCP servers → Add server**, select **STDIO**, set the name and command to `biomathkit`, and enter `mcp` as the argument. Save and restart. For manual setup, see the [TOML example](docs/mcp.md#codex).

### Claude

#### Claude Desktop

[Download BioMathKit for Claude Desktop](https://biomathkit.com/downloads/biomathkit-3.0.2.mcpb) · [SHA-256 checksum](https://biomathkit.com/downloads/biomathkit-3.0.2.mcpb.sha256)

This **unsigned custom extension** for macOS and Windows installs the meal optimizer automatically. Reinstall from the link above if you have an earlier build, then restart Claude Desktop.

Use a current [Claude Desktop](https://claude.ai/download). Claude manages Python and dependencies through uv, so you can skip the terminal installation. Allow network access for the initial download.

1. In **Settings → Desktop app**, select **Manage** beside **Extensions**. Older layouts use **Settings → Extensions**.
2. Open **Advanced settings**. Under **Extension Developer**, select **Install Extension…** and choose the downloaded `.mcpb` file.
3. Review the publisher and permissions, install and enable BioMathKit. Open a new chat and select **+ → Connectors** to check the available tools.

Use only one registration for Claude Desktop. If your organization disables custom extensions, check with your administrator. See [Anthropic’s local MCP guide](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop).

For an existing CLI install, the [manual JSON setup](docs/mcp.md#manual-claude-desktop-setup) is another option.

#### Claude Code

Follow the [installation guide](https://code.claude.com/docs/en/setup) or use `brew install --cask claude-code` on macOS or `winget install Anthropic.ClaudeCode` on Windows. Reopen your terminal, then register BioMathKit across your projects.

```sh
claude mcp add --scope user --transport stdio biomathkit -- biomathkit mcp
claude mcp get biomathkit
```

Start `claude` in a project you trust. Sign in, review the permission prompts and enter `/mcp` to check the connection. If the status says the folder is untrusted, open the project in Claude Code before checking again. A [Claude Code plugin](docs/mcp.md#claude-code-plugin-alternative) is also available.

### Grok Build

**Agents Window (formerly Cursor)**. [Install Grok Build](https://docs.grok.com/build/agents-window/help/getting-started/install) and sign in. Add the [desktop JSON](#desktop-json) to `.cursor/mcp.json` in your project or `~/.cursor/mcp.json` for all projects. On Windows the user file is `%USERPROFILE%\.cursor\mcp.json`. Reload the window and enable BioMathKit in the [MCP settings](https://docs.grok.com/build/agents-window/mcp).

**Terminal**. The [Grok Build terminal app](https://docs.grok.com/build/agents-window/help/getting-started/install) installs separately. The terminal can also read Cursor settings. Check `grok mcp list` first. If BioMathKit is already listed, run only the second command.

```sh
grok mcp add biomathkit -- biomathkit mcp
grok mcp doctor biomathkit
```

Look for **handshake OK**. BioMathKit 3.0.2 lists **21 tools** by default or **114** in full mode. Start a new `grok` session and try the example below.

### Desktop JSON

For manual setup in Claude Desktop or the Grok Build Agents Window, merge the `biomathkit` entry into your existing `mcpServers` object. Keep other servers. If your app can’t find the command, use the absolute path from `command -v biomathkit` on macOS or `(Get-Command biomathkit).Source` in PowerShell. Double the backslashes in Windows JSON paths.

```json
{
  "mcpServers": {
    "biomathkit": {
      "command": "biomathkit",
      "args": ["mcp"]
    }
  }
}
```

[Copy the macOS and Windows path examples](https://tar1na.github.io/biomathkit/mcp.html#manual-claude-desktop-setup) or read the [complete MCP guide](docs/mcp.md).

**Running a local model?** Choose a client that supports tool calls and local MCP servers. The client starts BioMathKit as a Python process on your machine. It needs no web server or API key. To keep the whole workflow on-device, run inference locally too and check your client’s cloud fallback, logging and telemetry settings.

Your AI client or model provider may still store prompts and tool calls. Keep personal measurements out of prompts, issues, screenshots and shell history.

### Try it on Glama

[![BioMathKit MCP server](https://glama.ai/mcp/servers/tar1na/biomathkit/badges/score.svg)](https://glama.ai/mcp/servers/tar1na/biomathkit)

BioMathKit is listed in the [Glama MCP server directory](https://glama.ai/mcp/servers/tar1na/biomathkit). Before you install anything, you can:

- browse the server’s tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector)

That test runs on Glama’s servers, not your computer. Use synthetic values there.

### MCP examples

Once connected, ask a question in your own words. These ten examples use synthetic data. Pick one to copy into a new chat, then open the tool call and compare its inputs, units and result with the answer.

**Convert a lab result**

```text
Use BioMathKit to convert a creatinine result of 1.1 mg/dL to µmol/L. Show the calculation and method version. Mention any issues only if they affect this result.
```

**97.24 µmol/L** The conversion is 1.1 × 88.4. A successful conversion does not establish whether the measurement is normal.

**Try another question**

<details>
<summary>Calories and fiber in a serving</summary>

```text
Use BioMathKit to check the required inputs first, then calculate the energy and fiber in a 65 g serving. The label lists 380 kcal and 10 g of fiber per 100 g.
```

**247 kcal and 6.5 g of fiber** Both amounts scale with the portion.

</details>

<details>
<summary>Sleep efficiency</summary>

```text
Use BioMathKit to calculate sleep efficiency. I spent 8 hours in bed and slept for 7 hours and 12 minutes.
```

**90%** 7 hours and 12 minutes is 432 minutes asleep out of 480 minutes in bed.

</details>

<details>
<summary>Caffeine over a day</summary>

```text
Use BioMathKit to calculate daily caffeine intake in mg and mg per kg for a 35-year-old adult weighing 75 kg. They had 90 mg at breakfast, 80 mg at lunch and 55 mg in the afternoon.
```

**225 mg, or 3 mg/kg** These are totals for one day.

</details>

<details>
<summary>Vitamin D units</summary>

```text
Use BioMathKit to convert 1,000 IU of vitamin D on a supplement label to micrograms.
```

**25 µg** This converts a label quantity. It does not recommend a dose.

</details>

<details>
<summary>Sweat rate during a run</summary>

```text
Use BioMathKit to estimate my sweat rate in liters per hour. I’m 35. I weighed 72.4 kg before a 90-minute run and 71.8 kg afterward. I drank 600 mL of water and passed no urine.
```

**0.8 L/hour** The estimate accounts for the drink as well as the change in weight.

</details>

<details>
<summary>Hematocrit over time</summary>

```text
Use BioMathKit to compare two hematocrit results measured the same way. On May 1, 2026 it was 40%, and on June 1, 2026 it was 42%. What changed in percentage points and in relative percent?
```

**+2 percentage points and +5% relative** The relative change uses 40% as the starting value.

</details>

<details>
<summary>Estimated LDL cholesterol</summary>

```text
Use BioMathKit to estimate LDL cholesterol with the Friedewald equation for a 45-year-old. The fasting results are total cholesterol 200, HDL 50 and triglycerides 150, all in mg/dL.
```

**120 mg/dL** This is an estimate based on a fasting sample.

</details>

<details>
<summary>Waist-to-height ratio</summary>

```text
Use BioMathKit to calculate the waist-to-height ratio for an adult aged 35 who is 180 cm tall, weighs 78 kg and has an 81 cm waist.
```

**0.45** The two measurements must use the same units.

</details>

<details>
<summary>When the AI should ask for more information</summary>

```text
Use BioMathKit to calculate BMI for a 35-year-old who weighs 70 kg. No height is available.
```

**The assistant should ask for height.** Age and weight alone are insufficient to calculate BMI.

</details>

For a longer example, [compare three LDL equations](#compare-the-equations) on the same fasting sample. If the assistant answers from memory, ask it to run BioMathKit and show the original response.

#### Add the optional BioMathKit skill

The [BioMathKit agent skill](https://github.com/tar1na/biomathkit/tree/main/skills/biomathkit) guides an AI through unit checks, equation selection and missing values. It asks the agent to display the structured result and check every number in its explanation against that result. This matters even after a successful tool call, as [the benchmark](#how-often-did-calculator-access-improve-the-answer) illustrates.

With Node.js installed, run the [Skills CLI](https://skills.sh/docs/cli) from your project directory.

```sh
npx skills add tar1na/biomathkit --skill biomathkit
```

Choose your agent and select **Project** for this repository or **Global** for all your projects.

**Using Codex without Node.js?** Paste this into Codex instead.

```text
$skill-installer install https://github.com/tar1na/biomathkit/tree/main/skills/biomathkit
```

The skill provides instructions and examples. Give your agent access to the [local MCP server](#install-biomathkit-for-mcp) or the [installed CLI](#quick-start) to run calculations.

Try this prompt with the skill enabled.

> Use $biomathkit to calculate the energy and fiber in 150 g of food A (160 kcal and 4 g fiber per 100 g) and 50 g of food B (60 kcal for my portion, fiber unreported). Show the full result and explain what is missing.

The [worked example](https://github.com/tar1na/biomathkit/blob/main/skills/biomathkit/examples/nutrition.md) shows **300 kcal**, **6 g of known fiber** and a **null fiber total**. You can also try [a lipid divisor](https://github.com/tar1na/biomathkit/blob/main/skills/biomathkit/examples/lipid-panel.md) or [bedtimes across midnight](https://github.com/tar1na/biomathkit/blob/main/skills/biomathkit/examples/sleep.md).

## Documentation

[Interactive explorer](https://tar1na.github.io/biomathkit/) · [Worked notebook](examples/biomathkit-tour.ipynb) · [Verification report](docs/verification.md) · [Version 1 docs](https://tar1na.github.io/biomathkit/v1/)

- [Calculator index](docs/calculators.md) · [Method notes](docs/methods.md) · [Sources](docs/references.md)
- [Usage guide](docs/usage.md) · [HTTP API](docs/api.md) · [OpenAPI](docs/openapi.json) · [MCP](docs/mcp.md)
- [Deployment](deploy/README.md) · [Operations](docs/operations.md) · [Nutrient and planning guide](docs/audit.md)
- [Release notes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Open `docs/index.html` to explore the catalog offline. Interactive API docs load external assets. The calculations make no network requests.

Copyright © 2026 Teemu Arina. BioMathKit code is licensed under [AGPL-3.0-only](LICENSE). See [third-party notices](THIRD_PARTY.md) and the server’s `/source` route.

<!-- mcp-name: io.github.tar1na/biomathkit -->
