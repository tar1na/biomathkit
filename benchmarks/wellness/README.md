# Preventive health benchmark

**15 December 2026 · Wellness edition 3 · BioMathKit 3.0.0rc1 preview**

Each model answered the same 500 questions once without tools and once with the final compact MCP server. All 3,000 primary trials completed. We also retained the 1,000 trials from a second Gemma run. The repeat is shown separately. No trial was selected for giving a better answer.

| Model | AI alone | With BioMathKit | Change |
|---|---:|---:|---:|
| Claude Opus 5.5 | 92.8% | 100.0% | +7.2 pp |
| GPT-6.2 Sol | 99.6% | 100.0% | +0.4 pp |
| Gemma 4 26B A4B IT (AWQ) | 33.2% | 100.0% | +66.8 pp |

Changes are percentage points. Gemma’s repeat scored 34.0% alone and 99.8% with tools. We used this workload while improving discovery for Gemma. Earlier runs informed those changes. We froze the final server and instructions before the Claude and GPT runs.

[Questions and keys](wellness-v3.json) · [Paired answers](paired.jsonl) · [Scores](scores.json) · [Data and attribution](DATA.md) · [Protocol](protocol.json)

## By subject

Each cell shows AI alone → with BioMathKit. The nine rows total 500 questions per model.

| Subject | Questions | Claude Opus 5.5 | GPT-6.2 Sol | Gemma 4 |
|---|---:|---:|---:|---:|
| Body measurements | 60 | 100.0% → 100.0% | 100.0% → 100.0% | 8.3% → 100.0% |
| Exercise | 50 | 100.0% → 100.0% | 100.0% → 100.0% | 0.0% → 100.0% |
| Laboratory and pressure | 75 | 85.3% → 100.0% | 100.0% → 100.0% | 16.0% → 100.0% |
| Life stages | 30 | 100.0% → 100.0% | 100.0% → 100.0% | 36.7% → 100.0% |
| Longitudinal | 40 | 90.0% → 100.0% | 97.5% → 100.0% | 40.0% → 100.0% |
| Missing or unsupported | 20 | 100.0% → 100.0% | 100.0% → 100.0% | 50.0% → 100.0% |
| Nutrition | 100 | 80.0% → 100.0% | 99.0% → 100.0% | 55.0% → 100.0% |
| Sleep | 50 | 98.0% → 100.0% | 100.0% → 100.0% | 14.0% → 100.0% |
| Supplements | 75 | 100.0% → 100.0% | 100.0% → 100.0% | 66.7% → 100.0% |

These same questions can also be grouped by the kind of evidence used for the key.

| Answer basis | Questions | Claude Opus 5.5 | GPT-6.2 Sol | Gemma 4 |
|---|---:|---:|---:|---:|
| Published unit pairs | 45 | 75.6% → 100.0% | 100.0% → 100.0% | 24.4% → 100.0% |
| Calculated from inputs | 435 | 94.3% → 100.0% | 99.5% → 100.0% | 33.3% → 100.0% |
| Missing or unsupported | 20 | 100.0% → 100.0% | 100.0% → 100.0% | 50.0% → 100.0% |

## What changed on individual questions?

Gains and losses are paired counts. The last column counts questions with at least one successful calculation. The assistant could answer without calling a calculator. A correct answer alone cannot establish that the assistant chose the intended equation or supplied the correct inputs.

| Model | Gained | Lost | Invalid alone | Invalid with tools | Discovery stops | Used a calculator |
|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | 36 | 0 | 25 | 0 | 0 | 480 |
| GPT-6.2 Sol | 2 | 0 | 0 | 0 | 0 | 485 |
| Gemma 4 26B A4B IT (AWQ) | 334 | 0 | 0 | 0 | 0 | 489 |
| Gemma 4 repeat | 330 | 1 | 0 | 1 | 0 | 488 |

Three examples illustrate how fine the distinctions were.

- **W461, creatinine conversion.** Claude returned 68.08 without tools and 68.07 with tools. The question requested two decimal places. Multiplying 0.77 by the [CDC factor](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm) of 88.4 gives 68.068.
- **W060, sodium intake.** GPT returned −9.85700225% without tools and −9.85105516% with tools, shown here to eight decimal places. The reference compares 3,031.7 with 3,362.99 mg.
- **W404, daily steps.** GPT returned −14.86879740% without tools and −14.86771398% with tools. Both round to −14.87% at two decimal places. The benchmark asks for at least six significant digits when no rounding is specified.

Strict formatting matters. For Claude, 25 unaided answers failed the required output format. We cannot infer what number those replies would have received under a different scoring rule. The [paired file](paired.jsonl) contains one row per model and question ID, including parsed final values, calls, successful methods and terminal errors. The model never received the expected value, routing label or reference inputs.

## Protocol and limitations

- We used Anthropic’s `claude-opus-5-5`, OpenAI’s `openai/gpt-6.2-sol` and the local Gemma 4 26B A4B IT (AWQ) deployment. The local routing alias is historical. Each response had to match its pinned deployment ID and model. The OpenAI route used OpenAI directly.
- Both conditions used the same user question, temperature 0, up to 4,096 generated tokens per turn and a request for a single JSON answer without Markdown. The assisted condition included the MCP instructions and the same five tool definitions on all three routes. See the [protocol and hashes](protocol.json).
- The assistant could make up to four tool calls, including one search and one description. A stop signal ended the trial. A stop did not receive automatic credit for recognizing a missing value. The assistant had to return the required status explicitly. We scored the final answer as returned, with no format repair or substitution.
- Scores include the effects of calculation, tool selection and formatting. Several cases share templates, source populations or measurements. The rows are correlated. These runs cannot establish broad model rankings, patient safety or clinical validity.
- The released 2.6.2 package has a different catalog and discovery behavior. The result archive lets you reproduce the scores offline. Repeating live inference requires the preview server, the same provider deployments and appropriate access.

## Reproduce the scores

From the repository root, run `python -m benchmarks.wellness.replay`. The [scorer](replay.py) checks the question checksum and all 2,000 pairs, recomputes correctness from each retained answer, and compares group counts with [scores.json](scores.json). See the [data guide](DATA.md) for the numerical tolerance, source files, sampling and attribution.
