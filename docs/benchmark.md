# Can an AI report the right laboratory result?

**Unit conversion accuracy rose from 33.3% to 100.0%.** Each model answered 39 synthetic unit conversions. Across 117 answers per condition, the three models got 39 right alone, 116 with BioMathKit and 117 with the skill and verification.

[Try the live demo](https://biomathkit.com/demo) to see how a number, a missing inequality or an unreported nutrient can change an answer.

## Accuracy by question type

GPT‑6.2 Sol, Claude Opus 5.5 and Gemma 4 answered the same 198 questions. Both tool conditions used BioMathKit 2.6.1 in full MCP mode with all 95 calculators. These percentages pool the three models’ final answers.

| Question type | AI alone | With BioMathKit | With skill and verification |
|---|---:|---:|---:|
| Unit conversions | 33.3% | 99.1% | 100.0% |
| Mixed units | 24.0% | 100.0% | 100.0% |
| Multiple calculations | 24.6% | 86.0% | 82.5% |
| Changes over time | 73.3% | 91.7% | 86.7% |
| Nutrient forms | 63.3% | 98.3% | 96.7% |

The conversion category covers requests with a supported conversion. We scored incompatible requests separately. The last column includes every final reply, including cases with no completed draft check.

[All nine categories and sample sizes](#results-by-question-type) · [Inspect individual replies](benchmark-explorer.html) · [Reproduce the scores](https://github.com/tar1na/biomathkit/tree/main/benchmarks/laboratory)

## Which results count?

Each model had 594 scheduled trials across three conditions. We kept the original 198 shared question IDs, excluding L011 and L185. Unusable replies count as misses. The host can check a draft only when it has a valid calculation and a usable result field.

| Model | Provider | Completion | Draft checks completed |
|---|---|---:|---:|
| GPT-6.2 Sol | OpenAI | 100.0% | 99 |
| Claude Opus 5.5 | Anthropic | 100.0% | 188 |
| Gemma 4 26B A4B IT (AWQ) | Local AWQ | 100.0% | 77 |

## Shared questions across every model (198)

Direct answers used no tools. The second condition allowed up to two BioMathKit calls. The third added the skill and host verification of a draft when the model used a tool and supplied a checkable claim. A model could ignore the tools. The third condition tests these features together.

| Model | Direct | Tools | Skill and verification | Tools vs direct | Skill and verification vs direct |
|---|---:|---:|---:|---:|---:|
| GPT-6.2 Sol | 72.7% | 100.0% | 100.0% | +27.3 pp | +27.3 pp |
| Claude Opus 5.5 | 60.6% | 99.5% | 99.5% | +38.9 pp | +38.9 pp |
| Gemma 4 26B A4B IT (AWQ) | 16.7% | 74.2% | 78.3% | +57.6 pp | +61.6 pp |

Differences are percentage points computed before rounding. Invalid model output counts as incorrect. The shared comparison omits any question missing a completed condition for any model.

## Results by question type

These percentages pool model answers on the shared questions. Several items are variations of the same problem. This is a development benchmark and cannot establish clinical performance.

| Question type | Questions per model | Direct | Tools | Skill and verification |
|---|---:|---:|---:|---:|
| Unit conversions | 39 | 33.3% | 99.1% | 100.0% |
| Mixed units | 25 | 24.0% | 100.0% | 100.0% |
| Unsupported requests | 20 | 65.0% | 68.3% | 71.7% |
| Bounds, missing and zero | 15 | 57.8% | 100.0% | 97.8% |
| Kidney, liver and iron | 25 | 68.0% | 88.0% | 92.0% |
| Change over time | 20 | 73.3% | 91.7% | 86.7% |
| Nutrient forms | 20 | 63.3% | 98.3% | 96.7% |
| Panel conflicts | 15 | 62.2% | 80.0% | 100.0% |
| Multiple calculations | 19 | 24.6% | 86.0% | 82.5% |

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

We pinned GPT‑6.2 Sol to `openai/gpt-6.2-sol` and Claude Opus 5.5 to `claude-opus-5-5` on Anthropic. We checked the deployment ID and returned model for each response. Gemma 4 ran locally with AWQ quantization. The scorer allows a numeric tolerance of 0.00001 relative or 0.00000001 absolute. One final answer counts per question and condition. Each model chose its own inputs and could attempt two calculations. A model could also answer without a tool call.

Questions reuse templates. The results describe these deployments and cannot establish clinical accuracy or isolate the effect of any single feature. The [health and nutrition benchmark](https://github.com/tar1na/biomathkit/tree/main/benchmarks/calculations) uses a separate question set and scoring rule.

[GPT and Claude MCP records](https://github.com/tar1na/biomathkit/blob/main/benchmarks/mcp/cloud-2.6.1.jsonl) · [Scoring rules](https://github.com/tar1na/biomathkit/blob/main/benchmarks/laboratory/replay.py) · [Independent arithmetic checks](verification.md)

GPT and Claude MCP records SHA-256 `7b0df3aea068294bd6f80fd5c1672b81d2b511c51678d758282030053c5ffc1b`

Gemma MCP records SHA-256 `c87033a2524f69e81f85906314c1ace95ce9119dd7e0ddc044869929dd1a7feb`

## Preventive health benchmark

A separate test used 500 questions based on published data, including meals, sleep, activity and lab values. We tested the five-tool compact MCP layout in the BioMathKit 3.0.0rc1 preview.

| Model | AI alone | With BioMathKit | Change |
|---|---:|---:|---:|
| Claude Opus 5.5 | 92.8% | 100.0% | +7.2 pp |
| GPT-6.2 Sol | 99.6% | 100.0% | +0.4 pp |
| Gemma 4 26B A4B IT (AWQ) | 33.2% | 100.0% | +66.8 pp |

Changes are in percentage points. The models had to return a correctly formatted JSON answer. Of Claude’s 36 unaided misses, 25 failed that format check. GPT missed two percentage changes. Discovery stops and invalid replies counted as misses. We refined the adapter using Gemma on this question set before testing Claude and GPT. The Gemma repeat scored 34.0% alone and 99.8% with tools. These are development results. They cannot establish clinical validity.

[Review the 500 questions, recorded results and source data](https://github.com/tar1na/biomathkit/tree/main/benchmarks/wellness)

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

This test used compact MCP with the optional optimizer. The [Claude Desktop extension](mcp.md#claude-desktop) includes the optimizer. For a CLI installation, [add the optimization extra](mcp.md#troubleshooting) and start `biomathkit mcp --mode compact`.

[Explore the nutrition benchmark](https://biomathkit.com/#nutrition-benchmark) · [Read the report](https://biomathkit.com/downloads/nutrition/Nutrition-benchmark.pdf) · [Download all runs and scoring code](https://biomathkit.com/downloads/nutrition/Nutrition-evidence.zip)

## Health and nutrition benchmark

In the separate 60-question comparison, 11 of 12 models improved. It used different software versions and scoring rules. [See all 12 models](https://biomathkit.com/#health-benchmark).
