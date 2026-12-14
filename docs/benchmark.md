# Can an AI report the right laboratory result?

**Unit conversion accuracy rose from 30.8% to 81.2%.** We gave GPT‑6.2 Sol, Claude Opus 5.5 and Gemma 4 the same 39 conversion questions. Out of 117 answers per condition, the models got 36 right alone, 89 with BioMathKit and 95 with the skill and verification.

[Try the live demo](https://biomathkit.com/demo) to see how a number, a missing inequality or an unreported nutrient can change an answer.

## Accuracy by question type

These five categories come from the 198 shared synthetic questions. Each percentage pools the three models’ answers. The last column includes BioMathKit, the agent skill and a draft check when possible.

| Question type | AI alone | With BioMathKit | With skill and verification |
|---|---:|---:|---:|
| Unit conversions | 30.8% | 76.1% | 81.2% |
| Mixed units | 28.0% | 73.3% | 72.0% |
| Multiple calculations | 26.3% | 52.6% | 57.9% |
| Changes over time | 75.0% | 88.3% | 96.7% |
| Nutrient forms | 61.7% | 100.0% | 78.3% |

The extra steps helped on questions about changes over time. On nutrient forms, the models scored 100.0% with tools and 78.3% with the skill and verification. The conditions differed in more than one way, so these results cannot isolate the effect of any single step.

[All nine categories and sample sizes](#results-by-question-type) · [Inspect individual replies](benchmark-explorer.html) · [Reproduce the comparison](https://github.com/tar1na/biomathkit/tree/v2.5.0/benchmarks/laboratory)

## Which results count?

On 14 December 2026 we tested BioMathKit 2.5.0 on 200 synthetic questions in three conditions. After the runs, we set the publication threshold at **more than 90% completion**. A model needed at least 541 of 600 scheduled trials recorded. We excluded four runs that stopped when provider quotas ran out. This selection can affect how well the results generalize.

Invalid model answers count as completed attempts and score as misses. Infrastructure failures are unavailable. We kept 1,798 records. Claude was missing a tool-assisted reply for L185 and Gemma a direct reply for L011 after retries. This leaves 198 questions with all three conditions recorded for all three models. A pass requires the right number, unit and qualifier together.

| Model | Completed trials |
|---|---:|
| GPT-6.2 Sol | 100.0% |
| Claude Opus 5.5 | 99.8% |
| Gemma 4 26B A4B IT (AWQ) | 99.8% |

## Shared questions across every model (198)

Direct answers used no tools. The second condition allowed up to two BioMathKit calls. The third added the skill and host verification of a draft when the model used a tool and supplied a checkable claim. A model could ignore the tools. The third condition tests these features together.

| Model | Direct | Tools | Skill and verification | Tools vs direct | Skill and verification vs direct |
|---|---:|---:|---:|---:|---:|
| GPT-6.2 Sol | 74.2% | 97.0% | 100.0% | +22.7 pp | +25.8 pp |
| Claude Opus 5.5 | 59.6% | 91.9% | 89.4% | +32.3 pp | +29.8 pp |
| Gemma 4 26B A4B IT (AWQ) | 18.7% | 40.4% | 45.5% | +21.7 pp | +26.8 pp |

Differences are percentage points computed before rounding. Invalid model output counts as incorrect. The shared comparison omits any question missing a completed condition for any model.

## What changed after a draft check?

The counts below refer only to drafts the verifier could recompute on the shared questions. They compare each draft with its own final answer, using the independent answer key for both. The verifier only sees model-selected inputs. A wrong input can produce a numerically consistent but incorrect answer.

| Model | Drafts checked | Wrong to correct | Correct to wrong | Net change |
|---|---:|---:|---:|---:|
| GPT-6.2 Sol | 189 | 0 | 0 | +0 |
| Claude Opus 5.5 | 169 | 0 | 0 | +0 |
| Gemma 4 26B A4B IT (AWQ) | 120 | 1 | 1 | +0 |

## Results by question type

These percentages pool model answers on the shared questions. Several items are variations of the same problem. This is a development benchmark and cannot establish clinical performance.

| Question type | Questions per model | Direct | Tools | Skill and verification |
|---|---:|---:|---:|---:|
| Unit conversions | 39 | 30.8% | 76.1% | 81.2% |
| Mixed units | 25 | 28.0% | 73.3% | 72.0% |
| Unsupported requests | 20 | 66.7% | 63.3% | 56.7% |
| Bounds, missing and zero | 15 | 64.4% | 80.0% | 84.4% |
| Kidney, liver and iron | 25 | 65.3% | 80.0% | 89.3% |
| Change over time | 20 | 75.0% | 88.3% | 96.7% |
| Nutrient forms | 20 | 61.7% | 100.0% | 78.3% |
| Panel conflicts | 15 | 66.7% | 73.3% | 86.7% |
| Multiple calculations | 19 | 26.3% | 52.6% | 57.9% |

## Coverage and sensitivity

The first three percentages below use every complete question for that model. The last three include all scheduled questions and count unavailable answers as misses. These are pessimistic lower bounds, particularly where a quota prevented requests from being sent. They do not measure performance on the unattempted questions.

| Model | Complete questions | Direct | Tools | Skill and verification | All direct | All tools | All skill and verification |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.2 Sol | 200 | 74.0% | 97.0% | 100.0% | 74.0% | 97.0% | 100.0% |
| Claude Opus 5.5 | 199 | 59.3% | 92.0% | 89.4% | 59.5% | 91.5% | 89.5% |
| Gemma 4 26B A4B IT (AWQ) | 199 | 18.6% | 40.2% | 45.2% | 18.5% | 40.0% | 45.5% |

Shared comparison exclusions include L011, L185.

## Same question, nearly a tenfold difference

We asked Gemma 4 to convert a synthetic creatinine result of **1.25 mg/dL** to µmol/L. In trial L007 the model reported **1,104.38 µmol/L** on its own. In a separate conversation it called `lab-conversion` with the correct analyte and units, then reported **110.5 µmol/L**.

Check the arithmetic with the [CDC conversion factor](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm). Multiplying 1.25 by 88.4 gives 110.5. [Inspect both replies and the tool arguments](benchmark-explorer.html#L007).

The scoring rule is strict. Some other answers missed by a small amount because they used different rounding or conversion factors. A benchmark miss alone says nothing about the clinical importance of a difference.

## What the verifier can miss

A successful replay means the proposed number agrees with the selected calculation and inputs. It cannot establish that the agent copied the original report correctly. In question L178, Gemma omitted the shared sample ID. The panel checker flagged uncertainty about whether the values came from one draw. Gemma treated the issue as an arithmetic contradiction and changed a correct answer to an incorrect one.

Among 478 checkable drafts on the shared questions, one changed from wrong to right and one from right to wrong. Differences between the second and third conditions include the effect of the skill, the model's choice of inputs and run-to-run variation. This single run cannot tell us how much any one component helped.

## Method and limitations

The GPT‑6.2 Sol deployment used OpenAI, Claude Opus 5.5 used Anthropic and Gemma 4 26B A4B IT used a local AWQ deployment. We used one final answer per question and condition. The scorer allows a numeric tolerance of 0.00001 relative or 0.00000001 absolute and requires the specified unit spelling and qualifier. For an impossible conversion the correct response requires a null number and unit plus the unsupported qualifier. That strict reporting rule explains why even a verbal refusal may fail.

Questions reuse templates. An exploratory Gemma pilot informed the response format and result-path handling. We excluded pilot replies and restarted the comparison with a frozen protocol. This development set cannot establish clinical accuracy, safety or performance on another deployment. Earlier articles about Claude reporting 6.9 describe a separate 60-question study with different scoring.

[Saved trials](https://github.com/tar1na/biomathkit/blob/v2.5.0/benchmarks/laboratory/trials.jsonl) · [Scoring rules](https://github.com/tar1na/biomathkit/blob/v2.5.0/benchmarks/laboratory/replay.py) · [Independent arithmetic checks](verification.md)

Protocol SHA-256 `fbddf487820ee409c5c374932931b1ee36c45f7c529d3c2965a4c0cd1ece0aae`
