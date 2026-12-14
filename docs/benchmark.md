# Can an AI report the right laboratory result?

**Unit conversion accuracy rose from 30.8% to 100.0%.** Each model answered 39 synthetic unit conversions. Across 117 answers per condition, the three models got 36 right alone, 111 with BioMathKit and 117 with the skill and verification.

[Try the live demo](https://biomathkit.com/demo) to see how a number, a missing inequality or an unreported nutrient can change an answer.

## Accuracy by question type

These percentages pool GPT‑6.2 Sol and Claude Opus 5.5 using BioMathKit 2.5.0 with Gemma 4 using 2.6.1 in full MCP mode. All three faced the same 198 questions and scoring rules. The interfaces differ, so the results describe each model with its tools.

| Question type | AI alone | With BioMathKit | With skill and verification |
|---|---:|---:|---:|
| Unit conversions | 30.8% | 94.9% | 100.0% |
| Mixed units | 28.0% | 96.0% | 92.0% |
| Multiple calculations | 26.3% | 71.9% | 73.7% |
| Changes over time | 75.0% | 91.7% | 86.7% |
| Nutrient forms | 61.7% | 98.3% | 96.7% |

All three models answered every supported unit conversion correctly with the skill and verification available. Mixed units, changes over time and nutrient forms scored higher with tools alone. Unsupported requests are scored separately from supported conversions.

[All nine categories and sample sizes](#results-by-question-type) · [Inspect individual replies](benchmark-explorer.html) · [Reproduce the scores](https://github.com/tar1na/biomathkit/tree/main/benchmarks/laboratory)

## Which results count?

The shared set contains 198 of the original 200 questions. L011 and L185 lacked a complete set of responses in the original comparison. An unusable final answer counts as a miss. Each deployment completed more than 90% of its scheduled trials.

| Model | Interface | Scheduled trials | Completion |
|---|---|---:|---:|
| GPT-6.2 Sol | 2.5.0 calculator menu | 600 | 100.0% |
| Claude Opus 5.5 | 2.5.0 calculator menu | 600 | 99.8% |
| Gemma 4 26B A4B IT (AWQ) | 2.6.1 full MCP | 594 | 100.0% |

## Shared questions across every model (198)

Direct answers used no tools. The second condition allowed up to two BioMathKit calls. The third added the skill and host verification of a draft when the model used a tool and supplied a checkable claim. A model could ignore the tools. The third condition tests these features together.

| Model | Direct | Tools | Skill and verification | Tools vs direct | Skill and verification vs direct |
|---|---:|---:|---:|---:|---:|
| GPT-6.2 Sol | 74.2% | 97.0% | 100.0% | +22.7 pp | +25.8 pp |
| Claude Opus 5.5 | 59.6% | 91.9% | 89.4% | +32.3 pp | +29.8 pp |
| Gemma 4 26B A4B IT (AWQ) | 16.7% | 74.2% | 78.3% | +57.6 pp | +61.6 pp |

Differences are percentage points computed before rounding. Invalid model output counts as incorrect. The shared comparison omits any question missing a completed condition for any model.

## Results by question type

These percentages pool model answers on the shared questions. Several items are variations of the same problem. This is a development benchmark and cannot establish clinical performance.

| Question type | Questions per model | Direct | Tools | Skill and verification |
|---|---:|---:|---:|---:|
| Unit conversions | 39 | 30.8% | 94.9% | 100.0% |
| Mixed units | 25 | 28.0% | 96.0% | 92.0% |
| Unsupported requests | 20 | 66.7% | 65.0% | 63.3% |
| Bounds, missing and zero | 15 | 62.2% | 95.6% | 93.3% |
| Kidney, liver and iron | 25 | 64.0% | 85.3% | 92.0% |
| Change over time | 20 | 75.0% | 91.7% | 86.7% |
| Nutrient forms | 20 | 61.7% | 98.3% | 96.7% |
| Panel conflicts | 15 | 62.2% | 82.2% | 95.6% |
| Multiple calculations | 19 | 26.3% | 71.9% | 73.7% |

## Gemma 4 across MCP layouts

The local Gemma 4 26B A4B IT (AWQ) deployment answered **16.7%** of the lab questions and **25.0%** of the separate 60 health questions correctly without tools. Full mode presents all 95 calculators by name. It scored highest on the lab questions. Compact mode scored highest on the health questions.

| MCP layout | Health with tools (60) | Lab with tools (198) | Lab with skill and verification (198) | Drafts checked |
|---|---:|---:|---:|---:|
| Grouped | 76.7% | 44.4% | 64.6% | 74 |
| Compact | 88.3% | 71.7% | 74.2% | 80 |
| Full | 83.3% | 74.2% | 78.3% | 77 |
| Search | 80.0% | 71.2% | 71.7% | 78 |

The health study scores a single number. The laboratory study also requires the exact unit spelling and qualifier. For an unsupported conversion the model must return a null number, a null unit and the unsupported qualifier. In full mode with the skill, Gemma passed just 4 of 20 such questions. Eight answers correctly identified an unsupported conversion but retained a unit.

[Choose an MCP layout](mcp.md) · [Inspect the Gemma records](https://github.com/tar1na/biomathkit/blob/main/benchmarks/mcp/gemma-2.6.1.jsonl)

## Same question, nearly a tenfold difference

We asked Gemma 4 to convert a synthetic creatinine result of **1.25 mg/dL** to µmol/L. In trial L007 the model reported **1,104.38 µmol/L** on its own. With BioMathKit it called the lab conversion tool and reported **110.5 µmol/L**.

Check the arithmetic with the [CDC conversion factor](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm). Multiplying 1.25 by 88.4 gives 110.5. [Inspect the replies](benchmark-explorer.html#L007).

## What the verifier can miss

A successful check means the proposed answer agrees with the selected calculation and inputs. It cannot establish that the agent copied the original report correctly. The third condition includes all final answers, even when the model skipped a tool or its draft could not be checked.

## Method and limitations

The GPT‑6.2 Sol deployment used OpenAI, Claude Opus 5.5 used Anthropic and Gemma 4 used a local AWQ deployment. The scorer allows a numeric tolerance of 0.00001 relative or 0.00000001 absolute. One final answer counts per question and condition. The model chose its own inputs and could attempt two calculations. MCP also allowed up to two discovery calls.

Questions reuse templates. The results describe these deployments and cannot establish clinical accuracy or isolate the effect of any single feature. The [health and nutrition benchmark](https://github.com/tar1na/biomathkit/tree/main/benchmarks/calculations) uses a separate question set and scoring rule.

[GPT and Claude trials](https://github.com/tar1na/biomathkit/blob/v2.5.0/benchmarks/laboratory/trials.jsonl) · [Scoring rules](https://github.com/tar1na/biomathkit/blob/main/benchmarks/laboratory/replay.py) · [Independent arithmetic checks](verification.md)

Laboratory protocol SHA-256 `fbddf487820ee409c5c374932931b1ee36c45f7c529d3c2965a4c0cd1ece0aae`

Gemma MCP records SHA-256 `c87033a2524f69e81f85906314c1ace95ce9119dd7e0ddc044869929dd1a7feb`
