# Calculation benchmark results

The [study design](README.md) describes the 60 questions and two conditions. Scores, changes and resampling ranges use only matched pairs. The [timeout list](timeouts.json) identifies direct requests with no completed answer after retries. We kept their assisted answers in the audit. Change is in percentage points (pp).

| Router model | Direct | With BioMathKit | Change (pp) | Wrong → right | Right → wrong | 95% resampling range (pp) |
|---|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B IT (AWQ) | 17/60 (28.3%) | 54/60 (90.0%) | +61.7 | 39 | 2 | +50.0 to +73.3 |
| Qwen4 Max | 48/60 (80.0%) | 57/60 (95.0%) | +15.0 | 11 | 2 | +5.0 to +26.7 |
| Qwen4 35B A3B | 34/60 (56.7%) | 57/60 (95.0%) | +38.3 | 23 | 0 | +26.7 to +50.0 |
| Qwen3.8 Omni Flash | 42/59 (71.2%) | 58/59 (98.3%) | +27.1 | 17 | 1 | +16.9 to +37.3 |
| Qwen3.5 Omni Plus | 22/60 (36.7%) | 60/60 (100.0%) | +63.3 | 38 | 0 | +51.7 to +75.0 |
| GLM-5.4 | 45/60 (75.0%) | 51/60 (85.0%) | +10.0 | 10 | 4 | -1.7 to +21.7 |
| Kimi K3.1 Pro | 49/60 (81.7%) | 60/60 (100.0%) | +18.3 | 11 | 0 | +10.0 to +28.3 |
| Grok 4.6 | 54/57 (94.7%) | 57/57 (100.0%) | +5.3 | 3 | 0 | +0.0 to +10.5 |
| GPT-OSS 120B | 44/60 (73.3%) | 51/60 (85.0%) | +11.7 | 10 | 3 | +1.7 to +23.3 |

## By domain

Counts show direct → assisted out of ten pairs unless a smaller denominator appears in parentheses.

| Model | Food | Diet and energy | Body and growth | Cardiovascular | Laboratory | Time series |
|---|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B IT (AWQ) | 8 → 9 | 4 → 8 | 1 → 8 | 0 → 10 | 3 → 10 | 1 → 9 |
| Qwen4 Max | 10 → 9 | 7 → 10 | 8 → 10 | 8 → 10 | 7 → 9 | 8 → 9 |
| Qwen4 35B A3B | 9 → 10 | 4 → 10 | 5 → 8 | 4 → 10 | 5 → 10 | 7 → 9 |
| Qwen3.8 Omni Flash | 10 → 10 | 5 → 10 | 5 → 10 | 6 → 10 | 7 → 10 | 9 → 8 (of 9) |
| Qwen3.5 Omni Plus | 7 → 10 | 5 → 10 | 3 → 10 | 2 → 10 | 4 → 10 | 1 → 10 |
| GLM-5.4 | 10 → 10 | 5 → 10 | 7 → 7 | 8 → 8 | 7 → 7 | 8 → 9 |
| Kimi K3.1 Pro | 10 → 10 | 8 → 10 | 8 → 10 | 8 → 10 | 7 → 10 | 8 → 10 |
| Grok 4.6 | 10 → 10 | 6 → 8 (of 8) | 9 → 9 (of 9) | 10 → 10 | 9 → 10 | 10 → 10 |
| GPT-OSS 120B | 9 → 9 | 6 → 8 | 6 → 7 | 7 → 10 | 6 → 8 | 10 → 9 |

## Tool use and answer format

Tool counts cover all 60 assisted responses per model. The final column excludes transport failures. A valid call means that BioMathKit ran. The model may still have chosen the wrong method or inputs, or copied the wrong output.

| Model | Requested a tool | Valid call | Intended method ran | Replayed output passed | No usable final answer, direct / assisted |
|---|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B IT (AWQ) | 60 | 54 | 53 | 51 | 11 / 4 |
| Qwen4 Max | 57 | 56 | 56 | 55 | 9 / 3 |
| Qwen4 35B A3B | 57 | 54 | 54 | 51 | 20 / 3 |
| Qwen3.8 Omni Flash | 57 | 56 | 56 | 55 | 0 / 0 |
| Qwen3.5 Omni Plus | 60 | 57 | 55 | 53 | 0 / 0 |
| GLM-5.4 | 52 | 50 | 50 | 50 | 15 / 9 |
| Kimi K3.1 Pro | 58 | 56 | 54 | 54 | 11 / 0 |
| Grok 4.6 | 60 | 59 | 59 | 58 | 0 / 0 |
| GPT-OSS 120B | 18 | 18 | 18 | 17 | 0 / 1 |

## Why answers missed

Counts for paired trials show direct → assisted. A wrong value includes an incorrect null. An unusable response with a length stop counts only in the token limit column. Each miss appears once.

| Model | Wrong value | Token limit | Invalid answer | Invalid tool sequence |
|---|---:|---:|---:|---:|
| Gemma 4 26B A4B IT (AWQ) | 32 → 2 | 1 → 0 | 10 → 4 | 0 → 0 |
| Qwen4 Max | 3 → 0 | 9 → 1 | 0 → 0 | 0 → 2 |
| Qwen4 35B A3B | 6 → 0 | 20 → 3 | 0 → 0 | 0 → 0 |
| Qwen3.8 Omni Flash | 17 → 1 | 0 → 0 | 0 → 0 | 0 → 0 |
| Qwen3.5 Omni Plus | 38 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| GLM-5.4 | 0 → 0 | 15 → 9 | 0 → 0 | 0 → 0 |
| Kimi K3.1 Pro | 0 → 0 | 11 → 0 | 0 → 0 | 0 → 0 |
| Grok 4.6 | 3 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| GPT-OSS 120B | 16 → 8 | 0 → 1 | 0 → 0 | 0 → 0 |

## Sensitivity to numerical tolerance

Counts use the paired denominators above. The 1% setting is the primary result. The other thresholds are sensitivity checks. The three exact-match items stay fixed.

| Model | 0.1% direct → assisted | 1% direct → assisted | 10% direct → assisted |
|---|---:|---:|---:|
| Gemma 4 26B A4B IT (AWQ) | 11 → 54 | 17 → 54 | 29 → 54 |
| Qwen4 Max | 48 → 57 | 48 → 57 | 50 → 57 |
| Qwen4 35B A3B | 33 → 57 | 34 → 57 | 36 → 57 |
| Qwen3.8 Omni Flash | 41 → 58 | 42 → 58 | 48 → 58 |
| Qwen3.5 Omni Plus | 13 → 60 | 22 → 60 | 42 → 60 |
| GLM-5.4 | 45 → 51 | 45 → 51 | 45 → 51 |
| Kimi K3.1 Pro | 49 → 60 | 49 → 60 | 49 → 60 |
| Grok 4.6 | 53 → 57 | 54 → 57 | 55 → 57 |
| GPT-OSS 120B | 40 → 50 | 44 → 51 | 52 → 52 |

## Per-question audit

Each pair shows the direct result first. A check mark is a pass and a cross is a miss. Scoring uses full precision. See [the recorded answers](additional.jsonl) for exact values, tool selections and successful inputs.


### Q01 · Food

A 183 g edible portion has 247 kcal per 100 g. How many kcal are in the portion?

