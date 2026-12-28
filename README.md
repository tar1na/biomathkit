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
  <a href="https://www.npmjs.com/package/@biomathkit/client"><img src="https://img.shields.io/npm/v/%40biomathkit%2Fclient" alt="Node.js SDK on npm"></a>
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
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#what-you-can-do">What you can do</a> ·
  <a href="#does-it-help">Does it help?</a> ·
  <a href="https://biomathkit.com/demo">Live demo</a> ·
  <a href="https://tar1na.github.io/biomathkit/">All calculators</a> ·
  <a href="https://biomathkit.com/">Website</a>
</p>

People ask AI about lab results, food logs and sleep data. The AI can pick the wrong formula, mix up units or slip on the arithmetic, and the answer still sounds sure.

**BioMathKit gives your AI a health calculator.** It adds 117 calculators to Claude, Codex, Grok Build or your own Python code. They run on your computer. Each result names the method and its source, so you can check it.

[![Two chats ask the same question about a 7-year-old who ate 218 g of fruit and vegetables. The AI alone answers 182 g more. With BioMathKit it answers 132 g more, using the WHO minimum of 350 g for ages 6–9.](docs/brand/example-chat.svg)](https://biomathkit.com/demo)

This is [question 15 of our 60-question benchmark](benchmarks/calculations/results.md#q15--diet-and-energy). Both numbers are the answers GPT‑6.2 Sol gave. The chat layout is an illustration.

**New in 3.1.0** · Estimate resting energy from fat-free mass, look up EFSA total water intake, or express Framingham cardiovascular risk as an equivalent age. See the [evidence and limitations](docs/legacy-methods.md).

## Quick start

Pick how you want to use it. Each path takes a few minutes.

- **Claude Desktop.** Install one file. No terminal needed. [Go to Claude](#claude)
- **Claude Code, Codex or Grok Build.** Two commands. They need [uv](https://docs.astral.sh/uv/getting-started/installation/).
- **Python.** [Run the library locally](#python-library) in your own process.
- **JavaScript and TypeScript.** [Use the Node.js SDK](#javascript-and-typescript-sdk) with a local or hosted API.

### Claude

**Claude Desktop on Mac or Windows**

1. [Download BioMathKit for Claude Desktop](https://github.com/tar1na/biomathkit/releases/download/v3.1.0/biomathkit-3.1.0.mcpb).
2. In Claude Desktop, open **Settings → Extensions**. Newer versions use **Settings → Desktop app → Manage**. Open **Advanced settings**, select **Install Extension…** and choose the file.
3. Review the permissions, install and enable BioMathKit. Then [ask your first question](#ask-your-first-question).

This is an unsigned custom extension, so Claude asks you to review it first. [Detailed steps and checksum](docs/mcp.md#claude-desktop)

**Claude Code**

```sh
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.1.0"
biomathkit install claude-code
```

Close Claude Code before the second command. Then start it again and enter `/mcp` to check the connection. [More options](docs/mcp.md#claude-code)

### Codex

```sh
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.1.0"
biomathkit install codex
```

Close Codex before the second command. Then start it again and enter `/mcp`. The CLI, desktop app and IDE extension share this setting. [More options](docs/mcp.md#codex)

### Grok Build

```sh
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.1.0"
biomathkit install grok-build
```

For the Agents Window (formerly Cursor), use `biomathkit install grok-build-desktop` as the second line. Close Grok Build before that command and start it again afterwards. [More options](docs/mcp.md#grok-build)

**Is `biomathkit` not found?** Run `uv tool update-shell` and open a new terminal. The [install guide](docs/mcp.md#install-once) has every step for Mac, Windows and Linux. Add `--dry-run` to an install command to preview the change before it is saved.

### Python library

Use Python 3.12, 3.13 or 3.14.

```sh
python -m pip install "biomathkit==3.1.0" tzdata
```

```python
from biomathkit import calculate

answer = calculate("bmi", age_years=35, height_cm=175, weight_kg=70)
print(round(answer["result"]["bmi_kg_m2"], 2), answer["method"])
# 22.86 quetelet
```

The command line comes with it. Try `biomathkit calculate bmi --age-years 35 --height-cm 175 --weight-kg 70`. [See worked examples](docs/examples.md)

### JavaScript and TypeScript SDK

Use Node.js 22.14 or newer. The [npm client](https://www.npmjs.com/package/@biomathkit/client) calls a BioMathKit server. To try it locally, start the API with [uv](https://docs.astral.sh/uv/getting-started/installation/) in a separate terminal.

```sh
uvx --python 3.13 --from 'biomathkit[api]==3.1.0' biomathkit serve --host 127.0.0.1 --port 8000
```

In your Node.js project, install the SDK.

```sh
npm install @biomathkit/client@1.0.0
```

Save this as `example.mjs` and run `node example.mjs`. It uses the same inputs as the Python example.

```js
import { BioMathKit } from "@biomathkit/client";

const bio = new BioMathKit({ baseUrl: "http://127.0.0.1:8000" });
const answer = await bio.calculate("bmi", {
  age_years: 35, height_cm: 175, weight_kg: 70,
});
console.log(answer.result.bmi_kg_m2.toFixed(2), answer.method);
// 22.86 quetelet
```

For a hosted service, pass its HTTPS root without `/v2` as `baseUrl` and a client key as `apiKey`. Read both from server-side environment variables. [SDK guide with discovery, batches and verification](https://github.com/tar1na/biomathkit/tree/main/packages/client)

### Ask your first question

Paste this into a new chat. The value is made up.

```text
Use BioMathKit to convert a creatinine result of 1.1 mg/dL to µmol/L. Show the calculation and method version. Mention any issues only if they affect this result.
```

You should get **97.24 µmol/L**. Open the tool call to see the inputs, the units and the method. If the assistant answers from memory, ask it to run BioMathKit and show the original response. [Try nine more questions](docs/mcp.md#mcp-examples)

**Optional extras.** The [agent skill](docs/mcp.md#optional-agent-skill) teaches your AI to check units and missing values. Install it with `npx skills add tar1na/biomathkit --skill biomathkit`. If you run a small local model, [choose a shorter tool list](docs/mcp.md#choose-a-tool-layout).

### Try it on Glama

[![BioMathKit MCP server](https://glama.ai/mcp/servers/tar1na/biomathkit/badges/score.svg)](https://glama.ai/mcp/servers/tar1na/biomathkit)

BioMathKit is listed in the [Glama MCP server directory](https://glama.ai/mcp/servers/tar1na/biomathkit). You can browse its tools there and test them online with [MCP Inspector](https://glama.ai/mcp/inspector) before you install anything. That test runs on Glama’s servers, so use made-up values.

## What you can do

Ask in your own words. Your AI picks the calculator.

- **Convert lab units.** Change mg/dL to µmol/L for 58 lab measurements. A sign such as `<` stays attached to the value. *“My creatinine is 1.1 mg/dL. What is that in µmol/L?”*
- **Estimate cholesterol, kidney and blood sugar markers.** Get LDL from three equations, kidney function for adults and under-25s, and insulin resistance scores. *“Estimate my LDL with Friedewald and with Martin–Hopkins.”*
- **Add up meals and recipes.** Get calories, protein and fiber for a portion, with cooking losses. A blank label stays unknown and never counts as zero. *“How much fiber is in 65 g of this cereal?”*
- **Find the cheapest meal that meets your targets.** A solver picks the lowest-cost mix of foods within your calorie, protein and sodium limits. *“What’s the cheapest bowl that meets all the targets on my sheet?”* This one needs the [optional solver](#what-can-i-calculate).
- **Check a child’s growth.** Compare BMI, height, weight and head size for age with CDC and WHO references. *“Where does a BMI of 17.1 put an 11-year-old girl?”*
- **Understand sleep and wearable data.** Get sleep efficiency, bedtime regularity across midnight and heart rate variability. *“I was in bed for 8 hours and slept 7 hours 12 minutes. What’s my sleep efficiency?”*
- **Follow a number over time.** Get changes, rolling averages and slopes for weight, blood pressure or lab results. *“My hematocrit went from 40% to 42%. How big is that change?”*
- **Read a supplement label.** Convert IU to micrograms, find the elemental mineral amount and total a day’s caffeine per kg. *“How many micrograms is 1,000 IU of vitamin D?”*
- **Work out heart and fitness numbers.** Get blood pressure categories, heart rate zones, corrected QT and fitness estimates. *“What are my heart rate zones at 40 with a resting pulse of 60?”*
- **Estimate energy and protein needs.** Get resting energy, daily energy use and reference intakes. *“How many calories does an active 32-year-old woman need?”*
- **Check an answer before you trust it.** The verifier recalculates a number the AI reported and flags a mismatch. *“Check that 6.9 is the right divisor for this lipid panel.”*

Every result includes

- the method, its version and its source
- warnings that apply to this result, with any missing or estimated inputs
- the same answer in Claude, Codex, Grok Build, Python, the command line and HTTP

There is no account or API key. The calculation makes no network request.

[Browse all 117 calculators](https://tar1na.github.io/biomathkit/) · [Try the live demo](https://biomathkit.com/demo) · [See worked examples](docs/examples.md)

> **For research and education.** The examples use synthetic data. BioMathKit has automated tests and has not undergone independent scientific review or clinical validation.

## Does it help?

**Unit conversion accuracy rose from 33.3% to 100.0%.** Three AI models answered 39 lab unit conversions alone, then with BioMathKit, its skill and an answer check.

Those conversions are part of a 198-question laboratory test. The same three models also took two other tests. The table shows the lowest and highest model score.

| Test | AI alone | With BioMathKit |
|---|---:|---:|
| 198 laboratory questions | 16.7% to 72.7% | 74.2% to 100.0% |
| 500 preventive health questions | 33.2% to 99.6% | 100.0% |
| Cheapest lunch that meets the targets, 25 chats per model | 0% to 84% | 100% |

The models were GPT‑6.2 Sol, Claude Opus 5.5 and a local Gemma 4. The low end of each range is Gemma 4. On the lunch test Claude Opus 5.5 scored 20% alone, because 20 of its 25 answers hit the response length limit.

In an older test of 60 questions, 11 of 12 models answered more questions correctly with BioMathKit. Claude Opus 5.5 scored one answer lower. The calculator returned 7.0 and [Claude reported 6.9](https://biomathkit.com/articles/when-claude-reported-6-9).

These are development tests. For the preventive and lunch tests we improved tool discovery using Gemma’s answers to the same questions. The results describe the tested models and versions and cannot establish clinical accuracy. For health and bioinformatics questions that depend on a calculation, [giving an AI access to a dedicated calculator can improve accuracy](https://pubmed.ncbi.nlm.nih.gov/40097720/).

[Read all results, methods and limits](docs/benchmark.md) · [Inspect each answer](https://tar1na.github.io/biomathkit/benchmark-explorer.html) · [Explore the dataset on Hugging Face](https://huggingface.co/datasets/tar1na/biomathkit-preventive-health-benchmark) · [Compare models on the website](https://biomathkit.com/#benchmark)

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

Omit the equation and the last line shows **210 mg/dL non-HDL** and `None` for LDL. BioMathKit does not pick an equation for you. To reproduce a result later, keep the inputs, units, package version, `answer["result"]["equation"]`, `answer["method_version"]` and warnings with the unrounded estimate. [How the equations differ](docs/api/metabolism.md#lipid-panel) · [What to save](docs/usage.md#reproduce-a-result)

## Use it in your own code

The same calculator ID works everywhere.

- **Python.** `calculate("lipid-panel", ...)` returns a dictionary. [See worked examples](docs/examples.md) or [open the notebook](examples/biomathkit-tour.ipynb).
- **JavaScript and TypeScript.** Install [`@biomathkit/client`](https://www.npmjs.com/package/@biomathkit/client) with npm. The [Node.js SDK](https://github.com/tar1na/biomathkit/tree/main/packages/client) calls your BioMathKit server and provides typed inputs, results, discovery, batches and verification.
- **Command line.** Run `biomathkit describe lipid-panel` to read a method and `biomathkit list --population adolescent` to find one.
- **HTTP.** Run `biomathkit serve` and open [the interactive documentation](http://127.0.0.1:8000/docs). For Docker and shared servers, see the [deployment guide](deploy/README.md).

[Usage guide](docs/usage.md) · [HTTP API](docs/api.md) · [MCP guide](docs/mcp.md)

## What can I calculate?

<details>
<summary>See the 19 calculator areas</summary>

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

</details>

**Which files do I need?** The quick start runs with the bundled data. WHO growth, blood pressure for ages 1–12 and dietary reference values need [additional files](docs/methods.md#optional-reference-files). If a file is missing, Python raises `DatasetUnavailable`. BioMathKit never downloads a table or substitutes another reference.

Ten additional [specialist methods](docs/api/specialist.md) are disabled by default. Enabling them is a separate choice for each server.

**The meal solver is optional.** The Claude Desktop extension includes it. For the other clients, install with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp,optimization]==3.1.0"`. In Python, use `python -m pip install "biomathkit[optimization]==3.1.0"`.

**Source: CDC/NCHS.** The [2022 extended BMI data](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm) are freely available. Use of these data and links implies no endorsement by CDC, ATSDR, HHS or the U.S. Government.

## Limits and privacy

- BioMathKit does not diagnose or prescribe. A result can still rest on the wrong inputs, equation or population.
- An AI can call the right calculator and then report a different number. Open the tool call and compare.
- The calculations run on your computer. Your AI client or model provider may still store prompts and tool calls. Keep personal measurements out of prompts, issues, screenshots and shell history.

## Documentation

[Interactive explorer](https://tar1na.github.io/biomathkit/) · [Worked notebook](examples/biomathkit-tour.ipynb) · [Verification report](docs/verification.md) · [Version 1 docs](https://tar1na.github.io/biomathkit/v1/)

- [Worked examples](docs/examples.md) · [Usage guide](docs/usage.md) · [HTTP API](docs/api.md) · [OpenAPI](docs/openapi.json) · [MCP](docs/mcp.md)
- [Calculator index](docs/calculators.md) · [Method notes](docs/methods.md) · [Sources](docs/references.md) · [AI benchmark](docs/benchmark.md)
- [Deployment](deploy/README.md) · [Operations](docs/operations.md) · [Nutrient and planning guide](docs/audit.md)
- [Release notes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Open `docs/index.html` to explore the catalog offline. Interactive API docs load external assets. The calculations make no network requests.

Copyright © 2026 Teemu Arina. The BioMathKit engine and server use [AGPL-3.0-only](LICENSE). The separate Node.js SDK and its generated TypeScript declarations use [MIT](https://github.com/tar1na/biomathkit/blob/main/packages/client/LICENSE). See [third-party notices](THIRD_PARTY.md) and the server’s `/source` route.

<!-- mcp-name: io.github.tar1na/biomathkit -->
