# Can an agent report the right number in the right unit?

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

Omit the model and count options for 7,200 trials over the twelve historical routes. Reuse an output directory to resume an unchanged protocol. The output includes a frozen protocol, individual trials, model-generated arguments and aggregate results. Inspect routing and failures before publishing. Repeated templates test arithmetic and reporting across input variations. They are correlated and do not estimate clinical performance.
