# Gemma 4 with preventive calculations

This local evaluation pairs the same questions across conditions. It is separate from the published laboratory and health benchmarks. The clinical questions come from [MedCalc-Bench Verified](https://huggingface.co/datasets/nsk7153/MedCalc-Bench-Verified) with the [1.0.8 evaluator](https://github.com/nikhilk7153/MedCalc-Bench-Verified/tree/v1.0.8). Our [original wellness questions](wellness.json) are synthetic arithmetic templates. They test this particular model, tool layout and calling policy.

**New runs use [edition 3](wellness-v3.json).** All 500 questions now use published data. The [data guide](DATA.md) links each group to its source and describes the selection, scoring, limitations and attribution. The [source audit](AUDIT.md) covers the earlier synthetic cases. The historical clinical comparison below still uses wellness edition 1.

## Edition 3 · Local Gemma 4 development runs

The [500 public-data questions](DATA.md) stayed fixed throughout tuning. This is a regression test on one Gemma 4 26B A4B IT (AWQ) deployment. We used the same strict JSON parser, numeric tolerances and four-call limit in every row. Each condition in each row has a denominator of 500. A stop and an invalid final response both score as misses.

| Setup | AI alone | Compact MCP | MCP stops | Invalid MCP replies |
|---|---:|---:|---:|---:|
| Original prompt and server | 1.4% | 2.6% | 208 | 277 |
| Explicit JSON, original server | 33.2% | 54.4% | 137 | 12 |
| Original prompt, first server revision | 1.4% | 75.8% | 0 | 121 |
| Explicit JSON, first server revision | 33.2% | 98.2% | 0 | 9 |
| Explicit JSON, final revision | 33.2% | 100.0% | 0 | 0 |
| Final setup repeated | 34.0% | 99.8% | 0 | 1 |

The explicit instruction asks for a raw JSON object beginning and ending with braces. Both conditions received it in the rows marked explicit. We kept the original prompt control for the first server revision and reused one explicit-prompt control for the two server revisions. The last row is a new pair of runs with the client requesting no caching. The rows overlap and must not be pooled.

The original server is from commit `4127271`. Its 54.4% result with explicit JSON isolates an important formatting effect. The first revision made calculator IDs visible before discovery, clarified neighboring methods and provided nutrient keys. The final revision clarified how to handle unavailable conversions, sleep intervals and overlapping search terms. The model still selects its own tools and inputs. Only the question, instructions, tool definitions and any tool replies reach the model. We never replace a final answer with a tool result.

The first final run answered all 500 correctly, including all 20 status questions. Of the 500, 489 had a successful calculator call. Of those, 483 used the mapped method. Six used another applicable nutrient method. Eleven status answers required no successful calculation. The repeat answered 499 correctly. A correct answer does not establish that every intermediate argument or tool choice was appropriate.

**Limits.** The 500 questions are related examples from nine subject groups, and their failure patterns informed these revisions. In separate checks on the [28 existing MCP fixtures](../mcp/compare.py), the original adapter answered 19 correctly and the final one answered 25 with the same explicit output instruction. Those fixtures are also development checks. No independent external test or clinical validation is implied. The trade-off is a larger initial context for clients that forward the method index.

## Local results on 15 December 2026 · Wellness edition 1

| Questions | N | AI alone | Compact | Compact with specialist methods |
|---|---:|---:|---:|---:|
| Wellness | 500 | 32.8% | 55.0% | — |
| MedCalc, all | 1,100 | 39.5% | 22.2% | 28.5% |
| Standard method families | 360 | 49.4% | 67.8% | 68.9% |
| All represented families | 580 | 43.1% | 42.1% | 54.1% |
| Previously represented families | 260 | 46.5% | 77.3% | 79.6% |
| Newly represented standard families | 100 | 57.0% | 43.0% | 41.0% |
| Specialist families alone | 220 | 32.7% | 0.0% | 30.0% |
| Outside both catalogs | 520 | 35.6% | 0.0% | 0.0% |

Coverage rows overlap. The [mapping](mapdata.py) describes question families. It does not guarantee that the case states all preconditions. For example, the pregnancy calendar requires a confirmed cycle length or an established due date. The laboratory method requires explicit baselines. MedCalc IDs 63 and 66 use gap excess, while the separate delta gap field also subtracts the bicarbonate deficit. ID 62 uses a different adjusted-weight convention and is outside this mapping.

With standard compact MCP, 131 clinical misses became correct and 322 correct answers became misses. With the larger catalog those counts were 171 and 292. The harness stops when discovery indicates an unavailable method, ambiguity or missing information, or the model exceeds the discovery limit. This ended 771 and 594 clinical trials, respectively, including all 520 questions outside both catalogs. These trials count as misses. The runner cannot establish that the agent would independently explain each limitation correctly.

The earlier 2.6.2 run scored 41.3% alone and 31.9% with compact MCP across all 1,100 questions. It scored 54.2% and 81.2% on the earlier 260-question subset. That run allowed repeated discovery. The new baseline was run afresh with the same direct prompt before changing the local package. Results reflect both model variation and protocol differences. The 3.0.0rc1 preview subsequently narrowed the cycle-length input range to 21–35 days using the [NHS reference](https://www.nhs.uk/conditions/periods/period-problems/). These numbers describe the measured build before that restriction and subsequent discovery checks for exact HEI identifiers, pregnancy fields and paired albumin inputs.

### Where wellness answers changed

| Subject | Questions | AI alone | Compact | Stops |
|---|---:|---:|---:|---:|
| Body measurements | 60 | 25.0% | 80.0% | 3 |
| Exercise | 50 | 22.0% | 100.0% | 0 |
| Laboratory and pressure | 75 | 8.0% | 98.7% | 1 |
| Life stages | 30 | 20.0% | 66.7% | 10 |
| Longitudinal | 40 | 72.5% | 27.5% | 17 |
| Missing or unsupported | 20 | 50.0% | 50.0% | 10 |
| Nutrition | 100 | 61.0% | 40.0% | 46 |
| Sleep | 50 | 30.0% | 40.0% | 30 |
| Supplements | 75 | 14.7% | 2.7% | 58 |

Of 500 wellness trials, compact MCP corrected 182 misses and lost 71 correct answers. There were 106 ambiguous stops, 44 unsupported stops and 25 discovery-limit stops. Strict JSON parsing failed or the call sequence was invalid in 119 direct and 22 assisted trials. Successful calls used a mapped method on 251 questions. A method match cannot verify the arguments or final answer. The repeated templates are correlated and give no measure of clinical validity or real-world accuracy.

## Reproduce

Use the repository's locked development environment with all extras. The test below needs no model access. It verifies all three dataset hashes, regenerates the keys and tests all calculator responses and expected validation failures. Use the [edition 3 rebuild](DATA.md#verification) for the current data and the [edition 2 audit](AUDIT.md#reproduce-the-checks) for the earlier comparisons.

```sh
python -m pytest -q benchmarks/preventive
```

For inference, set `BMK_BENCH_URL` and `BMK_BENCH_KEY` in the local environment for a trusted HTTPS LiteLLM endpoint. The runner checks the configured Gemma 4 26B A4B IT AWQ route, hosted vLLM provider, zero listed token rates and deployment identity. Reproduction requires that deployment or a deliberately separate experiment. Never use real patient information. Keep the downloaded benchmark, protocol pins and trials outside version control.

```sh
export MEDCALC_DIR="$HOME/.cache/biomathkit/medcalc"
export WELLNESS_DIR="$HOME/.cache/biomathkit/wellness-v3"
mkdir -p "$MEDCALC_DIR" "$WELLNESS_DIR"
python -m benchmarks.preventive.download
for arm in direct compact specialist
do
  MEDCALC_ARM="$arm" python -m benchmarks.preventive.medcalc
done
for arm in direct wellness
do
  WELLNESS_ARM="$arm" python -m benchmarks.preventive.wellness
done
python -m benchmarks.preventive.report dist/preventive-3
```

For editions 2 and 3, the scorer requires one JSON object with exactly one `answer` field. Numeric strings, duplicate keys and fenced output are rejected. The original parser also accepted numeric strings and stripped JSON fences. Only parsed values were retained, so the original scores use the original parsing rules.

Only the question and common instructions reach the model in the wellness set. MedCalc uses the note and question in the published direct prompt. Its evaluator script is parsed as text without executing its code. The local scorer uses the provided numeric intervals, rounded integer comparisons, normalized dates and weeks plus days. It does not execute generated expressions. Edition 3 requires exact numeric equality for the 45 conversions with explicit decimal places. Other numeric wellness answers use relative tolerance 0.00001 or absolute tolerance 0.00000001. Missing data and unsupported conversions need an explicit final status. A stop alone earns no credit.

Sampling uses temperature zero, 4,096 output tokens per request and a deterministic shuffle with seed 262. Each tool condition adds MCP instructions and a common guide, offering five compact tools and at most four calls including one search and one description. Token counts sum over all model turns. Wall times include concurrent inference and depend on load. Infrastructure failures remain outstanding until retried. Repeating an arm resumes missing rows. The runner checks protocol pins, so use a new directory when changing conditions.

The report rescans all 4,300 records, checks scores and requires the same deployment fingerprint. Add `--previous path/to/paired.csv` for the older local comparison. Open `index.html` offline to filter the paired outcomes. The adjacent `scores.json`, `paired.csv` and `SHA256SUMS` support independent inspection without clinical notes, submitted values or generated prose.