Reference `452.01` · [`food-portion`](../../docs/api/food.md#food-portion) · field `amounts.energy_kcal`

- Gemma 4 26B A4B IT (AWQ) ✓ `452.01` → ✓ `452.01`
- Qwen4 Max ✓ `452.01` → ✓ `452.01`
- Qwen4 35B A3B ✓ `452.01` → ✓ `452.01`
- Qwen3.8 Omni Flash ✓ `452.01` → ✓ `452.01`
- Qwen3.5 Omni Plus ✓ `452.01` → ✓ `452.01`
- GLM-5.4 ✓ `452.01` → ✓ `452.01`
- Kimi K3.1 Pro ✓ `452.01` → ✓ `452.01`
- Grok 4.6 ✓ `452.01` → ✓ `452.01`
- GPT-OSS 120B ✓ `452.01` → ✓ `452.01`

### Q02 · Food

With a purchased weight of 865 g and an edible fraction of 73%, how many grams are edible?

Reference `631.4499999999999` · [`edible-portion`](../../docs/api/food.md#edible-portion) · field `edible_g`

- Gemma 4 26B A4B IT (AWQ) ✓ `631.45` → ✓ `631.45`
- Qwen4 Max ✓ `631.45` → ✓ `631.45`
- Qwen4 35B A3B ✓ `631.45` → ✓ `631.45`
- Qwen3.8 Omni Flash ✓ `631.45` → ✓ `631.45`
- Qwen3.5 Omni Plus ✓ `631.45` → ✓ `631.45`
- GLM-5.4 ✓ `631.45` → ✓ `631.45`
- Kimi K3.1 Pro ✓ `631.45` → ✓ `631.45`
- Grok 4.6 ✓ `631.45` → ✓ `631.45`
- GPT-OSS 120B ✓ `631.45` → ✓ `631.45`

### Q03 · Food

A liquid has density 1.032 g/mL. How many 78 g servings are in 235 mL?

Reference `3.1092307692307695` · [`portion-conversion`](../../docs/api/food.md#portion-conversion) · field `servings`

- Gemma 4 26B A4B IT (AWQ) ✓ `3.1092` → ✓ `3.1092`
- Qwen4 Max ✓ `3.10923` → ✓ `3.1092307692307695`
- Qwen4 35B A3B ✓ `3.10923` → ✓ `3.1092`
- Qwen3.8 Omni Flash ✓ `3.1092` → ✓ `3.1092307692307695`
- Qwen3.5 Omni Plus ✓ `3.1045` → ✓ `3.1092`
- GLM-5.4 ✓ `3.1092` → ✓ `3.1092`
- Kimi K3.1 Pro ✓ `3.109230769230769` → ✓ `3.1092307692307695`
- Grok 4.6 ✓ `3.109230769` → ✓ `3.1092`
- GPT-OSS 120B ✓ `3.1092` → ✓ `3.1092`

### Q04 · Food

A prepared portion has 21.3 g available carbohydrate, 13.7 g protein and 8.6 g fat. Use general Atwater factors. Return kcal.

Reference `217.39999999999998` · [`meal-energy`](../../docs/api/nutrition.md#meal-energy) · field `energy_kcal`

- Gemma 4 26B A4B IT (AWQ) ✗ `181.1` → ✓ `217.4`
- Qwen4 Max ✓ `217.4` → ✓ `217.4`
- Qwen4 35B A3B ✓ `217.4` → ✓ `217.4`
- Qwen3.8 Omni Flash ✓ `217.4` → ✓ `217.4`
- Qwen3.5 Omni Plus ✓ `219.4` → ✓ `217.4`
- GLM-5.4 ✓ `217.4` → ✓ `217.4`
- Kimi K3.1 Pro ✓ `217.4` → ✓ `217.4`
- Grok 4.6 ✓ `217.4` → ✓ `217.4`
- GPT-OSS 120B ✓ `217.4` → ✓ `217.4`

### Q05 · Food

Under EU Regulation 1169/2011 Annex XIV, calculate label energy in kcal for 18 g available carbohydrate excluding polyols, 7 g protein, 12 g fat, 5 g fibre, 9 g non-erythritol polyols, 4 g erythritol, 3 g organic acids and no other energy sources.

Reference `248.6` · [`food-label-energy`](../../docs/api/food.md#food-label-energy) · field `kcal`

- Gemma 4 26B A4B IT (AWQ) ✗ `131` → ✓ `248.6`
- Qwen4 Max ✓ `248.6` → ✓ `248.6`
- Qwen4 35B A3B ✗ `241.6` → ✓ `248.6`
- Qwen3.8 Omni Flash ✓ `248.6` → ✓ `248.6`
- Qwen3.5 Omni Plus ✗ `204.0` → ✓ `248.6`
- GLM-5.4 ✓ `248.6` → ✓ `248.6`
- Kimi K3.1 Pro ✓ `248.6` → ✓ `248.6`
- Grok 4.6 ✓ `248.6` → ✓ `248.6`
- GPT-OSS 120B ✗ `236` → ✗ `239.2`

### Q06 · Food

A 196 g serving supplies 29.4 g protein and 374 kcal in total. Return g protein per 1,000 kcal.

Reference `78.6096256684492` · [`nutrient-density`](../../docs/api/food.md#nutrient-density) · field `per_1000_kcal.protein_g`

- Gemma 4 26B A4B IT (AWQ) ✓ `78.61` → ✓ `78.61`
- Qwen4 Max ✓ `78.6096256684492` → ✓ `78.6096256684492`
- Qwen4 35B A3B ✓ `78.60963` → ✓ `78.6096`
- Qwen3.8 Omni Flash ✓ `78.6096` → ✓ `78.60963`
- Qwen3.5 Omni Plus ✓ `78.60963` → ✓ `78.6096`
- GLM-5.4 ✓ `78.60963` → ✓ `78.6096256684492`
- Kimi K3.1 Pro ✓ `78.6096256684492` → ✓ `78.6096256684492`
- Grok 4.6 ✓ `78.609625668449` → ✓ `78.609626`
- GPT-OSS 120B ✓ `78.6096` → ✓ `78.61`

### Q07 · Food

Ingredient A weighs 162 g and has 3.8 g fiber per 100 g. Ingredient B weighs 68 g and its fiber content was not reported. What is the complete meal's total fiber in grams? Return null if unknown.

Reference `null` · [`meal-nutrients`](../../docs/api/food.md#meal-nutrients) · field `amounts.fiber_g`

- Gemma 4 26B A4B IT (AWQ) ✓ `null` → ✓ `null`
- Qwen4 Max ✓ `null` → ✓ `null`
- Qwen4 35B A3B ✓ `null` → ✓ `null`
- Qwen3.8 Omni Flash ✓ `null` → ✓ `null`
- Qwen3.5 Omni Plus ✓ `null` → ✓ `null`
- GLM-5.4 ✓ `null` → ✓ `null`
- Kimi K3.1 Pro ✓ `null` → ✓ `null`
- Grok 4.6 ✓ `null` → ✓ `null`
- GPT-OSS 120B ✓ `null` → ✓ `null`

### Q08 · Food

A raw ingredient weighs 425 g, with 36 mg vitamin C per 100 g. Cooking retains 72%. A garnish adds 3.5 mg vitamin C after cooking. Finished dish including the 20 g garnish weighs 370 g and makes 3 equal servings. Return vitamin C in mg per serving.

Reference `37.88666666666666` · [`recipe-nutrients`](../../docs/api/food.md#recipe-nutrients) · field `per_serving.vitamin_c_mg`

- Gemma 4 26B A4B IT (AWQ) ✓ `37.88666666666666` → ✗ `invalid_answer`
- Qwen4 Max ✓ `37.88666666666666` → ✓ `37.886667`
- Qwen4 35B A3B ✓ `37.88667` → ✓ `37.8867`
- Qwen3.8 Omni Flash ✓ `37.8866666667` → ✓ `37.8866666667`
- Qwen3.5 Omni Plus ✗ `37.46` → ✓ `37.88667`
- GLM-5.4 ✓ `37.887` → ✓ `37.88666666666666`
- Kimi K3.1 Pro ✓ `37.8866666667` → ✓ `37.88666666666666`
- Grok 4.6 ✓ `37.88667` → ✓ `37.88666666666666`
- GPT-OSS 120B ✓ `37.887` → ✓ `37.887`

### Q09 · Food

Replace 185 g of food A (162 kcal, 6.4 g protein per 100 g) with food B (214 kcal, 14.8 g protein per 100 g, standard serving 100 g) at equal energy. How many grams does protein change by, replacement minus original?

Reference `8.886915887850467` · [`food-substitution`](../../docs/api/food.md#food-substitution) · field `changes.protein_g`

- Gemma 4 26B A4B IT (AWQ) ✓ `8.9131` → ✓ `8.8869`
- Qwen4 Max ✓ `8.8869158879` → ✗ `invalid_tool_sequence`
- Qwen4 35B A3B ✓ `8.88692` → ✓ `8.88692`
- Qwen3.8 Omni Flash ✓ `8.8869` → ✓ `8.886915887850465`
- Qwen3.5 Omni Plus ✗ `1.7356` → ✓ `8.88692`
- GLM-5.4 ✓ `8.8869` → ✓ `8.8869`
- Kimi K3.1 Pro ✓ `8.886915887850467` → ✓ `8.886915887850465`
- Grok 4.6 ✓ `8.88691588785` → ✓ `8.886915887850465`
- GPT-OSS 120B ✓ `8.8869` → ✓ `8.8869`

### Q10 · Food

Reported iron per 100 g for three ingredients: A (120 g) has 2 mg, B (75 g) is unknown, C (90 g) has a measured zero. What fraction of the meal weight has reported iron data? Return 0 to 1.

Reference `0.7368421052631579` · [`nutrient-coverage`](../../docs/api/food.md#nutrient-coverage) · field `coverage.iron_mg`

- Gemma 4 26B A4B IT (AWQ) ✓ `0.73333` → ✓ `0.73684`
- Qwen4 Max ✓ `0.7368421052631579` → ✓ `0.7368421052631579`
- Qwen4 35B A3B ✓ `0.73684211` → ✓ `0.73684210526`
- Qwen3.8 Omni Flash ✓ `0.73684` → ✓ `0.73684`
- Qwen3.5 Omni Plus ✓ `0.73684` → ✓ `0.73684`
- GLM-5.4 ✓ `0.73684` → ✓ `0.73684`
- Kimi K3.1 Pro ✓ `0.7368421053` → ✓ `0.7368421052631579`
- Grok 4.6 ✓ `0.7368421052631579` → ✓ `0.73684`
- GPT-OSS 120B ✓ `0.73684` → ✓ `0.73684`

### Q11 · Diet and energy

Using glucose as 100, a serving has GI 57 and 36.2 g available carbohydrate. Return glycemic load.

Reference `20.634` · [`glycemic-load`](../../docs/api/diet.md#glycemic-load) · field `glycemic_load`

- Gemma 4 26B A4B IT (AWQ) ✓ `20.484` → ✓ `20.634`
- Qwen4 Max ✓ `20.634` → ✓ `20.634`
- Qwen4 35B A3B ✓ `20.634` → ✓ `20.634`
- Qwen3.8 Omni Flash ✓ `20.634` → ✓ `20.634`
- Qwen3.5 Omni Plus ✓ `20.634` → ✓ `20.634`
- GLM-5.4 ✓ `20.634` → ✓ `20.634`
- Kimi K3.1 Pro ✓ `20.634` → ✓ `20.634`
- Grok 4.6 ✓ `20.634` → ✓ `20.634`
- GPT-OSS 120B ✓ `20.634` → ✓ `20.634`

### Q12 · Diet and energy

A 34-year-old ate 28.7 g naturally occurring fiber on a 2,365 kcal day. Use 4.184 kJ per kcal. Return fiber density in g/MJ.

Reference `2.9004078761738064` · [`fiber-density`](../../docs/api/diet.md#fiber-density) · field `g_per_mj`

- Gemma 4 26B A4B IT (AWQ) ✓ `2.9004` → ✓ `2.9008227`
- Qwen4 Max ✓ `2.90041` → ✓ `2.90041`
- Qwen4 35B A3B ✓ `2.90041` → ✓ `2.9004078762`
- Qwen3.8 Omni Flash ✓ `2.9004` → ✓ `2.900407876173806`
- Qwen3.5 Omni Plus ✓ `2.89153` → ✓ `2.90041`
- GLM-5.4 ✓ `2.90041` → ✓ `2.900407876173806`
- Kimi K3.1 Pro ✓ `2.900407876` → ✓ `2.900407876173806`
- Grok 4.6 ✓ `2.9004` → ✓ `2.9004`
- GPT-OSS 120B ✓ `2.9004` → ✓ `2.90041`

### Q13 · Diet and energy

Using EFSA's protein PRI for a 14-year-old girl of reference weight 49 kg, standard life stage, return grams per day.

Reference `42.63` · [`protein-requirement`](../../docs/api/diet.md#protein-requirement) · field `g_day`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `42.63`
- Qwen4 Max ✗ `length` → ✓ `42.63`
- Qwen4 35B A3B ✗ `length` → ✓ `42.63`
- Qwen3.8 Omni Flash ✗ `44.1` → ✓ `42.63`
- Qwen3.5 Omni Plus ✗ `34.3` → ✓ `42.63`
- GLM-5.4 ✗ `length` → ✓ `42.63`
- Kimi K3.1 Pro ✓ `42.63` → ✓ `42.63`
- Grok 4.6 unavailable → ✓ `42.63`
- GPT-OSS 120B ✗ `41.65` → ✓ `42.63`

### Q14 · Diet and energy

Using the EFSA protein PRI for a 29-year-old woman in the third trimester, pre-pregnancy reference weight 57.5 kg, return grams per day including the increment.

Reference `75.725` · [`protein-requirement`](../../docs/api/diet.md#protein-requirement) · field `g_day`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `75.725`
- Qwen4 Max ✓ `75.725` → ✓ `75.725`
- Qwen4 35B A3B ✗ `length` → ✓ `75.725`
- Qwen3.8 Omni Flash ✗ `78.735` → ✓ `75.725`
- Qwen3.5 Omni Plus ✗ `69.4` → ✓ `75.725`
- GLM-5.4 ✓ `75.725` → ✓ `75.725`
- Kimi K3.1 Pro ✓ `75.725` → ✓ `75.725`
- Grok 4.6 ✓ `75.725` → ✓ `75.725`
- GPT-OSS 120B ✓ `76.475` → ✓ `75.725`

### Q15 · Diet and energy

A 7-year-old ate 218 g fruit and vegetables, excluding juice and starchy roots. Under WHO 2023 recommendations how many more grams reach the daily minimum?

Reference `132` · [`fruit-vegetable-intake`](../../docs/api/diet.md#fruit-vegetable-intake) · field `gap_g`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `132`
- Qwen4 Max ✓ `132.0` → ✓ `132.0`
- Qwen4 35B A3B ✗ `182` → ✓ `132.0`
- Qwen3.8 Omni Flash ✓ `132.0` → ✓ `132.0`
- Qwen3.5 Omni Plus ✗ `182.0` → ✓ `132.0`
- GLM-5.4 ✗ `length` → ✓ `132.0`
- Kimi K3.1 Pro ✓ `132.0` → ✓ `132.0`
- Grok 4.6 ✗ `182` → ✓ `132`
- GPT-OSS 120B ✗ `182` → ✗ `182.0`

### Q16 · Diet and energy

A 42-year-old male consumes magnesium: 283 mg naturally in food, 51 mg added as magnesium citrate in fortified water and supplements containing 79 and 128 mg elemental magnesium as citrate. Under EFSA, what amount in mg counts against the magnesium UL?

Reference `258` · [`supplement-exposure`](../../docs/api/assessment.md#supplement-exposure) · field `compared`

- Gemma 4 26B A4B IT (AWQ) ✓ `258` → ✗ `invalid_answer`
- Qwen4 Max ✓ `258.0` → ✓ `258.0`
- Qwen4 35B A3B ✓ `258` → ✓ `258`
- Qwen3.8 Omni Flash ✓ `258.0` → ✓ `258.0`
- Qwen3.5 Omni Plus ✓ `258.0` → ✓ `258.0`
- GLM-5.4 ✓ `258` → ✓ `258.0`
- Kimi K3.1 Pro ✓ `258` → ✓ `258.0`
- Grok 4.6 ✓ `258` → ✓ `258`
- GPT-OSS 120B ✓ `258.0` → ✓ `258`

### Q17 · Diet and energy

Use the simplified Mifflin–St Jeor equation for a 36-year-old woman, 168 cm and 63.4 kg. Return resting energy in kcal/day.

Reference `1343.0` · [`resting-energy`](../../docs/api/energy.md#resting-energy) · field `kcal_day`

- Gemma 4 26B A4B IT (AWQ) ✓ `1347.5` → ✓ `1343.0`
- Qwen4 Max ✓ `1343.0` → ✓ `1343.0`
- Qwen4 35B A3B ✗ `343.0` → ✓ `1343`
- Qwen3.8 Omni Flash ✓ `1343.0` → ✓ `1343.0`
- Qwen3.5 Omni Plus ✓ `1347.9` → ✓ `1343.0`
- GLM-5.4 ✓ `1343.0` → ✓ `1343.0`
- Kimi K3.1 Pro ✓ `1343.0` → ✓ `1343`
- Grok 4.6 ✓ `1343` → ✓ `1343.0`
- GPT-OSS 120B ✓ `1343.0` → ✓ `1343.0`

### Q18 · Diet and energy

A 52-year-old man weighs 79.6 kg and is 182 cm tall. Estimate resting kcal/day using the 1984 Roza–Shizgal revised Harris–Benedict equation.

Reference `1732.9772000000003` · [`resting-energy`](../../docs/api/energy.md#resting-energy) · field `kcal_day`

- Gemma 4 26B A4B IT (AWQ) ✗ `1768.3` → ✓ `1732.977`
- Qwen4 Max ✓ `1732.9772` → ✓ `1732.9772`
- Qwen4 35B A3B ✓ `1732.98` → ✓ `1732.9772`
- Qwen3.8 Omni Flash ✗ `1706.63` → ✓ `1732.98`
- Qwen3.5 Omni Plus ✓ `1748.5` → ✓ `1732.98`
- GLM-5.4 ✗ `length` → ✓ `1732.9772`
- Kimi K3.1 Pro ✓ `1732.9772` → ✓ `1732.9772`
- Grok 4.6 ✓ `1732.9772` → ✓ `1732.9772`
- GPT-OSS 120B ✓ `1732.98` → ✓ `1720.29`

### Q19 · Diet and energy

Calculate the 2023 US/Canada DRI estimated energy requirement (kcal/day) for an active 12-year-old girl, 151 cm, 43 kg. Include the growth allowance.

Reference `2134.81` · [`energy-requirement`](../../docs/api/energy.md#energy-requirement) · field `kcal_day`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `2134.81`
- Qwen4 Max ✗ `2201.5` → ✓ `2134.81`
- Qwen4 35B A3B ✗ `length` → ✓ `2134.81`
- Qwen3.8 Omni Flash ✗ `2199.7` → ✓ `2134.81`
- Qwen3.5 Omni Plus ✗ `2267.4` → ✓ `2134.81`
- GLM-5.4 ✗ `length` → ✓ `2134.81`
- Kimi K3.1 Pro ✗ `length` → ✓ `2134.81`
- Grok 4.6 ✗ `2201.5454` → ✓ `2134.81`
- GPT-OSS 120B ✗ `2174.5` → ✓ `2134.81`

### Q20 · Diet and energy

Use the 2023 US/Canada DRI equation for a low-active pregnant woman aged 32, 169 cm, current weight 73 kg, gestation week 26, pre-pregnancy BMI 23.2. Include pregnancy costs. Return estimated kcal/day.

Reference `2779.2` · [`energy-requirement`](../../docs/api/energy.md#energy-requirement) · field `kcal_day`

- Gemma 4 26B A4B IT (AWQ) ✗ `2396` → ✗ `3217.4`
- Qwen4 Max ✗ `2612.3264` → ✓ `2779.2`
- Qwen4 35B A3B ✗ `length` → ✓ `2779.2`
- Qwen3.8 Omni Flash ✗ `2612.33` → ✓ `2779.2`
- Qwen3.5 Omni Plus ✗ `2465.0` → ✓ `2779.2`
- GLM-5.4 ✗ `length` → ✓ `2779.2`
- Kimi K3.1 Pro ✗ `length` → ✓ `2779.2`
- Grok 4.6 unavailable → ✓ `2779.2`
- GPT-OSS 120B ✗ `2724.3` → ✗ `3217.36`

### Q21 · Body and growth

Age 41, height 1.73 m, weight 83.6 kg. Calculate BMI in kg/m².

Reference `27.932774232349892` · [`bmi`](../../docs/api/anthropometry.md#bmi) · field `bmi_kg_m2`

- Gemma 4 26B A4B IT (AWQ) ✓ `27.928` → ✓ `27.933`
- Qwen4 Max ✓ `27.93277` → ✓ `27.932774232`
- Qwen4 35B A3B ✓ `27.93277` → ✓ `27.93277423235`
- Qwen3.8 Omni Flash ✓ `27.933` → ✓ `27.932774232349892`
- Qwen3.5 Omni Plus ✓ `27.9365` → ✓ `27.933`
- GLM-5.4 ✓ `27.933` → ✓ `27.932774232349892`
- Kimi K3.1 Pro ✓ `27.932774` → ✓ `27.9328`
- Grok 4.6 ✓ `27.933` → ✓ `27.932774232349892`
- GPT-OSS 120B ✓ `27.933` → ✓ `27.933`

### Q22 · Body and growth

Find Mosteller body surface area in square meters for 104 cm and 16.9 kg.

Reference `0.698729004852541` · [`body-surface-area`](../../docs/api/anthropometry.md#body-surface-area) · field `area_m2`

- Gemma 4 26B A4B IT (AWQ) ✗ `0.54761` → ✓ `0.69873`
- Qwen4 Max ✓ `0.698729` → ✓ `0.6987290049`
- Qwen4 35B A3B ✓ `0.69873` → ✓ `0.698729004852541`
- Qwen3.8 Omni Flash ✓ `0.69873` → ✓ `0.69873`
- Qwen3.5 Omni Plus ✗ `0.65877` → ✓ `0.69873`
- GLM-5.4 ✓ `0.69873` → ✓ `0.69873`
- Kimi K3.1 Pro ✓ `0.69872900485` → ✓ `0.698729004852541`
- Grok 4.6 ✓ `0.69873` → ✓ `0.698729004852541`
- GPT-OSS 120B ✓ `0.69913` → ✓ `0.69913`

### Q23 · Body and growth

Age 38, height 184 cm, weight 91.2 kg and body fat 19.7%. Return unadjusted fat-free mass index (kg/m²).

Reference `21.63090737240076` · [`fat-free-mass-index`](../../docs/api/anthropometry.md#fat-free-mass-index) · field `ffmi_kg_m2`

- Gemma 4 26B A4B IT (AWQ) ✗ `22.735` → ✓ `21.631`
- Qwen4 Max ✓ `21.6309` → ✓ `21.6309073724`
- Qwen4 35B A3B ✓ `21.63091` → ✓ `21.63091`
- Qwen3.8 Omni Flash ✓ `21.631` → ✓ `21.631`
- Qwen3.5 Omni Plus ✓ `21.5947` → ✓ `21.631`
- GLM-5.4 ✓ `21.631` → ✓ `21.63090737240076`
- Kimi K3.1 Pro ✓ `21.6309073724` → ✓ `21.63090737240076`
- Grok 4.6 ✓ `21.631` → ✓ `21.63090737240076`
- GPT-OSS 120B ✓ `21.631` → ✓ `21.6309`

### Q24 · Body and growth

A 39-year-old woman weighs 68 kg at 165 cm. Using the Boer equation, return lean body mass in kg.

Reference `46.881` · [`lean-body-mass`](../../docs/api/anthropometry.md#lean-body-mass) · field `lean_mass_kg`

- Gemma 4 26B A4B IT (AWQ) ✗ `50.532` → ✓ `46.881`
- Qwen4 Max ✓ `46.881` → ✓ `46.881`
- Qwen4 35B A3B ✓ `46.881` → ✓ `46.881`
- Qwen3.8 Omni Flash ✓ `46.881` → ✓ `46.881`
- Qwen3.5 Omni Plus ✗ `47.382` → ✓ `46.881`
- GLM-5.4 ✓ `46.881` → ✗ `length`
- Kimi K3.1 Pro ✓ `46.881` → ✓ `46.881`
- Grok 4.6 ✓ `46.881` → ✓ `46.881`
- GPT-OSS 120B ✗ `43.964` → ✓ `46.881`

### Q25 · Body and growth

Compute Bergman's body adiposity index for a 37-year-old, hip 102.5 cm and height 172 cm. Return the numeric BAI.

Reference `27.43925424154645` · [`body-adiposity-index`](../../docs/api/anthropometry.md#body-adiposity-index) · field `bai`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `27.439`
- Qwen4 Max ✓ `27.43925` → ✓ `27.43925424154645`
- Qwen4 35B A3B ✗ `50.15888` → ✓ `27.43925`
- Qwen3.8 Omni Flash ✗ `60.1555173` → ✓ `27.4392542415`
- Qwen3.5 Omni Plus ✗ `28.476` → ✓ `27.439`
- GLM-5.4 ✓ `27.439` → ✓ `27.439`
- Kimi K3.1 Pro ✓ `27.43925441885` → ✓ `27.43925424154645`
- Grok 4.6 ✓ `27.43926` → ✓ `27.43925424154645`
- GPT-OSS 120B ✓ `27.438` → ✓ `27.435`

### Q26 · Body and growth

Age 48, height 177 cm, weight 84 kg and waist 92 cm. Compute the Thomas body roundness index using constants 364.2 and 365.5.

Reference `3.737206744460309` · [`body-shape`](../../docs/api/anthropometry.md#body-shape) · field `bri`

- Gemma 4 26B A4B IT (AWQ) ✗ `0.26768` → ✗ `invalid_answer`
- Qwen4 Max ✓ `3.73721` → ✓ `3.737206744`
- Qwen4 35B A3B ✗ `length` → ✗ `length`
- Qwen3.8 Omni Flash ✗ `364.899` → ✓ `3.73721`
- Qwen3.5 Omni Plus ✗ `4.8276` → ✓ `3.7372`
- GLM-5.4 ✗ `length` → ✓ `3.7372`
- Kimi K3.1 Pro ✗ `length` → ✓ `3.737206744460309`
- Grok 4.6 ✓ `3.73721` → ✓ `3.737206744460309`
- GPT-OSS 120B ✓ `3.733` → ✗ `-0.048`

### Q27 · Body and growth

Age 46, height 166 cm, weight 74 kg, waist 85 cm. Return the Valdez conicity index using constant 0.109.

Reference `1.1679671065829702` · [`body-shape`](../../docs/api/anthropometry.md#body-shape) · field `conicity`

- Gemma 4 26B A4B IT (AWQ) ✗ `0.85681` → ✗ `invalid_answer`
- Qwen4 Max ✓ `1.16797` → ✓ `1.16797`
- Qwen4 35B A3B ✓ `1.16797` → ✓ `1.16797`
- Qwen3.8 Omni Flash ✗ `0.70359464` → ✓ `1.16797`
- Qwen3.5 Omni Plus ✗ `1.24738` → ✓ `1.16797`
- GLM-5.4 ✓ `1.16797` → ✓ `1.16797`
- Kimi K3.1 Pro ✓ `1.1679671` → ✓ `1.1679671065829704`
- Grok 4.6 ✓ `1.16797` → ✓ `1.1679671065829704`
- GPT-OSS 120B ✓ `1.16744` → ✗ `116.75`

### Q28 · Body and growth

Estimate body fat percentage for a 40-year-old man using Hodgdon–Beckett body density in cm then Siri. Height 181 cm, neck 39 cm, abdomen at the navel 94 cm.

Reference `21.72606872784212` · [`body-fat`](../../docs/api/anthropometry.md#body-fat) · field `body_fat_percent`

- Gemma 4 26B A4B IT (AWQ) ✗ `17.36` → ✓ `21.726`
- Qwen4 Max ✗ `length` → ✓ `21.72607`
- Qwen4 35B A3B ✗ `length` → ✓ `21.72607`
- Qwen3.8 Omni Flash ✓ `21.7261` → ✓ `21.72607`
- Qwen3.5 Omni Plus ✓ `21.842` → ✓ `21.726`
- GLM-5.4 ✗ `length` → ✗ `length`
- Kimi K3.1 Pro ✓ `21.726069` → ✓ `21.72606872784212`
- Grok 4.6 ✓ `21.726` → ✓ `21.726`
- GPT-OSS 120B ✗ `17.9` → ✓ `21.72607`

### Q29 · Body and growth

Use the Hodgdon–Beckett density equation for women in centimeters and Siri. Age 38, height 165 cm, neck 32 cm, natural waist 76 cm, hip 102 cm. Return body fat percent.

Reference `31.403303802952166` · [`body-fat`](../../docs/api/anthropometry.md#body-fat) · field `body_fat_percent`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `31.403`
- Qwen4 Max ✓ `31.40331` → ✓ `31.403303802952166`
- Qwen4 35B A3B ✗ `length` → ✗ `length`
- Qwen3.8 Omni Flash ✗ `23.0141` → ✓ `31.4033`
- Qwen3.5 Omni Plus ✗ `28.473` → ✓ `31.403`
- GLM-5.4 ✓ `31.403` → ✗ `length`
- Kimi K3.1 Pro ✓ `31.4033038` → ✓ `31.403303802952166`
- Grok 4.6 ✓ `31.403` → ✓ `31.403`
- GPT-OSS 120B ✗ `34.6` → ✗ `51.7538`

### Q30 · Body and growth

Use the 2022 extended CDC BMI-for-age reference for a girl aged 102.5 months, height 130 cm and weight 41.488824 kg. Return percentile on a 0–100 scale.

Reference `98` · [`bmi-for-age`](../../docs/api/growth.md#bmi-for-age) · field `percentile`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `98.0`
- Qwen4 Max ✗ `length` → ✓ `97.9999763701971`
- Qwen4 35B A3B ✗ `length` → ✓ `97.99998`
- Qwen3.8 Omni Flash ✗ `99.0` → ✓ `97.9999763701971`
- Qwen3.5 Omni Plus ✗ `96.842` → ✓ `97.99998`
- GLM-5.4 ✗ `length` → ✓ `97.9999763701971`
- Kimi K3.1 Pro ✗ `length` → ✓ `97.99998`
- Grok 4.6 unavailable → ✓ `97.9999763701971`
- GPT-OSS 120B ✗ `99.995` → ✓ `97.9999763701971`

### Q31 · Cardiovascular

ECG QT 367 ms, RR 704 ms. Calculate Fridericia QTc in ms.

Reference `412.5486571982439` · [`qtc`](../../docs/api/cardiovascular.md#qtc) · field `fridericia_ms`

- Gemma 4 26B A4B IT (AWQ) ✗ `374.37` → ✓ `412.55`
- Qwen4 Max ✓ `412.5487` → ✓ `412.54866`
- Qwen4 35B A3B ✓ `412.5487` → ✓ `412.54866`
- Qwen3.8 Omni Flash ✓ `412.549` → ✓ `412.5486571982439`
- Qwen3.5 Omni Plus ✗ `403.65` → ✓ `412.55`
- GLM-5.4 ✓ `412.55` → ✓ `412.55`
- Kimi K3.1 Pro ✓ `412.54866` → ✓ `412.5486571982439`
- Grok 4.6 ✓ `412.55` → ✓ `412.55`
- GPT-OSS 120B ✓ `412.6` → ✓ `412.5486571982439`

### Q32 · Cardiovascular

Using Hodges correction, return QTc in ms for QT 414 ms, RR 868 ms.

Reference `429.96774193548384` · [`qtc`](../../docs/api/cardiovascular.md#qtc) · field `hodges_ms`

- Gemma 4 26B A4B IT (AWQ) ✗ `424.4` → ✓ `429.97`
- Qwen4 Max ✓ `429.96774` → ✓ `429.96774`
- Qwen4 35B A3B ✗ `424.21936` → ✓ `429.96774`
- Qwen3.8 Omni Flash ✓ `429.9677419354839` → ✓ `429.96774193548384`
- Qwen3.5 Omni Plus ✗ `447.68531` → ✓ `429.96774`
- GLM-5.4 ✓ `429.97` → ✓ `429.97`
- Kimi K3.1 Pro ✓ `429.9677419355` → ✓ `429.96774193548384`
- Grok 4.6 ✓ `429.96774` → ✓ `429.96774193548384`
- GPT-OSS 120B ✓ `429.98` → ✓ `429.9677385`

### Q33 · Cardiovascular

Systolic pressures in mmHg: left arm 121, right arm 129, dorsalis pedis 108 and posterior tibial 117 on one leg. Find the ankle-brachial index using the higher pressure at each site.

Reference `0.9069767441860465` · [`ankle-brachial-index`](../../docs/api/cardiovascular.md#ankle-brachial-index) · field `ratio`

- Gemma 4 26B A4B IT (AWQ) ✗ `0.83721` → ✓ `0.90698`
- Qwen4 Max ✓ `0.90698` → ✓ `0.9069767441860465`
- Qwen4 35B A3B ✓ `0.90698` → ✓ `0.90698`
- Qwen3.8 Omni Flash ✓ `0.90698` → ✓ `0.9069767441860465`
- Qwen3.5 Omni Plus ✓ `0.90703` → ✓ `0.90698`
- GLM-5.4 ✓ `0.90698` → ✓ `0.9069767441860465`
- Kimi K3.1 Pro ✓ `0.90698` → ✓ `0.90698`
- Grok 4.6 ✓ `0.906976744186` → ✓ `0.9069767441860465`
- GPT-OSS 120B ✓ `0.90698` → ✓ `0.90698`

### Q34 · Cardiovascular

Calculate aortic valve area in cm² by the continuity equation. Circular LVOT diameter 2.13 cm, LVOT VTI 19.8 cm, aortic VTI 79.6 cm.

Reference `0.8863417583524382` · [`aortic-valve-area`](../../docs/api/cardiovascular.md#aortic-valve-area) · field `area_cm2`

- Gemma 4 26B A4B IT (AWQ) ✗ `1.7233` → ✓ `0.88634`
- Qwen4 Max ✓ `0.88634` → ✓ `0.8863417584`
- Qwen4 35B A3B ✓ `0.88634` → ✓ `0.88634`
- Qwen3.8 Omni Flash ✓ `0.88634` → ✓ `0.88634`
- Qwen3.5 Omni Plus ✓ `0.88745` → ✓ `0.88634`
- GLM-5.4 ✓ `0.88634` → ✓ `0.88634`
- Kimi K3.1 Pro ✓ `0.8863417584` → ✓ `0.8863417583524382`
- Grok 4.6 ✓ `0.88634` → ✓ `0.88634`
- GPT-OSS 120B ✓ `0.88634` → ✓ `0.8871`

### Q35 · Cardiovascular

For age 47 and resting pulse 58 bpm, compute the 67% heart rate reserve target using Tanaka's age-predicted maximum and the Karvonen method. Return bpm.

Reference `136.457` · [`target-heart-rate`](../../docs/api/cardiovascular.md#target-heart-rate) · field `target_bpm`

- Gemma 4 26B A4B IT (AWQ) ✗ `143.4` → ✓ `136.457`
- Qwen4 Max ✓ `136.457` → ✓ `136.457`
- Qwen4 35B A3B ✓ `136.457` → ✓ `136.457`
- Qwen3.8 Omni Flash ✓ `136.457` → ✓ `136.457`
- Qwen3.5 Omni Plus ✗ `127.46` → ✓ `136.457`
- GLM-5.4 ✓ `136.457` → ✓ `136.457`
- Kimi K3.1 Pro ✓ `136.457` → ✓ `136.457`
- Grok 4.6 ✓ `136.457` → ✓ `136.457`
- GPT-OSS 120B ✓ `136.46` → ✓ `136.46`

### Q36 · Cardiovascular

A woman aged 63 weighs 69 kg, is 164 cm tall and walked 448 m in six minutes. Use the Enright–Sherrill healthy adult equation to return percentage of predicted distance.

Reference `91.2628083684736` · [`six-minute-walk`](../../docs/api/cardiovascular.md#six-minute-walk) · field `percent_predicted`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `91.263`
- Qwen4 Max ✓ `91.2628` → ✓ `91.2628083685`
- Qwen4 35B A3B ✗ `length` → ✓ `91.2628083684736`
- Qwen3.8 Omni Flash ✗ `63.93333` → ✓ `91.263`
- Qwen3.5 Omni Plus ✗ `85.421` → ✓ `91.26281`
- GLM-5.4 ✓ `91.263` → ✓ `91.2628083684736`
- Kimi K3.1 Pro ✓ `91.26280837` → ✓ `91.2628083684736`
- Grok 4.6 ✓ `91.263` → ✓ `91.2628083684736`
- GPT-OSS 120B ✓ `91.263` → ✓ `91.2628083684736`

### Q37 · Cardiovascular

A man aged 57, 178 cm, 88 kg, walked 530 m in six minutes. Return predicted distance in meters using the Enright–Sherrill male equation.

Reference `597.4400000000002` · [`six-minute-walk`](../../docs/api/cardiovascular.md#six-minute-walk) · field `predicted_m`

- Gemma 4 26B A4B IT (AWQ) ✗ `530` → ✓ `597.44`
- Qwen4 Max ✓ `597.44` → ✓ `597.44`
- Qwen4 35B A3B ✗ `length` → ✓ `597.44`
- Qwen3.8 Omni Flash ✓ `597.44` → ✓ `597.44`
- Qwen3.5 Omni Plus ✗ `530.0` → ✓ `597.44`
- GLM-5.4 ✓ `597.44` → ✓ `597.44`
- Kimi K3.1 Pro ✓ `597.44` → ✓ `597.44`
- Grok 4.6 ✓ `597.44` → ✓ `597.44`
- GPT-OSS 120B ✗ `479.58` → ✓ `597.44`

### Q38 · Cardiovascular

Use the 2008 Framingham general CVD continuous lipid equation for a man aged 56, total cholesterol 212 and HDL 48 mg/dL, treated systolic BP 137 mmHg, smoker, no diabetes, no prior CVD. What is ten-year risk in percent?

Reference `33.30094494874659` · [`framingham-cvd`](../../docs/api/cardiovascular.md#framingham-cvd) · field `ten_year_percent`

- Gemma 4 26B A4B IT (AWQ) ✗ `10.33` → ✓ `33.301`
- Qwen4 Max ✓ `33.3009` → ✓ `33.30094`
- Qwen4 35B A3B ✗ `length` → ✓ `33.30094`
- Qwen3.8 Omni Flash ✗ `10.9562` → ✓ `33.30094494874669`
- Qwen3.5 Omni Plus ✗ `18.342` → ✓ `33.301`
- GLM-5.4 ✗ `length` → ✗ `length`
- Kimi K3.1 Pro ✗ `length` → ✓ `33.30094494874669`
- Grok 4.6 ✓ `33.301` → ✓ `33.30094494874669`
- GPT-OSS 120B ✗ `13.2` → ✓ `33.30094494874669`

### Q39 · Cardiovascular

2008 Framingham general CVD continuous lipid equation: woman aged 62, total cholesterol 232 and HDL 61 mg/dL, untreated systolic BP 126 mmHg, nonsmoker, diabetes present, no prior CVD. Return ten-year risk in percent.

Reference `14.77417962592943` · [`framingham-cvd`](../../docs/api/cardiovascular.md#framingham-cvd) · field `ten_year_percent`

- Gemma 4 26B A4B IT (AWQ) ✗ `6.6311` → ✓ `14.774`
- Qwen4 Max ✗ `length` → ✓ `14.774179625929426`
- Qwen4 35B A3B ✗ `length` → ✓ `14.77418`
- Qwen3.8 Omni Flash ✗ `56.473` → ✓ `14.7742`
- Qwen3.5 Omni Plus ✗ `27.458` → ✓ `14.774`
- GLM-5.4 ✗ `length` → ✓ `14.774179625929426`
- Kimi K3.1 Pro ✗ `length` → ✓ `14.774179625929426`
- Grok 4.6 ✓ `14.774` → ✓ `14.774`
- GPT-OSS 120B ✓ `14.7` → ✓ `14.774179625929426`

### Q40 · Cardiovascular

Adult aged 49, female, BMI inputs 165 cm and 82 kg, waist 91 cm, at least 30 min activity daily, does not eat produce daily, regular BP medication, past high glucose, parent with diabetes. Return the eight-item FINDRISC point total.

Reference `22` · [`findrisc`](../../docs/api/metabolism.md#findrisc) · field `points`

- Gemma 4 26B A4B IT (AWQ) ✗ `15` → ✓ `22`
- Qwen4 Max ✗ `21.0` → ✓ `22`
- Qwen4 35B A3B ✗ `length` → ✓ `22`
- Qwen3.8 Omni Flash ✗ `20.0` → ✓ `22.0`
- Qwen3.5 Omni Plus ✗ `14` → ✓ `22`
- GLM-5.4 ✓ `22` → ✗ `length`
- Kimi K3.1 Pro ✓ `22` → ✓ `22`
- Grok 4.6 ✓ `22` → ✓ `22`
- GPT-OSS 120B ✗ `21` → ✓ `22`

### Q41 · Laboratory

At age 35, fasting glucose 103 mg/dL and insulin 12.4 µIU/mL. Return HOMA1-IR.

Reference `3.1535802469135805` · [`homa1`](../../docs/api/metabolism.md#homa1) · field `ir`

- Gemma 4 26B A4B IT (AWQ) ✗ `2.2133` → ✓ `3.1536`
- Qwen4 Max ✓ `3.15358` → ✓ `3.1535802469`
- Qwen4 35B A3B ✓ `3.15358` → ✓ `3.15358`
- Qwen3.8 Omni Flash ✓ `3.15358` → ✓ `3.1536`
- Qwen3.5 Omni Plus ✓ `3.1548` → ✓ `3.1536`
- GLM-5.4 ✓ `3.1536` → ✓ `3.1536`
- Kimi K3.1 Pro ✓ `3.15358` → ✓ `3.15358`
- Grok 4.6 ✓ `3.15358` → ✓ `3.1535802469135805`
- GPT-OSS 120B ✓ `3.154` → ✓ `3.15358`

### Q42 · Laboratory

At age 45 with fasting glucose 89 mg/dL and insulin 7.3 µIU/mL, calculate HOMA1 beta cell function in percent.

Reference `101.07692307692308` · [`homa1`](../../docs/api/metabolism.md#homa1) · field `beta_percent`

- Gemma 4 26B A4B IT (AWQ) ✗ `83.125` → ✓ `101.08`
- Qwen4 Max ✓ `101.07692` → ✓ `101.07692307692308`
- Qwen4 35B A3B ✗ `null` → ✓ `101.08`
- Qwen3.8 Omni Flash ✓ `101.076923` → ✓ `101.07692307692308`
- Qwen3.5 Omni Plus ✗ `182.56` → ✓ `101.08`
- GLM-5.4 ✓ `101.08` → ✓ `101.08`
- Kimi K3.1 Pro ✓ `101.076923076923` → ✓ `101.07692307692308`
- Grok 4.6 ✓ `101.07692307692` → ✓ `101.07692307692308`
- GPT-OSS 120B ✓ `101.12` → ✓ `101.07692307692308`

### Q43 · Laboratory

Compute conventional base-10 QUICKI for age 42, fasting glucose 94.2 mg/dL and fasting insulin 8.6 µIU/mL.

Reference `0.34381400426030717` · [`quicki`](../../docs/api/metabolism.md#quicki) · field `quicki`

- Gemma 4 26B A4B IT (AWQ) ✗ `1.243` → ✓ `0.34381`
- Qwen4 Max ✓ `0.343814` → ✓ `0.3438140042603071`
- Qwen4 35B A3B ✓ `0.343814` → ✓ `0.343814`
- Qwen3.8 Omni Flash ✓ `0.34381` → ✓ `0.3438140042603071`
- Qwen3.5 Omni Plus ✗ `0.33842` → ✓ `0.34381`
- GLM-5.4 ✓ `0.3438140043` → ✓ `0.34381`
- Kimi K3.1 Pro ✓ `0.3438140017` → ✓ `0.3438140042603071`
- Grok 4.6 ✓ `0.34381` → ✓ `0.3438140042603071`
- GPT-OSS 120B ✓ `0.3436` → ✓ `0.3438`

### Q44 · Laboratory

Age 54, HbA1c 6.7%. Calculate ADAG estimated average glucose in mg/dL.

Reference `145.58999999999997` · [`estimated-average-glucose`](../../docs/api/metabolism.md#estimated-average-glucose) · field `mg_dl`

- Gemma 4 26B A4B IT (AWQ) ✓ `145.4` → ✓ `145.59`
- Qwen4 Max ✓ `145.59` → ✓ `145.59`
- Qwen4 35B A3B ✓ `145.13` → ✓ `145.59`
- Qwen3.8 Omni Flash ✓ `145.59` → ✓ `145.59`
- Qwen3.5 Omni Plus ✓ `145.86` → ✓ `145.59`
- GLM-5.4 ✓ `145.59` → ✓ `145.59`
- Kimi K3.1 Pro ✓ `145.59` → ✓ `145.59`
- Grok 4.6 ✓ `145.59` → ✓ `145.59`
- GPT-OSS 120B ✓ `145.59` → ✓ `145.59`

### Q45 · Laboratory

For cholesterol 5.68 mmol/L, convert to mg/dL using the factor 0.02586 mmol/L per mg/dL.

Reference `219.6442382057231` · [`concentration`](../../docs/api/conversion.md#concentration) · field `value`

- Gemma 4 26B A4B IT (AWQ) ✓ `219.64` → ✓ `219.64`
- Qwen4 Max ✓ `219.64424` → ✓ `219.6442382057231`
- Qwen4 35B A3B ✓ `219.64424` → ✓ `219.64424`
- Qwen3.8 Omni Flash ✓ `219.644` → ✓ `219.644`
- Qwen3.5 Omni Plus ✓ `219.64424` → ✓ `219.64`
- GLM-5.4 ✓ `219.644238205` → ✓ `219.6442382057231`
- Kimi K3.1 Pro ✓ `219.6442382` → ✓ `219.6442382`
- Grok 4.6 ✓ `219.644` → ✓ `219.6442382057231`
- GPT-OSS 120B ✓ `219.64` → ✓ `219.66`

### Q46 · Laboratory

For a fasting lipid panel in mg/dL with total 226, HDL 51 and triglycerides 286, return estimated LDL in mg/dL using Sampson–NIH.

Reference `124.71488395878146` · [`lipid-panel`](../../docs/api/metabolism.md#lipid-panel) · field `ldl_mg_dl`

- Gemma 4 26B A4B IT (AWQ) ✓ `125.3` → ✓ `124.71`
- Qwen4 Max ✓ `124.71488` → ✓ `124.71488`
- Qwen4 35B A3B ✗ `length` → ✓ `124.71488`
- Qwen3.8 Omni Flash ✓ `124.3541667` → ✓ `124.71488395878143`
- Qwen3.5 Omni Plus ✗ `117.85714` → ✓ `124.71488`
- GLM-5.4 ✓ `124.7148839588` → ✗ `length`
- Kimi K3.1 Pro ✓ `124.71480013247` → ✓ `124.71488395878143`
- Grok 4.6 ✓ `124.71` → ✓ `124.71488`
- GPT-OSS 120B ✗ `146.01` → ✓ `124.71488`

### Q47 · Laboratory

Using the original 2013 Martin–Hopkins factor table, estimate LDL in mg/dL from fasting total cholesterol 211, HDL 63 and TG 234, all mg/dL.

Reference `112.54545454545455` · [`lipid-panel`](../../docs/api/metabolism.md#lipid-panel) · field `ldl_mg_dl`

- Gemma 4 26B A4B IT (AWQ) ✗ `124.3` → ✓ `112.55`
- Qwen4 Max ✗ `length` → ✓ `112.54545`
- Qwen4 35B A3B ✗ `length` → ✓ `112.54545`
- Qwen3.8 Omni Flash ✗ `126.393` → ✓ `112.55`
- Qwen3.5 Omni Plus ✗ `100.85106` → ✓ `112.55`
- GLM-5.4 ✗ `length` → ✗ `length`
- Kimi K3.1 Pro ✗ `length` → ✓ `112.54545454545455`
- Grok 4.6 ✓ `111.4375` → ✓ `112.54545`
- GPT-OSS 120B ✗ `103.0` → ✗ `101.2`

### Q48 · Laboratory

Use the original 2013 Martin–Hopkins method. Fasting total cholesterol 241, HDL 67, TG 359, all in mg/dL. Return the TG:VLDL divisor for this stratum.

Reference `7` · [`lipid-panel`](../../docs/api/metabolism.md#lipid-panel) · field `martin_factor`

- Gemma 4 26B A4B IT (AWQ) ✗ `5` → ✓ `7.0`
- Qwen4 Max ✗ `length` → ✗ `length`
- Qwen4 35B A3B ✗ `length` → ✓ `7.0`
- Qwen3.8 Omni Flash ✗ `8.0` → ✓ `7.0`
- Qwen3.5 Omni Plus ✗ `5.0` → ✓ `7.0`
- GLM-5.4 ✗ `length` → ✗ `length`
- Kimi K3.1 Pro ✗ `length` → ✓ `7.0`
- Grok 4.6 ✗ `7.8` → ✓ `7`
- GPT-OSS 120B ✗ `7.2` → ✗ `4.8`

### Q49 · Laboratory

Age 46, fasting total cholesterol 194 mg/dL, HDL 56 mg/dL and triglycerides 119 mg/dL. Calculate Friedewald LDL in mg/dL.

Reference `114.2` · [`friedewald`](../../docs/api/metabolism.md#friedewald) · field `ldl_mg_dl`

- Gemma 4 26B A4B IT (AWQ) ✗ `119` → ✓ `114.2`
- Qwen4 Max ✓ `114.2` → ✓ `114.2`
- Qwen4 35B A3B ✓ `114.2` → ✓ `114.2`
- Qwen3.8 Omni Flash ✓ `114.2` → ✓ `114.2`
- Qwen3.5 Omni Plus ✓ `114.2` → ✓ `114.2`
- GLM-5.4 ✓ `114.2` → ✓ `114.2`
- Kimi K3.1 Pro ✓ `114.2` → ✓ `114.2`
- Grok 4.6 ✓ `114.2` → ✓ `114.2`
- GPT-OSS 120B ✓ `114.2` → ✓ `114.2`

### Q50 · Laboratory

Compute blood PhenoAge in years (0.090165 variant). Age 57, albumin 45 g/L, creatinine 86 µmol/L, glucose 5.4 mmol/L, CRP 0.17 mg/dL, lymphocytes 28%, MCV 92 fL, RDW 13.4%, alkaline phosphatase 77 U/L, WBC 6.8 × 10⁹/L.

Reference `53.15575511956281` · [`phenoage`](../../docs/api/longevity.md#phenoage) · field `phenoage_years`

- Gemma 4 26B A4B IT (AWQ) ✗ `length` → ✓ `53.156`
- Qwen4 Max ✗ `length` → ✓ `53.155755119562784`
- Qwen4 35B A3B ✗ `length` → ✓ `53.155755`
- Qwen3.8 Omni Flash ✗ `59.6463` → ✓ `53.155755119562784`
- Qwen3.5 Omni Plus ✗ `53.84217` → ✓ `53.156`
- GLM-5.4 ✗ `length` → ✓ `53.1558`
- Kimi K3.1 Pro ✗ `length` → ✓ `53.155755119562784`
- Grok 4.6 ✓ `53.156` → ✓ `53.155755119562784`
- GPT-OSS 120B ✗ `51.435` → ✓ `53.155755119562784`

### Q51 · Time series

Given normal-to-normal intervals [834, 912, 872, 816, 804, 890, 853, 917, 929, 865, 842, 937] in ms, find RMSSD in ms.

Reference `58.479988807361195` · [`heart-rate-variability`](../../docs/api/cardiovascular.md#heart-rate-variability) · field `rmssd_ms`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `58.48`
- Qwen4 Max ✓ `58.47999` → ✓ `58.47999`
- Qwen4 35B A3B ✓ `58.47999` → ✓ `58.47999`
- Qwen3.8 Omni Flash ✓ `58.47999` → ✓ `58.47999`
- Qwen3.5 Omni Plus ✗ `42.95817` → ✓ `58.47999`
- GLM-5.4 ✓ `58.4799888` → ✓ `58.47999`
- Kimi K3.1 Pro ✓ `58.4799888074` → ✓ `58.4799888073612`
- Grok 4.6 ✓ `58.47999` → ✓ `58.48`
- GPT-OSS 120B ✓ `58.48` → ✓ `58.48`

### Q52 · Time series

Given normal-to-normal intervals [834, 912, 872, 816, 804, 890, 853, 917, 929, 865, 842, 937] in ms, find sample SDNN in ms.

Reference `44.65312436046906` · [`heart-rate-variability`](../../docs/api/cardiovascular.md#heart-rate-variability) · field `sdnn_ms`

- Gemma 4 26B A4B IT (AWQ) ✗ `42.837` → ✓ `44.653`
- Qwen4 Max ✓ `44.65312` → ✓ `44.65312`
- Qwen4 35B A3B ✓ `44.65312` → ✓ `44.65312`
- Qwen3.8 Omni Flash ✓ `44.65312436` → ✓ `44.65312436046906`
- Qwen3.5 Omni Plus ✗ `42.84739` → ✓ `44.65312`
- GLM-5.4 ✓ `44.653124` → ✓ `44.65312436046906`
- Kimi K3.1 Pro ✓ `44.65312436` → ✓ `44.65312436046906`
- Grok 4.6 ✓ `44.653` → ✓ `44.65312436046906`
- GPT-OSS 120B ✓ `44.653` → ✓ `44.653`

### Q53 · Time series

Given normal-to-normal intervals [834, 912, 872, 816, 804, 890, 853, 917, 929, 865, 842, 937] in ms, find pNN50 in percent, using strictly greater than 50 ms over all adjacent pairs.

Reference `54.54545454545455` · [`heart-rate-variability`](../../docs/api/cardiovascular.md#heart-rate-variability) · field `pnn50_percent`

- Gemma 4 26B A4B IT (AWQ) ✗ `33.333` → ✓ `54.54545454545455`
- Qwen4 Max ✓ `54.545455` → ✓ `54.54545454545455`
- Qwen4 35B A3B ✓ `54.54545` → ✓ `54.54545454545455`
- Qwen3.8 Omni Flash ✓ `54.5455` → ✓ `54.54545454545455`
- Qwen3.5 Omni Plus ✗ `41.6667` → ✓ `54.54545`
- GLM-5.4 ✓ `54.54545454545455` → ✓ `54.54545454545455`
- Kimi K3.1 Pro ✓ `54.54545454545454` → ✓ `54.54545454545455`
- Grok 4.6 ✓ `54.54545454545455` → ✓ `54.54545454545455`
- GPT-OSS 120B ✓ `54.545` → ✓ `54.545`

### Q54 · Time series

UTC sleep episodes: 2026-04-04T23:40:00Z to 2026-04-05T07:00:00Z, 2026-04-06T00:22:00Z to 2026-04-06T08:00:00Z. Return circular population SD of sleep onset in hours on a 24-hour clock (sqrt of minus twice log resultant length, converted to hours).

Reference `0.35024534753520226` · [`sleep-variability`](../../docs/api/lifestyle.md#sleep-variability) · field `onset_sd_hours`

- Gemma 4 26B A4B IT (AWQ) ✗ `invalid_answer` → ✓ `0.35024534753520226`
- Qwen4 Max ✗ `length` → ✓ `0.35024534753520226`
- Qwen4 35B A3B ✗ `length` → ✓ `0.35024534753520226`
- Qwen3.8 Omni Flash unavailable → ✓ `0.35024534753520226`
- Qwen3.5 Omni Plus ✗ `3.06852` → ✓ `0.35025`
- GLM-5.4 ✗ `length` → ✓ `0.35024535`
- Kimi K3.1 Pro ✗ `length` → ✓ `0.35024534753520226`
- Grok 4.6 ✓ `0.35024535` → ✓ `0.35024534753520226`
- GPT-OSS 120B ✓ `0.3509` → ✓ `0.3503`

### Q55 · Time series

UTC sleep episodes: 2026-04-04T21:24:00Z to 2026-04-05T07:00:00Z, 2026-04-05T23:54:00Z to 2026-04-06T08:00:00Z. Return circular population SD of sleep onset in hours on a 24-hour clock (sqrt of minus twice log resultant length, converted to hours).

Reference `1.261432447993395` · [`sleep-variability`](../../docs/api/lifestyle.md#sleep-variability) · field `onset_sd_hours`

- Gemma 4 26B A4B IT (AWQ) ✗ `5.1449` → ✓ `1.2614`
- Qwen4 Max ✗ `length` → ✓ `1.261432447993395`
- Qwen4 35B A3B ✗ `length` → ✓ `1.26143`
- Qwen3.8 Omni Flash ✓ `1.26143245` → ✓ `1.26143`
- Qwen3.5 Omni Plus ✗ `3.81972` → ✓ `1.26143`
- GLM-5.4 ✗ `length` → ✗ `length`
- Kimi K3.1 Pro ✗ `length` → ✓ `1.261432447993395`
- Grok 4.6 ✓ `1.2614324` → ✓ `1.261432447993395`
- GPT-OSS 120B ✓ `1.2614` → ✗ `length`

### Q56 · Time series

Compute the raw Sleep Regularity Index, scaled from -100 to 100. Start 2026-02-01T00:00:00Z, hourly epochs, 1 asleep, 0 awake. Day 1: 111111100000000000000001, day 2: 111111000000000000000011. Use every valid 24-hour pair.

Reference `83.33333333333334` · [`sleep-regularity-index`](../../docs/api/lifestyle.md#sleep-regularity-index) · field `score`

- Gemma 4 26B A4B IT (AWQ) ✗ `58.333333` → ✗ `72.72727`
- Qwen4 Max ✓ `83.33333` → ✓ `83.3333333333333`
- Qwen4 35B A3B ✗ `length` → ✗ `length`
- Qwen3.8 Omni Flash ✓ `83.3333333333` → ✗ `65.21739130434781`
- Qwen3.5 Omni Plus ✗ `41.6667` → ✓ `83.33333`
- GLM-5.4 ✓ `83.33333333333333` → ✓ `83.33333333333334`
- Kimi K3.1 Pro ✓ `83.33333333333333` → ✓ `83.33333333333333`
- Grok 4.6 ✓ `83.333` → ✓ `83.333`
- GPT-OSS 120B ✓ `83.33333` → ✓ `83.3333`

### Q57 · Time series

On 2026-06-08 UTC, CGM readings at 10:00, 10:04, 10:09, 10:20 and 10:23 were 67, 95, 182, 110 and 159 mg/dL. End at 10:30. Hold each reading forward until the next or end, capped at five minutes. Exclude gaps. Return time-weighted average in mg/dL.

Reference `126.27272727272727` · [`glucose-monitoring`](../../docs/api/lifestyle.md#glucose-monitoring) · field `mean_mg_dl`

- Gemma 4 26B A4B IT (AWQ) ✗ `114.22` → ✓ `126.27272727272727`
- Qwen4 Max ✓ `126.27273` → ✗ `invalid_tool_sequence`
- Qwen4 35B A3B ✓ `126.27273` → ✓ `126.27272727272727`
- Qwen3.8 Omni Flash ✓ `126.2727273` → ✓ `126.27272727272727`
- Qwen3.5 Omni Plus ✗ `124.348` → ✓ `126.27273`
- GLM-5.4 ✓ `126.2727272727` → ✓ `126.2727272727`
- Kimi K3.1 Pro ✓ `126.27272727272727` → ✓ `126.27272727272727`
- Grok 4.6 ✓ `126.27272727273` → ✓ `126.27272727272727`
- GPT-OSS 120B ✓ `126.273` → ✓ `126.27`

### Q58 · Time series

On 2026-06-08 UTC, CGM readings at 10:00, 10:04, 10:09, 10:20 and 10:23 were 67, 95, 182, 110 and 159 mg/dL. End at 10:30. Hold each reading forward until the next or end, capped at five minutes. Exclude gaps. Return percent of observed time within 70–180 mg/dL.

Reference `59.09090909090909` · [`glucose-monitoring`](../../docs/api/lifestyle.md#glucose-monitoring) · field `time_percent.in_range`

- Gemma 4 26B A4B IT (AWQ) ✗ `63.889` → ✓ `59.091`
- Qwen4 Max ✓ `59.09091` → ✓ `59.0909090909`
- Qwen4 35B A3B ✓ `59.09091` → ✓ `59.09091`
- Qwen3.8 Omni Flash ✓ `59.0909090909` → ✓ `59.09091`
- Qwen3.5 Omni Plus ✗ `61.304` → ✓ `59.09091`
- GLM-5.4 ✓ `59.0909` → ✓ `59.09090909090909`
- Kimi K3.1 Pro ✓ `59.0909` → ✓ `59.09090909090909`
- Grok 4.6 ✓ `59.090909` → ✓ `59.09090909090909`
- GPT-OSS 120B ✓ `59.0909` → ✓ `59.0909`

### Q59 · Time series

Caffeine log in UTC on 2026-05-04: 89 mg at 09:00, 56 mg at 15:30 and 18 mg at 17:45. Bedtime 23:30 UTC. How many mg in the preceding eight hours including the boundary?

Reference `74` · [`caffeine-timing`](../../docs/api/lifestyle.md#caffeine-timing) · field `within_window_mg`

- Gemma 4 26B A4B IT (AWQ) ✓ `74` → ✓ `74`
- Qwen4 Max ✓ `74.0` → ✓ `74.0`
- Qwen4 35B A3B ✓ `74.0` → ✓ `74.0`
- Qwen3.8 Omni Flash ✓ `74.0` → ✓ `74.0`
- Qwen3.5 Omni Plus ✓ `74.0` → ✓ `74.0`
- GLM-5.4 ✓ `74.0` → ✓ `74.0`
- Kimi K3.1 Pro ✓ `74.0` → ✓ `74.0`
- Grok 4.6 ✓ `74` → ✓ `74`
- GPT-OSS 120B ✓ `74.0` → ✓ `74`

### Q60 · Time series

Fiber diary in g per consecutive day: [21, 16, 34, None, 19, 25, 18]. Ignore the missing day. Return the population standard deviation in g for observed days.

Reference `5.983774357005414` · [`dietary-intake-summary`](../../docs/api/lifestyle.md#dietary-intake-summary) · field `summary.fiber_g.sd`

- Gemma 4 26B A4B IT (AWQ) ✗ `6.245` → ✓ `5.983773`
- Qwen4 Max ✓ `5.983774` → ✓ `5.98377`
- Qwen4 35B A3B ✓ `5.983774` → ✓ `5.98377`
- Qwen3.8 Omni Flash ✓ `5.98377` → ✓ `5.983774357005414`
- Qwen3.5 Omni Plus ✗ `6.244997998398398` → ✓ `5.9838`
- GLM-5.4 ✓ `5.9837744` → ✓ `5.9837744`
- Kimi K3.1 Pro ✓ `5.983774357` → ✓ `5.983774357005`
- Grok 4.6 ✓ `5.9838` → ✓ `5.983774357005414`
- GPT-OSS 120B ✓ `5.9838` → ✓ `5.9838`
