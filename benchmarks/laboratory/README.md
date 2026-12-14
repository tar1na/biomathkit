# Can an agent report the right number in the right unit?

[Current results](../../docs/benchmark.md) · [Interactive comparison](https://tar1na.github.io/biomathkit/benchmark-explorer.html) · [Gemma MCP records](../mcp/gemma-2.6.1.jsonl)

## Full MCP comparison · BioMathKit 2.6.1

Run `python -m benchmarks.laboratory.published` to rescore the [GPT and Claude answers](../mcp/cloud-2.6.1.jsonl) and [Gemma answers](../mcp/gemma-2.6.1.jsonl) offline and generate the tables and explorer. The original shared question IDs exclude L011 and L185. Each model contributes 594 records. The checks reject unknown or duplicate IDs, missing conditions, changed record files and unexpected routes.

All three models answered the same 198 synthetic questions alone, with full MCP and with full MCP plus the [agent skill](../../skills/biomathkit/SKILL.md) and draft verification. Each conversation started fresh. The host supplied the same question and JSON answer format across conditions. Both MCP conditions exposed the 95 local tools through their names, descriptions and input schemas. The model chose its arguments with up to two calculation calls. No reference answer was provided. In the skill condition the model could identify a result field in its draft. The host attempted to verify it against the last successful calculation. The check status records whether a check completed. Accuracy always uses the final answer, including invalid replies as misses.

We used the LiteLLM routes `openai/gpt-6.2-sol` on OpenAI, `claude-opus-5-5` on Anthropic and `gemma27-3-27b` on a local Gemma 4 26B A4B IT (AWQ) deployment. The runner checked the model and pinned deployment ID on every response. We used route defaults and a 4,096-token output cap per completion. The published records include parsed answers and tool call summaries. They omit credentials, raw conversations and provider reasoning.

## Original 2.5.0 protocol

Only deployments completing more than 90% of the scheduled trials entered the comparison. The threshold was applied after collection. The 1,798 retained trials are available in [the original study](https://github.com/tar1na/biomathkit/tree/v2.5.0/benchmarks/laboratory).

This 2.5 experiment uses 200 synthetic questions. No human records enter model prompts. The published 60-question benchmark is a separate experiment.

| Question type | Cases |
|---|---:|
| Laboratory conversion | 40 |
| Mixed units in one panel | 25 |
| Incompatible transformations | 20 |
| Missing values, bounds and measured zero | 15 |
| Kidney, liver and iron calculations | 25 |
| Longitudinal comparisons | 20 |
| Supplement and nutrient forms | 20 |
| Panel inconsistencies | 15 |
| Multi-step calculations | 20 |

The [case generator](cases.py) fixes the questions and independent targets before any model runs. [Verification notes](../../docs/verification.md) describe the source comparisons. The [runner](run.py) compares a direct answer, access to a limited catalog of BioMathKit tools and the same catalog with the agent skill and automatic verification of the draft against the last selected result. Models request calculations with a JSON command and choose their arguments. Each arm gets the same question. Up to two calculation calls are available. When no tool was called, there is no draft to verify against a calculation. The scorer sees only the final answer. Verification does not reveal the answer key.

A pass requires the requested unit spelling, comparator and a finite number within relative tolerance 0.00001 or absolute tolerance 0.00000001. Missing data, bounds and incompatible requests have distinct scoring rules. An unsupported request requires null answer, null unit and comparator `unsupported`. A missing value retains the destination unit. The consistency question reports 1 for a conflict and 0 otherwise. In addition to accuracy, the report breaks out units, numeric agreement, refusal, preservation of missing or qualified values and fidelity to tool results. Infrastructure failures remain unscored and visible. Per-model percentages use only question IDs with all three arms recorded.

Run from the checkout with the development dependencies installed.

```sh
python -m benchmarks.laboratory.replay
pytest -q benchmarks/laboratory
```

The first command checks all 200 reference answers. Tests simulate the three conditions to exercise the protocol. Neither command makes model calls or estimates model accuracy.

For a real run supply an HTTPS OpenAI-compatible base URL ending in the appropriate API prefix in `BMK_BENCH_URL` and an API key in `BMK_BENCH_KEY`. Use a provider-side spending limit. The `--cap` argument only stops new calls after reported costs cross the threshold in this invocation. Missing cost headers, in-flight calls and resumed runs can lead to additional spend.

```sh
python -m benchmarks.laboratory.run --out tmp/lab-trials --cap 5 --models qwen4-35b-a3b --count 10
```

Select model IDs explicitly. The frozen protocol lists historical routes for replay compatibility. It does not activate them. The default count is 200 questions per selected model in each of the three conditions. HTTP 401, 402 or 403 suspends further requests from that runner, including when a provider exhausts its free quota. Reuse an output directory to resume an unchanged protocol. The output includes a frozen protocol, individual trials, model-generated arguments and aggregate results. Inspect routing and failures before publishing. Repeated templates test arithmetic and reporting across input variations. They are correlated and do not estimate clinical performance.

The summary lists each unavailable trial by model, condition and question ID. HTTP failures, a wrong serving route and malformed provider responses can be retried by resuming. Invalid model output, ambiguous JSON and token-limit failures count as incorrect answers. The runner checks stored scores against the independent targets before resuming. Its offline tests simulate transport errors and a successful retry without accessing a provider.

## Audit a run

```sh
python -m benchmarks.laboratory.report tmp/lab-trials
```

The report command verifies the protocol, replays saved tool arguments, recomputes draft checks and scores, then writes `results.md` alongside the trials. The table shows how many replies could be compared with the model's chosen tool output. An invalid reply has no comparable numeric claim. The audit can reproduce an invalid-output classification from an absent answer, but the runner does not retain invalid response text.

The protocol accepts a single JSON object, either plain or enclosed in one Markdown code fence. It rejects duplicate keys, nonfinite numbers and extra text. Question order is fixed by seed and interleaves groups. Increasing the count continues the same question order. Exploratory trials used to develop the format and the single-observation verifier are excluded from the frozen run.

The offline suite also compares nine published 95% reference-change values from [Table 3 of a laboratory delta-check study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7755783/). Each estimate agrees within the interval implied by the two-decimal CV inputs and published result. The largest absolute difference using the displayed CVs is 0.01034 percentage points. These coefficients are test fixtures and provide no default for another laboratory.

### Compare matched questions across models

When the same frozen suite runs in separate directories, pass each directory once. The comparison checks the saved protocol and replays the structured records before scoring.

```sh
python -m benchmarks.laboratory.compare tmp/model-a tmp/model-b --out tmp/comparison.md
```

The main table uses only questions with three recorded conditions for every model. The report also shows per-model paired results, a sensitivity analysis treating missing responses as incorrect, and changes between verified drafts and final answers. A model can supply the wrong arguments and still repeat the result faithfully.

### Check the deployment in LiteLLM

Use `--pin-litellm` with a single model and one directory per deployment. The runner resolves the model through `model/info`, records a fingerprint of the deployment ID and checks that ID and the model name on each response. A mismatch suspends the route. An existing pinned directory cannot be resumed on a different deployment. Credentials stay in the environment.

```sh
python -m benchmarks.laboratory.run --pin-litellm --models gpt-6.2-sol --out tmp/openai-sol --count 10 --cap 5
```

With this flag GPT‑6.2 Sol requests use only `openai/gpt-6.2-sol`. The OpenAI provider and underlying model have to match before inference. Bare aliases, Azure deployments, missing route metadata and duplicate routes fail the check. Review the intended provider for each additional model before running it.

### Inspect answers offline

```sh
python -m benchmarks.laboratory.view tmp/model-a tmp/model-b --out tmp/answers.html
```

Open the HTML file locally to compare shared questions, switch to all available pairs per model, and inspect individual answers and calls. The report embeds the synthetic questions and parsed model outputs. Review model-generated content before sharing.
