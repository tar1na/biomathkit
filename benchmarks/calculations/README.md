# Does calculator access change the answer?

**13 December 2026 · BioMathKit 2.0.0 · 60 questions · 12 models · 1,436 completed trials**

We asked each model to solve the same 60 synthetic problems in two conditions. An answer counted only if the **model’s final response** passed the scoring rule. The tool’s output and the model’s answer can differ.

| Group | Question-by-question results | Saved trials |
|---|---|---|
| Original three models | [Results](results.md) | [360 trials](trials.jsonl) |
| Nine additional models | [Results](additional.md) | [1,076 trials](additional.jsonl) |

Both runs use the same [questions and protocol](protocol.json) and [reference calculations](cases.py). The [additional model list](additional.py) replaces only the three route IDs in the original protocol.

## What changed with calculator access?

**The same score can hide very different failure modes.** Qwen3.5 Omni Plus and Kimi K3.1 Pro both reached 100.0% accuracy with calculator access. Qwen had returned 38 wrong values without it. Kimi had run out of tokens on 11 questions and answered the other 49 correctly. The [error breakdown](additional.md#why-answers-missed) separates wrong values, token limits, malformed answers and invalid tool sequences.

**For local AI, the quantized Gemma 4 run is a useful example.** Its accuracy rose from 28.3% to 90.0%. On 39 questions a miss became a pass. On two, a pass became a miss. In both [Q08](additional.md#q08--food) and [Q16](additional.md#q16--diet-and-energy), Gemma supplied invalid tool arguments twice and returned no usable final answer. Four questions missed in both conditions. This single deployment cannot predict how other local models or quantizations will perform.

**A correct answer can come from the model even when the tool didn’t supply it.** In [Q06](additional.md#q06--food), Qwen4 35B A3B sent the serving’s protein content but left out its calories. BioMathKit could calculate protein per serving and had no value for protein per 1,000 kcal. Qwen still answered 78.6096, which passed. The [tool-use table](additional.md#tool-use-and-answer-format) counts a valid call and gives no credit for the requested field in the replay column.

## Original three models

Across 180 model–question pairs, 13 answers changed from incorrect to correct with calculator access. Two changed from correct to incorrect. One missed in both conditions. All three models handled the ten food questions correctly in both conditions.

The models requested a tool on 174 of 180 assisted trials. They obtained a valid result on 171. Replaying those 171 calls with the recorded arguments produced a passing result for the requested field every time. Three of the final answers on those trials still missed.

- [Q20](results.md#q20--diet-and-energy) asked for a 2023 dietary energy estimate. Claude supplied the correct inputs and received 2,779.2 kcal/day, then returned 3,020.74. The direct answer also missed.
- [Q28](results.md#q28--body-and-growth) produced a valid body-fat calculation. GPT’s final response had no usable answer under the parser rule. We counted it as a miss.
- [Q48](results.md#q48--laboratory) asked for the Martin–Hopkins divisor. Claude gave the correct value of 7 directly. With the tool it received 7 and answered 6.9.

For an integration, keep the structured result, selected method, inputs and units available to the user. When possible, render the numeric field directly and let the model explain it.

## Study design

We wrote ten questions in each of six areas. Food, diet and energy, body and growth, cardiovascular, laboratory, and time series together cover 45 of BioMathKit’s 74 methods. The questions include straightforward scaling, equation selection, published coefficients, reference lookups, an incomplete meal and irregularly sampled measurements. They are original synthetic examples with no patient records. No tools were allowed to access the network, files or arbitrary code on the models’ behalf.

Both groups used LiteLLM routes through an OpenAI-compatible chat completions interface. The first three rows describe the original group.

| Model label | Requested and reported route |
|---|---|
| OpenAI GPT-6.2 Sol | `gpt-6.2-sol` |
| Anthropic Claude Opus 5.5 | `claude-opus-5-5` |
| Google Gemini 4 Argon | `gemini-4-argon` |
| Gemma 4 26B A4B IT (AWQ) | `gemma27-3-27b` |
| Qwen4 Max | `qwen4-max` |
| Qwen4 35B A3B | `qwen4-35b-a3b` |
| Qwen3.8 Omni Flash | `qwen3.8-omni-flash` |
| Qwen3.5 Omni Plus | `qwen3.5-omni-plus` |
| GLM-5.4 | `glm-5.4` |
| Kimi K3.1 Pro | `kimi-k3.1-pro` |
| Grok 4.6 | `grok-4.6` |
| GPT-OSS 120B | `gpt-oss-120b` |

The deployment operator identified the Gemma alias as `gemma-4-26B-A4B-it-AWQ`. This score applies to that quantized deployment. The only available DeepSeek route was an OCR model that rejected the tool interface, so we have no paired DeepSeek score.

We selected general chat routes with a working tool round trip. We excluded one further route from the published group after observing that it produced no usable assisted answers. The selection was exploratory. Four rows share the Qwen family, so we report each model separately.

All 539 responses in the original group and all 1,578 responses in the additional group reported the requested route ID. The underlying provider snapshots, routing policy and hidden inference settings were not independently observable. We used the route defaults for sampling and reasoning, with a 4,096-token output cap per completion. The shuffle seed controls request order only.

We ran the additional routes in concurrent batches. The order can differ between a fresh run and a resumed run. The [adapter](additional.py) omits `provider_specific_fields` on GPT-OSS assistant history because that endpoint rejected its own optional metadata. This leaves the question, tool arguments, tool results and final instruction unchanged. We resumed requests after transport failures and raised timeouts for slow routes. To avoid proxy timeouts, we streamed text in 36 trials. We joined the content chunks before applying the same parser. The saved rows mark those trials with `stream_text`. No completed answer was replaced.

Each trial started in a fresh conversation with the same system instruction and question text across conditions. The task was to return one value in a specified unit. The reference answer, canonical arguments and scoring function stayed outside the messages sent to the model.

- **Direct.** No external tools were supplied. The model had one completion.
- **With BioMathKit.** The model could call a local `calculate` function. It saw the names and compact input signatures of calculators used anywhere in that question’s domain. It had to select the method and construct the inputs. The harness executed only a permitted function, using the Python library. It returned the structured result or a generic validation error. An invalid request allowed one correction. A successful call ended tool access. Up to three completions were possible. We scored the final response even if the model never used a tool.

The assisted condition includes a domain shortlist, input schema help and extra turns. This measures the whole integration under those conditions. It does not isolate arithmetic alone or measure tool discovery across the full MCP catalog.

## Scoring and verification

[The answer key](cases.py) uses separately written arithmetic, published equations and table values. It imports no BioMathKit code. See the calculator links in [the results](results.md) for formulas and [the bibliography](../../docs/references.md) for sources. Before inference, the harness checked the keyed fields against BioMathKit 2.0.0 within 0.00000001 absolute error, except Q30, which allows 0.001 percentile points for rounding in the [CDC data file](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm). That design favors supported methods with known inputs. The key is a consistency check by the project, without independent clinical adjudication.

A preliminary 12-trial formatting pilot was excluded in full. Some responses surrounded their JSON with prose. Before the fresh scored run, we fixed the parser, prompts, questions and thresholds. The parser reads the last JSON answer object, permits surrounding prose and requires a finite number or explicit null. No answer was selected by proximity to the reference. The runner stored the extracted JSON, final value or failure status, model IDs, tool decisions and successful input payloads. Full conversations and private reasoning are excluded. The saved records support rescoring and tool replay, but cannot independently audit the original text extraction.

The primary numeric rule is `abs(answer − reference) ≤ max(0.001, 0.01 × abs(reference))`, in the requested output unit. Q07 requires an explicit null, Q40 an exact integer point total and Q48 an exact table factor. A malformed response always fails. The sensitivity table varies the relative tolerance with an absolute floor equal to one tenth of the relative tolerance. We included all completed pairs, including token-limit stops with no usable answer and invalid tool sequences. The [list of timeouts](timeouts.json) identifies the unavailable direct responses. The router also returned HTTP 403 on the last Qwen3.8 Omni Flash attempt for Q54. We kept each corresponding assisted response in the trial file and tool-use table, outside the paired scores. The completed pairs may favor easier problems for these two models. There was no best-of selection or retry based on correctness.

The 95% resampling ranges use 10,000 paired, stratified bootstrap draws with seed 65279. Each draw resamples the available question pairs with replacement within each domain, preserving the number of pairs per domain. They describe variation over the selected questions only. Each scored pair used one completed run per condition. Related questions share methods, so these intervals do not describe variability over future model runs, provider versions or real-world cases. For a model with 60 pairs, one answer changes the score by 1.67 percentage points. Treat this as a small engineering benchmark, not a model ranking or clinical validation.

## Reproduce the results

Use the repository checkout containing this report. These commands install pinned dependencies in an isolated environment and check both sets of saved trials. No API credentials or model calls are needed.

```sh
uv run --no-project --python 3.14 --with biomathkit==2.0.0 --with httpx==0.29.0 --with pydantic==2.14.4 python benchmarks/calculations/report.py
uv run --no-project --python 3.14 --with biomathkit==2.0.0 --with httpx==0.29.0 --with pydantic==2.14.4 python benchmarks/calculations/report.py --additional
```

[The evaluator](evaluate.py) contains the prompts, tool interface, parser, scoring and request limits. [The report generator](report.py) rejects missing and duplicate trials, compares the frozen protocol to the current code, checks reported model IDs, verifies input hashes and replays successful calls. The protocol SHA-256 for the published run is `85ae7e1d1d4c422ee3a13a8a976e3f79ce4638c2567f0f701b4379b4e6df0380`.

Replay verifies the SHA-256 digest of the published protocol. The independent formulas can produce tiny rounding differences on different platforms. Only recomputed floating-point reference values may differ, with relative and absolute tolerances of 1e-12. The scorer always uses the exact saved values. Questions, prompts, calculator inputs and scores remain unchanged.

### Run a new paid evaluation

Set `BMK_BENCH_URL` to an HTTPS chat API base including its version path and supply `BMK_BENCH_KEY` through your environment. Use a fresh private directory for each run. These commands send synthetic questions to external providers and incur charges. Set your own spending limits at the provider. The script’s cost guard relies on optional router headers and cannot guarantee a hard cap.

```sh
uv sync --locked
uv run --no-sync python benchmarks/calculations/evaluate.py dist/benchmark-run --workers 8
uv run --no-sync python benchmarks/calculations/report.py --collect dist/benchmark-run --out dist/benchmark-report
uv run --no-sync python benchmarks/calculations/additional.py dist/additional-run --workers 8
uv run --no-sync python benchmarks/calculations/report.py --additional --collect dist/additional-run --out dist/additional-report
```

If transport errors leave gaps, the same command resumes only missing entries. For slower deployments, `additional.py` accepts `--timeout` in seconds and `--stream-text` for turns without tools. Preserve the protocol, use the same routes and record any interruptions. Results may change on a new run.

To test a different deployment, set `MODEL_ID` to its exact chat route. The runner first checks a tool call and follow-up, then runs the same 60 pairs. A failed check stops the run before scoring.

```sh
uv run --no-sync python benchmarks/calculations/additional.py dist/one-run --model "$MODEL_ID"
uv run --no-sync python benchmarks/calculations/report.py --model "$MODEL_ID" --collect dist/one-run --out dist/one-report
```
