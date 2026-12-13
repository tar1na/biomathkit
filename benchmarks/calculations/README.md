# Does calculator access change the answer?

**13 December 2026 · BioMathKit 2.0.0 · 60 questions · 360 scored trials**

We asked three models to solve the same 60 synthetic problems in two conditions. An answer counted only if the **model’s final response** passed the scoring rule. The tool’s output and the model’s answer can differ.

[Results for all 60 questions](results.md) · [Frozen protocol and inputs](protocol.json) · [Trial records](trials.jsonl) · [Reference calculations](cases.py)

## What happened

Across 180 model–question pairs, 13 answers changed from incorrect to correct with calculator access. Two changed from correct to incorrect. One missed in both conditions. All three models handled the ten food questions correctly in both conditions.

The models requested a tool on 174 of 180 assisted trials. They obtained a valid result on 171. Replaying those 171 calls with the recorded arguments produced a passing result for the requested field every time. Three of the final answers on those trials still missed.

- [Q20](results.md#q20--diet-and-energy) asked for a 2023 dietary energy estimate. Claude supplied the correct inputs and received 2,779.2 kcal/day, then returned 3,020.74. The direct answer also missed.
- [Q28](results.md#q28--body-and-growth) produced a valid body-fat calculation. GPT’s final response had no usable answer under the parser rule. We counted it as a miss.
- [Q48](results.md#q48--laboratory) asked for the Martin–Hopkins divisor. Claude gave the correct value of 7 directly. With the tool it received 7 and answered 6.9.

For an integration, keep the structured result, selected method, inputs and units available to the user. When possible, render the numeric field directly and let the model explain it.

## Study design

We wrote ten questions in each of six areas. Food, diet and energy, body and growth, cardiovascular, laboratory, and time series together cover 45 of BioMathKit’s 74 methods. The questions include straightforward scaling, equation selection, published coefficients, reference lookups, an incomplete meal and irregularly sampled measurements. They are original synthetic examples with no patient records. No tools were allowed to access the network, files or arbitrary code on the models’ behalf.

The study used the following LiteLLM routes through an OpenAI-compatible chat completions interface.

| Model label | Requested and reported route |
|---|---|
| OpenAI GPT-6.2 Sol | `gpt-6.2-sol` |
| Anthropic Claude Opus 5.5 | `claude-opus-5-5` |
| Google Gemini 4 Argon | `gemini-4-argon` |

All 539 scored-run API responses reported the requested model ID. These are router-reported identities. The underlying provider snapshots, routing policy and hidden inference settings were not independently observable. We used the route defaults for sampling and reasoning, with a 4,096-token output cap per completion. The shuffle seed controls request order only.

Each trial started in a fresh conversation with the same system instruction and question text across conditions. The task was to return one value in a specified unit. The reference answer, canonical arguments and scoring function stayed outside the messages sent to the model.

- **Direct.** No external tools were supplied. The model had one completion.
- **With BioMathKit.** The model could call a local `calculate` function. It saw the names and compact input signatures of calculators used anywhere in that question’s domain. It had to select the method and construct the inputs. The harness executed only a permitted function, using the Python library. It returned the structured result or a generic validation error. An invalid request allowed one correction. A successful call ended tool access. Up to three completions were possible. We scored the final response even if the model never used a tool.

The assisted condition includes a domain shortlist, input schema help and extra turns. This measures the whole integration under those conditions. It does not isolate arithmetic alone or measure tool discovery across the full MCP catalog.

## Scoring and verification

[The answer key](cases.py) uses separately written arithmetic, published equations and table values. It imports no BioMathKit code. See the calculator links in [the results](results.md) for formulas and [the bibliography](../../docs/references.md) for sources. Before inference, the harness checked the keyed fields against BioMathKit 2.0.0 within 0.00000001 absolute error, except Q30, which allows 0.001 percentile points for rounding in the [CDC data file](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm). That design favors supported methods with known inputs. The key is a consistency check by the project, without independent clinical adjudication.

A preliminary 12-trial formatting pilot was excluded in full. Some responses surrounded their JSON with prose. Before the fresh scored run, we fixed the parser, prompts, questions and thresholds. The parser reads the last JSON answer object, permits surrounding prose and requires a finite number or explicit null. No answer was selected by proximity to the reference. The runner stored the extracted JSON, final value or failure status, model IDs, tool decisions and successful input payloads. Full conversations and private reasoning are excluded. The saved records support rescoring and tool replay, but cannot independently audit the original text extraction.

The primary numeric rule is `abs(answer − reference) ≤ max(0.001, 0.01 × abs(reference))`, in the requested output unit. Q07 requires an explicit null, Q40 an exact integer point total and Q48 an exact table factor. A malformed response always fails. The sensitivity table varies the relative tolerance with an absolute floor equal to one tenth of the relative tolerance. All 360 trials are included. There was no best-of selection or retry based on correctness.

The 95% resampling ranges use 10,000 paired, stratified bootstrap draws with seed 65279. Each draw samples ten question pairs with replacement within each domain. They describe variation over the selected questions only. Each condition ran once per model per question. Related questions share methods, so these intervals do not describe variability over future model runs, provider versions or real-world cases. A one-answer difference is 1.67 percentage points. Treat this as a small engineering benchmark, not a model ranking or clinical validation.

## Reproduce the results

Use the repository checkout containing this report. The following command installs pinned dependencies in an isolated environment and rescans the saved trial files. No API credentials or model calls are needed.

```sh
uv run --no-project --python 3.14 --with biomathkit==2.0.0 --with httpx==0.29.0 --with pydantic==2.14.4 python benchmarks/calculations/report.py
```

[The evaluator](evaluate.py) contains the prompts, tool interface, parser, scoring and request limits. [The report generator](report.py) rejects missing and duplicate trials, compares the frozen protocol to the current code, checks reported model IDs, verifies input hashes and replays successful calls. The protocol SHA-256 for the published run is `85ae7e1d1d4c422ee3a13a8a976e3f79ce4638c2567f0f701b4379b4e6df0380`.

### Run a new paid evaluation

Set `BMK_BENCH_URL` to an HTTPS chat API base including its version path and supply `BMK_BENCH_KEY` through your environment. Use a fresh private directory for each run. These commands send synthetic questions to external providers and incur charges. Set your own spending limits at the provider. The script’s cost guard relies on optional router headers and cannot guarantee a hard cap.

```sh
uv sync --locked
uv run --no-sync python benchmarks/calculations/evaluate.py dist/benchmark-run --workers 8
uv run --no-sync python benchmarks/calculations/report.py --collect dist/benchmark-run --out dist/benchmark-report
```

If transport errors leave gaps, the same command resumes only missing entries. Preserve the protocol, use the same routes and record any interruptions. Results may change on a new run.
