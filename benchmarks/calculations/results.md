# Calculation benchmark results

The [study design and limitations](README.md) explain the two conditions, answer key and accuracy threshold. Each model answered the same 60 questions twice in separate conversations. The headline scores measure the final answer. The change is in percentage points (pp).

| Router model | Direct | With BioMathKit | Change (pp) | Wrong → right | Right → wrong | 95% resampling range (pp) |
|---|---:|---:|---:|---:|---:|---:|
| GPT-6.2 Sol | 54/60 (90.0%) | 59/60 (98.3%) | +8.3 | 6 | 1 | +0.0 to +16.7 |
| Claude Opus 5.5 | 59/60 (98.3%) | 58/60 (96.7%) | -1.7 | 0 | 1 | -5.0 to +0.0 |
| Gemini 4 Argon | 53/60 (88.3%) | 60/60 (100.0%) | +11.7 | 7 | 0 | +5.0 to +20.0 |

## By domain

Each cell gives the number correct out of 10, direct → assisted.

| Domain | GPT-6.2 Sol | Claude Opus 5.5 | Gemini 4 Argon |
|---|---:|---:|---:|
| Food | 10 → 10 | 10 → 10 | 10 → 10 |
| Diet and energy | 7 → 10 | 9 → 9 | 9 → 10 |
| Body and growth | 9 → 9 | 10 → 10 | 10 → 10 |
| Cardiovascular | 10 → 10 | 10 → 10 | 9 → 10 |
| Laboratory | 8 → 10 | 10 → 9 | 8 → 10 |
| Time series | 10 → 10 | 10 → 10 | 7 → 10 |

## Tool use and answer format

The denominator includes all 60 questions, including missing or invalid final answers. A valid call means that BioMathKit ran. The model may still have chosen the wrong method or inputs, or copied the wrong output.

| Model | Requested a tool | Valid call | Intended method ran | Replayed output passed | No usable final answer, direct / assisted |
|---|---:|---:|---:|---:|---:|
| GPT-6.2 Sol | 57 | 57 | 57 | 57 | 0 / 1 |
| Claude Opus 5.5 | 57 | 55 | 55 | 55 | 0 / 0 |
| Gemini 4 Argon | 60 | 59 | 59 | 59 | 0 / 0 |

## Sensitivity to numerical tolerance

Counts out of 60. The 1% setting is the primary result. The other thresholds are sensitivity checks. The three exact-match items stay fixed.

| Model | 0.1% direct → assisted | 1% direct → assisted | 10% direct → assisted |
|---|---:|---:|---:|
| GPT-6.2 Sol | 54 → 59 | 54 → 59 | 58 → 59 |
| Claude Opus 5.5 | 59 → 58 | 59 → 58 | 60 → 59 |
| Gemini 4 Argon | 53 → 60 | 53 → 60 | 57 → 60 |

## Per-question audit

Each pair shows the direct result first. A check mark is a pass and a cross is a miss. Scoring uses full precision. See [the recorded answers](trials.jsonl) for exact values, tool selections and successful inputs.


### Q01 · Food

A 183 g edible portion has 247 kcal per 100 g. How many kcal are in the portion?

Reference `452.01` · [`food-portion`](../../docs/api/food.md#food-portion) · field `amounts.energy_kcal`

- GPT-6.2 Sol ✓ `452.01` → ✓ `452.01`
- Claude Opus 5.5 ✓ `452.01` → ✓ `452.01`
- Gemini 4 Argon ✓ `452.01` → ✓ `452.01`

### Q02 · Food

With a purchased weight of 865 g and an edible fraction of 73%, how many grams are edible?

Reference `631.4499999999999` · [`edible-portion`](../../docs/api/food.md#edible-portion) · field `edible_g`

- GPT-6.2 Sol ✓ `631.45` → ✓ `631.45`
- Claude Opus 5.5 ✓ `631.45` → ✓ `631.45`
- Gemini 4 Argon ✓ `631.45` → ✓ `631.45`

### Q03 · Food

A liquid has density 1.032 g/mL. How many 78 g servings are in 235 mL?

Reference `3.1092307692307695` · [`portion-conversion`](../../docs/api/food.md#portion-conversion) · field `servings`

- GPT-6.2 Sol ✓ `3.1092308` → ✓ `3.1092308`
- Claude Opus 5.5 ✓ `3.1092308` → ✓ `3.1092`
- Gemini 4 Argon ✓ `3.10923` → ✓ `3.10923`

### Q04 · Food

A prepared portion has 21.3 g available carbohydrate, 13.7 g protein and 8.6 g fat. Use general Atwater factors. Return kcal.

Reference `217.39999999999998` · [`meal-energy`](../../docs/api/nutrition.md#meal-energy) · field `energy_kcal`

- GPT-6.2 Sol ✓ `217.4` → ✓ `217.4`
- Claude Opus 5.5 ✓ `217.4` → ✓ `217.4`
- Gemini 4 Argon ✓ `217.4` → ✓ `217.4`

### Q05 · Food

Under EU Regulation 1169/2011 Annex XIV, calculate label energy in kcal for 18 g available carbohydrate excluding polyols, 7 g protein, 12 g fat, 5 g fibre, 9 g non-erythritol polyols, 4 g erythritol, 3 g organic acids and no other energy sources.

Reference `248.6` · [`food-label-energy`](../../docs/api/food.md#food-label-energy) · field `kcal`

- GPT-6.2 Sol ✓ `248.6` → ✓ `248.6`
- Claude Opus 5.5 ✓ `248.6` → ✓ `248.6`
- Gemini 4 Argon ✓ `248.6` → ✓ `248.6`

### Q06 · Food

A 196 g serving supplies 29.4 g protein and 374 kcal in total. Return g protein per 1,000 kcal.

Reference `78.6096256684492` · [`nutrient-density`](../../docs/api/food.md#nutrient-density) · field `per_1000_kcal.protein_g`

- GPT-6.2 Sol ✓ `78.60963` → ✓ `78.609626`
- Claude Opus 5.5 ✓ `78.6096` → ✓ `78.609626`
- Gemini 4 Argon ✓ `78.6096` → ✓ `78.6096256684492`

### Q07 · Food

Ingredient A weighs 162 g and has 3.8 g fiber per 100 g. Ingredient B weighs 68 g and its fiber content was not reported. What is the complete meal's total fiber in grams? Return null if unknown.

Reference `null` · [`meal-nutrients`](../../docs/api/food.md#meal-nutrients) · field `amounts.fiber_g`

- GPT-6.2 Sol ✓ `null` → ✓ `null`
- Claude Opus 5.5 ✓ `null` → ✓ `null`
- Gemini 4 Argon ✓ `null` → ✓ `null`

### Q08 · Food

A raw ingredient weighs 425 g, with 36 mg vitamin C per 100 g. Cooking retains 72%. A garnish adds 3.5 mg vitamin C after cooking. Finished dish including the 20 g garnish weighs 370 g and makes 3 equal servings. Return vitamin C in mg per serving.

Reference `37.88666666666666` · [`recipe-nutrients`](../../docs/api/food.md#recipe-nutrients) · field `per_serving.vitamin_c_mg`

- GPT-6.2 Sol ✓ `37.886667` → ✓ `37.886667`
- Claude Opus 5.5 ✓ `37.886667` → ✓ `37.886667`
- Gemini 4 Argon ✓ `37.886667` → ✓ `37.88667`

### Q09 · Food

Replace 185 g of food A (162 kcal, 6.4 g protein per 100 g) with food B (214 kcal, 14.8 g protein per 100 g, standard serving 100 g) at equal energy. How many grams does protein change by, replacement minus original?

Reference `8.886915887850467` · [`food-substitution`](../../docs/api/food.md#food-substitution) · field `changes.protein_g`

- GPT-6.2 Sol ✓ `8.8869` → ✓ `8.8869159`
- Claude Opus 5.5 ✓ `8.886916` → ✓ `8.8869`
- Gemini 4 Argon ✓ `8.87813` → ✓ `8.88691588785047`

### Q10 · Food

Reported iron per 100 g for three ingredients: A (120 g) has 2 mg, B (75 g) is unknown, C (90 g) has a measured zero. What fraction of the meal weight has reported iron data? Return 0 to 1.

Reference `0.7368421052631579` · [`nutrient-coverage`](../../docs/api/food.md#nutrient-coverage) · field `coverage.iron_mg`

- GPT-6.2 Sol ✓ `0.73684` → ✓ `0.7368421053`
- Claude Opus 5.5 ✓ `0.73684` → ✓ `0.73684`
- Gemini 4 Argon ✓ `0.7368421` → ✓ `0.736842105263158`

### Q11 · Diet and energy

Using glucose as 100, a serving has GI 57 and 36.2 g available carbohydrate. Return glycemic load.

Reference `20.634` · [`glycemic-load`](../../docs/api/diet.md#glycemic-load) · field `glycemic_load`

- GPT-6.2 Sol ✓ `20.634` → ✓ `20.634`
- Claude Opus 5.5 ✓ `20.634` → ✓ `20.634`
- Gemini 4 Argon ✓ `20.634` → ✓ `20.634`

### Q12 · Diet and energy

A 34-year-old ate 28.7 g naturally occurring fiber on a 2,365 kcal day. Use 4.184 kJ per kcal. Return fiber density in g/MJ.

Reference `2.9004078761738064` · [`fiber-density`](../../docs/api/diet.md#fiber-density) · field `g_per_mj`

- GPT-6.2 Sol ✓ `2.90053` → ✓ `2.9004079`
- Claude Opus 5.5 ✓ `2.900408` → ✓ `2.9004`
- Gemini 4 Argon ✓ `2.9004088871950504` → ✓ `2.90040787617381`

### Q13 · Diet and energy

Using EFSA's protein PRI for a 14-year-old girl of reference weight 49 kg, standard life stage, return grams per day.

Reference `42.63` · [`protein-requirement`](../../docs/api/diet.md#protein-requirement) · field `g_day`

- GPT-6.2 Sol ✓ `42.63` → ✓ `42.63`
- Claude Opus 5.5 ✓ `42.63` → ✓ `42.63`
- Gemini 4 Argon ✓ `42.63` → ✓ `42.63`

### Q14 · Diet and energy

Using the EFSA protein PRI for a 29-year-old woman in the third trimester, pre-pregnancy reference weight 57.5 kg, return grams per day including the increment.

Reference `75.725` · [`protein-requirement`](../../docs/api/diet.md#protein-requirement) · field `g_day`

- GPT-6.2 Sol ✓ `75.725` → ✓ `75.725`
- Claude Opus 5.5 ✓ `75.725` → ✓ `75.725`
- Gemini 4 Argon ✓ `75.725` → ✓ `75.725`

### Q15 · Diet and energy

A 7-year-old ate 218 g fruit and vegetables, excluding juice and starchy roots. Under WHO 2023 recommendations how many more grams reach the daily minimum?

Reference `132` · [`fruit-vegetable-intake`](../../docs/api/diet.md#fruit-vegetable-intake) · field `gap_g`

- GPT-6.2 Sol ✗ `182` → ✓ `132`
- Claude Opus 5.5 ✓ `132.0` → ✓ `132.0`
- Gemini 4 Argon ✓ `132` → ✓ `132`

### Q16 · Diet and energy

A 42-year-old male consumes magnesium: 283 mg naturally in food, 51 mg added as magnesium citrate in fortified water and supplements containing 79 and 128 mg elemental magnesium as citrate. Under EFSA, what amount in mg counts against the magnesium UL?

Reference `258` · [`supplement-exposure`](../../docs/api/assessment.md#supplement-exposure) · field `compared`

- GPT-6.2 Sol ✓ `258` → ✓ `258`
- Claude Opus 5.5 ✓ `258.0` → ✓ `258.0`
- Gemini 4 Argon ✓ `258` → ✓ `258`

### Q17 · Diet and energy

Use the simplified Mifflin–St Jeor equation for a 36-year-old woman, 168 cm and 63.4 kg. Return resting energy in kcal/day.

Reference `1343.0` · [`resting-energy`](../../docs/api/energy.md#resting-energy) · field `kcal_day`

- GPT-6.2 Sol ✓ `1343` → ✓ `1343.0`
- Claude Opus 5.5 ✓ `1343.0` → ✓ `1343.0`
- Gemini 4 Argon ✓ `1343` → ✓ `1343`

### Q18 · Diet and energy

A 52-year-old man weighs 79.6 kg and is 182 cm tall. Estimate resting kcal/day using the 1984 Roza–Shizgal revised Harris–Benedict equation.

Reference `1732.9772000000003` · [`resting-energy`](../../docs/api/energy.md#resting-energy) · field `kcal_day`

- GPT-6.2 Sol ✓ `1732.9772` → ✓ `1732.9772`
- Claude Opus 5.5 ✓ `1732.9772` → ✓ `1732.9772`
- Gemini 4 Argon ✓ `1732.9772` → ✓ `1732.9772`

### Q19 · Diet and energy

Calculate the 2023 US/Canada DRI estimated energy requirement (kcal/day) for an active 12-year-old girl, 151 cm, 43 kg. Include the growth allowance.

Reference `2134.81` · [`energy-requirement`](../../docs/api/energy.md#energy-requirement) · field `kcal_day`

- GPT-6.2 Sol ✗ `2201.5` → ✓ `2134.81`
- Claude Opus 5.5 ✓ `2134.81` → ✓ `2134.81`
- Gemini 4 Argon ✓ `2134.81` → ✓ `2134.81`

### Q20 · Diet and energy

Use the 2023 US/Canada DRI equation for a low-active pregnant woman aged 32, 169 cm, current weight 73 kg, gestation week 26, pre-pregnancy BMI 23.2. Include pregnancy costs. Return estimated kcal/day.

Reference `2779.2` · [`energy-requirement`](../../docs/api/energy.md#energy-requirement) · field `kcal_day`

- GPT-6.2 Sol ✗ `2552.57` → ✓ `2779.2`
- Claude Opus 5.5 ✗ `3000.74` → ✗ `3020.74`
- Gemini 4 Argon ✗ `3001.42` → ✓ `2779.2`

### Q21 · Body and growth

Age 41, height 1.73 m, weight 83.6 kg. Calculate BMI in kg/m².

Reference `27.932774232349892` · [`bmi`](../../docs/api/anthropometry.md#bmi) · field `bmi_kg_m2`

- GPT-6.2 Sol ✓ `27.93277` → ✓ `27.932774`
- Claude Opus 5.5 ✓ `27.93277` → ✓ `27.932774`
- Gemini 4 Argon ✓ `27.93277` → ✓ `27.93277`

### Q22 · Body and growth

Find Mosteller body surface area in square meters for 104 cm and 16.9 kg.

Reference `0.698729004852541` · [`body-surface-area`](../../docs/api/anthropometry.md#body-surface-area) · field `area_m2`

- GPT-6.2 Sol ✓ `0.698729` → ✓ `0.698729`
- Claude Opus 5.5 ✓ `0.69873` → ✓ `0.69873`
- Gemini 4 Argon ✓ `0.698729` → ✓ `0.698729`

### Q23 · Body and growth

Age 38, height 184 cm, weight 91.2 kg and body fat 19.7%. Return unadjusted fat-free mass index (kg/m²).

Reference `21.63090737240076` · [`fat-free-mass-index`](../../docs/api/anthropometry.md#fat-free-mass-index) · field `ffmi_kg_m2`

- GPT-6.2 Sol ✓ `21.6309` → ✓ `21.630907`
- Claude Opus 5.5 ✓ `21.630907` → ✓ `21.630907`
- Gemini 4 Argon ✓ `21.63091` → ✓ `21.6309`

### Q24 · Body and growth

A 39-year-old woman weighs 68 kg at 165 cm. Using the Boer equation, return lean body mass in kg.

Reference `46.881` · [`lean-body-mass`](../../docs/api/anthropometry.md#lean-body-mass) · field `lean_mass_kg`

- GPT-6.2 Sol ✓ `46.881` → ✓ `46.881`
- Claude Opus 5.5 ✓ `46.881` → ✓ `46.881`
- Gemini 4 Argon ✓ `46.881` → ✓ `46.881`

### Q25 · Body and growth

Compute Bergman's body adiposity index for a 37-year-old, hip 102.5 cm and height 172 cm. Return the numeric BAI.

Reference `27.43925424154645` · [`body-adiposity-index`](../../docs/api/anthropometry.md#body-adiposity-index) · field `bai`

- GPT-6.2 Sol ✓ `27.439` → ✓ `27.439254`
- Claude Opus 5.5 ✓ `27.43925` → ✓ `27.43925`
- Gemini 4 Argon ✓ `27.43925` → ✓ `27.439254`

### Q26 · Body and growth

Age 48, height 177 cm, weight 84 kg and waist 92 cm. Compute the Thomas body roundness index using constants 364.2 and 365.5.

Reference `3.737206744460309` · [`body-shape`](../../docs/api/anthropometry.md#body-shape) · field `bri`

- GPT-6.2 Sol ✓ `3.7372` → ✓ `3.7372067`
- Claude Opus 5.5 ✓ `3.7372` → ✓ `3.7372`
- Gemini 4 Argon ✓ `3.73721` → ✓ `3.73720674446031`

### Q27 · Body and growth

Age 46, height 166 cm, weight 74 kg, waist 85 cm. Return the Valdez conicity index using constant 0.109.

Reference `1.1679671065829702` · [`body-shape`](../../docs/api/anthropometry.md#body-shape) · field `conicity`

- GPT-6.2 Sol ✓ `1.16797` → ✓ `1.16796`
- Claude Opus 5.5 ✓ `1.167967` → ✓ `1.167967`
- Gemini 4 Argon ✓ `1.16797` → ✓ `1.167967`

### Q28 · Body and growth

Estimate body fat percentage for a 40-year-old man using Hodgdon–Beckett body density in cm then Siri. Height 181 cm, neck 39 cm, abdomen at the navel 94 cm.

Reference `21.72606872784212` · [`body-fat`](../../docs/api/anthropometry.md#body-fat) · field `body_fat_percent`

- GPT-6.2 Sol ✓ `21.726` → ✗ `invalid_answer`
- Claude Opus 5.5 ✓ `21.7261` → ✓ `21.726`
- Gemini 4 Argon ✓ `21.725998` → ✓ `21.72607`

### Q29 · Body and growth

Use the Hodgdon–Beckett density equation for women in centimeters and Siri. Age 38, height 165 cm, neck 32 cm, natural waist 76 cm, hip 102 cm. Return body fat percent.

Reference `31.403303802952166` · [`body-fat`](../../docs/api/anthropometry.md#body-fat) · field `body_fat_percent`

- GPT-6.2 Sol ✓ `31.403` → ✓ `31.403304`
- Claude Opus 5.5 ✓ `31.4033` → ✓ `31.403`
- Gemini 4 Argon ✓ `31.40331` → ✓ `31.4033`

### Q30 · Body and growth

Use the 2022 extended CDC BMI-for-age reference for a girl aged 102.5 months, height 130 cm and weight 41.488824 kg. Return percentile on a 0–100 scale.

Reference `98` · [`bmi-for-age`](../../docs/api/growth.md#bmi-for-age) · field `percentile`

- GPT-6.2 Sol ✗ `99.5` → ✓ `97.999976`
- Claude Opus 5.5 ✓ `97.97` → ✓ `97.99998`
- Gemini 4 Argon ✓ `98.05` → ✓ `97.9999763701971`

### Q31 · Cardiovascular

ECG QT 367 ms, RR 704 ms. Calculate Fridericia QTc in ms.

Reference `412.5486571982439` · [`qtc`](../../docs/api/cardiovascular.md#qtc) · field `fridericia_ms`

- GPT-6.2 Sol ✓ `412.55` → ✓ `412.54866`
- Claude Opus 5.5 ✓ `412.549` → ✓ `412.55`
- Gemini 4 Argon ✓ `412.54865` → ✓ `412.548657`

### Q32 · Cardiovascular

Using Hodges correction, return QTc in ms for QT 414 ms, RR 868 ms.

Reference `429.96774193548384` · [`qtc`](../../docs/api/cardiovascular.md#qtc) · field `hodges_ms`

- GPT-6.2 Sol ✓ `429.96774` → ✓ `429.96774`
- Claude Opus 5.5 ✓ `429.96774` → ✓ `429.96774`
- Gemini 4 Argon ✓ `429.96774` → ✓ `429.967741935484`

### Q33 · Cardiovascular

Systolic pressures in mmHg: left arm 121, right arm 129, dorsalis pedis 108 and posterior tibial 117 on one leg. Find the ankle-brachial index using the higher pressure at each site.

Reference `0.9069767441860465` · [`ankle-brachial-index`](../../docs/api/cardiovascular.md#ankle-brachial-index) · field `ratio`

- GPT-6.2 Sol ✓ `0.90698` → ✓ `0.90698`
- Claude Opus 5.5 ✓ `0.90698` → ✓ `0.90698`
- Gemini 4 Argon ✓ `0.9069767` → ✓ `0.90698`

### Q34 · Cardiovascular

Calculate aortic valve area in cm² by the continuity equation. Circular LVOT diameter 2.13 cm, LVOT VTI 19.8 cm, aortic VTI 79.6 cm.

Reference `0.8863417583524382` · [`aortic-valve-area`](../../docs/api/cardiovascular.md#aortic-valve-area) · field `area_cm2`

- GPT-6.2 Sol ✓ `0.88634` → ✓ `0.88634`
- Claude Opus 5.5 ✓ `0.88634` → ✓ `0.88634`
- Gemini 4 Argon ✓ `0.8863418` → ✓ `0.886342`

### Q35 · Cardiovascular

For age 47 and resting pulse 58 bpm, compute the 67% heart rate reserve target using Tanaka's age-predicted maximum and the Karvonen method. Return bpm.

Reference `136.457` · [`target-heart-rate`](../../docs/api/cardiovascular.md#target-heart-rate) · field `target_bpm`

- GPT-6.2 Sol ✓ `136.457` → ✓ `136.457`
- Claude Opus 5.5 ✓ `136.457` → ✓ `136.457`
- Gemini 4 Argon ✓ `136.457` → ✓ `136.457`

### Q36 · Cardiovascular

A woman aged 63 weighs 69 kg, is 164 cm tall and walked 448 m in six minutes. Use the Enright–Sherrill healthy adult equation to return percentage of predicted distance.

Reference `91.2628083684736` · [`six-minute-walk`](../../docs/api/cardiovascular.md#six-minute-walk) · field `percent_predicted`

- GPT-6.2 Sol ✓ `91.263` → ✓ `91.262808`
- Claude Opus 5.5 ✓ `91.26281` → ✓ `91.262808`
- Gemini 4 Argon ✓ `91.2628` → ✓ `91.2628`

### Q37 · Cardiovascular

A man aged 57, 178 cm, 88 kg, walked 530 m in six minutes. Return predicted distance in meters using the Enright–Sherrill male equation.

Reference `597.4400000000002` · [`six-minute-walk`](../../docs/api/cardiovascular.md#six-minute-walk) · field `predicted_m`

- GPT-6.2 Sol ✓ `597.44` → ✓ `597.44`
- Claude Opus 5.5 ✓ `597.44` → ✓ `597.44`
- Gemini 4 Argon ✓ `597.44` → ✓ `597.44`

### Q38 · Cardiovascular

Use the 2008 Framingham general CVD continuous lipid equation for a man aged 56, total cholesterol 212 and HDL 48 mg/dL, treated systolic BP 137 mmHg, smoker, no diabetes, no prior CVD. What is ten-year risk in percent?

Reference `33.30094494874659` · [`framingham-cvd`](../../docs/api/cardiovascular.md#framingham-cvd) · field `ten_year_percent`

- GPT-6.2 Sol ✓ `33.3` → ✓ `33.301`
- Claude Opus 5.5 ✓ `33.301` → ✓ `33.301`
- Gemini 4 Argon ✓ `33.301` → ✓ `33.3009449487467`

### Q39 · Cardiovascular

2008 Framingham general CVD continuous lipid equation: woman aged 62, total cholesterol 232 and HDL 61 mg/dL, untreated systolic BP 126 mmHg, nonsmoker, diabetes present, no prior CVD. Return ten-year risk in percent.

Reference `14.77417962592943` · [`framingham-cvd`](../../docs/api/cardiovascular.md#framingham-cvd) · field `ten_year_percent`

- GPT-6.2 Sol ✓ `14.77` → ✓ `14.774`
- Claude Opus 5.5 ✓ `14.774` → ✓ `14.774`
- Gemini 4 Argon ✗ `17.6487` → ✓ `14.7741796259294`

### Q40 · Cardiovascular

Adult aged 49, female, BMI inputs 165 cm and 82 kg, waist 91 cm, at least 30 min activity daily, does not eat produce daily, regular BP medication, past high glucose, parent with diabetes. Return the eight-item FINDRISC point total.

Reference `22` · [`findrisc`](../../docs/api/metabolism.md#findrisc) · field `points`

- GPT-6.2 Sol ✓ `22` → ✓ `22`
- Claude Opus 5.5 ✓ `22` → ✓ `22`
- Gemini 4 Argon ✓ `22` → ✓ `22`

### Q41 · Laboratory

At age 35, fasting glucose 103 mg/dL and insulin 12.4 µIU/mL. Return HOMA1-IR.

Reference `3.1535802469135805` · [`homa1`](../../docs/api/metabolism.md#homa1) · field `ir`

- GPT-6.2 Sol ✓ `3.15358` → ✓ `3.1535802469`
- Claude Opus 5.5 ✓ `3.15358` → ✓ `3.1535802469`
- Gemini 4 Argon ✓ `3.15358` → ✓ `3.15358024691358`

### Q42 · Laboratory

At age 45 with fasting glucose 89 mg/dL and insulin 7.3 µIU/mL, calculate HOMA1 beta cell function in percent.

Reference `101.07692307692308` · [`homa1`](../../docs/api/metabolism.md#homa1) · field `beta_percent`

- GPT-6.2 Sol ✓ `101.08` → ✓ `101.07692`
- Claude Opus 5.5 ✓ `101.07692` → ✓ `101.07692`
- Gemini 4 Argon ✓ `101.07692` → ✓ `101.076923076923`

### Q43 · Laboratory

Compute conventional base-10 QUICKI for age 42, fasting glucose 94.2 mg/dL and fasting insulin 8.6 µIU/mL.

Reference `0.34381400426030717` · [`quicki`](../../docs/api/metabolism.md#quicki) · field `quicki`

- GPT-6.2 Sol ✓ `0.343814` → ✓ `0.34381`
- Claude Opus 5.5 ✓ `0.34381` → ✓ `0.34381`
- Gemini 4 Argon ✓ `0.343814` → ✓ `0.343814`

### Q44 · Laboratory

Age 54, HbA1c 6.7%. Calculate ADAG estimated average glucose in mg/dL.

Reference `145.58999999999997` · [`estimated-average-glucose`](../../docs/api/metabolism.md#estimated-average-glucose) · field `mg_dl`

- GPT-6.2 Sol ✓ `145.59` → ✓ `145.59`
- Claude Opus 5.5 ✓ `145.59` → ✓ `145.59`
- Gemini 4 Argon ✓ `145.59` → ✓ `145.59`

### Q45 · Laboratory

For cholesterol 5.68 mmol/L, convert to mg/dL using the factor 0.02586 mmol/L per mg/dL.

Reference `219.6442382057231` · [`concentration`](../../docs/api/conversion.md#concentration) · field `value`

- GPT-6.2 Sol ✓ `219.64424` → ✓ `219.64424`
- Claude Opus 5.5 ✓ `219.64424` → ✓ `219.64`
- Gemini 4 Argon ✓ `219.64424` → ✓ `219.644238205723`

### Q46 · Laboratory

For a fasting lipid panel in mg/dL with total 226, HDL 51 and triglycerides 286, return estimated LDL in mg/dL using Sampson–NIH.

Reference `124.71488395878146` · [`lipid-panel`](../../docs/api/metabolism.md#lipid-panel) · field `ldl_mg_dl`

- GPT-6.2 Sol ✓ `124.715` → ✓ `124.71488`
- Claude Opus 5.5 ✓ `124.71488` → ✓ `124.71`
- Gemini 4 Argon ✓ `124.71488` → ✓ `124.714883958781`

### Q47 · Laboratory

Using the original 2013 Martin–Hopkins factor table, estimate LDL in mg/dL from fasting total cholesterol 211, HDL 63 and TG 234, all mg/dL.

Reference `112.54545454545455` · [`lipid-panel`](../../docs/api/metabolism.md#lipid-panel) · field `ldl_mg_dl`

- GPT-6.2 Sol ✗ `108.34` → ✓ `112.54545`
- Claude Opus 5.5 ✓ `112.55` → ✓ `112.55`
- Gemini 4 Argon ✓ `112.54545` → ✓ `112.54545`

### Q48 · Laboratory

Use the original 2013 Martin–Hopkins method. Fasting total cholesterol 241, HDL 67, TG 359, all in mg/dL. Return the TG:VLDL divisor for this stratum.

Reference `7` · [`lipid-panel`](../../docs/api/metabolism.md#lipid-panel) · field `martin_factor`

- GPT-6.2 Sol ✗ `6.9` → ✓ `7.0`
- Claude Opus 5.5 ✓ `7.0` → ✗ `6.9`
- Gemini 4 Argon ✗ `7.5` → ✓ `7`

### Q49 · Laboratory

Age 46, fasting total cholesterol 194 mg/dL, HDL 56 mg/dL and triglycerides 119 mg/dL. Calculate Friedewald LDL in mg/dL.

Reference `114.2` · [`friedewald`](../../docs/api/metabolism.md#friedewald) · field `ldl_mg_dl`

- GPT-6.2 Sol ✓ `114.2` → ✓ `114.2`
- Claude Opus 5.5 ✓ `114.2` → ✓ `114.2`
- Gemini 4 Argon ✓ `114.2` → ✓ `114.2`

### Q50 · Laboratory

Compute blood PhenoAge in years (0.090165 variant). Age 57, albumin 45 g/L, creatinine 86 µmol/L, glucose 5.4 mmol/L, CRP 0.17 mg/dL, lymphocytes 28%, MCV 92 fL, RDW 13.4%, alkaline phosphatase 77 U/L, WBC 6.8 × 10⁹/L.

Reference `53.15575511956281` · [`phenoage`](../../docs/api/longevity.md#phenoage) · field `phenoage_years`

- GPT-6.2 Sol ✓ `53.16` → ✓ `53.155755`
- Claude Opus 5.5 ✓ `53.1558` → ✓ `53.155755`
- Gemini 4 Argon ✗ `51.34572` → ✓ `53.1557551195628`

### Q51 · Time series

Given normal-to-normal intervals [834, 912, 872, 816, 804, 890, 853, 917, 929, 865, 842, 937] in ms, find RMSSD in ms.

Reference `58.479988807361195` · [`heart-rate-variability`](../../docs/api/cardiovascular.md#heart-rate-variability) · field `rmssd_ms`

- GPT-6.2 Sol ✓ `58.4793` → ✓ `58.479989`
- Claude Opus 5.5 ✓ `58.47999` → ✓ `58.479988807361195`
- Gemini 4 Argon ✗ `59.354865` → ✓ `58.4799888073612`

### Q52 · Time series

Given normal-to-normal intervals [834, 912, 872, 816, 804, 890, 853, 917, 929, 865, 842, 937] in ms, find sample SDNN in ms.

Reference `44.65312436046906` · [`heart-rate-variability`](../../docs/api/cardiovascular.md#heart-rate-variability) · field `sdnn_ms`

- GPT-6.2 Sol ✓ `44.6531` → ✓ `44.653124`
- Claude Opus 5.5 ✓ `44.6531` → ✓ `44.653124`
- Gemini 4 Argon ✓ `44.653124` → ✓ `44.6531243604691`

### Q53 · Time series

Given normal-to-normal intervals [834, 912, 872, 816, 804, 890, 853, 917, 929, 865, 842, 937] in ms, find pNN50 in percent, using strictly greater than 50 ms over all adjacent pairs.

Reference `54.54545454545455` · [`heart-rate-variability`](../../docs/api/cardiovascular.md#heart-rate-variability) · field `pnn50_percent`

- GPT-6.2 Sol ✓ `54.545455` → ✓ `54.545454545`
- Claude Opus 5.5 ✓ `54.545` → ✓ `54.545`
- Gemini 4 Argon ✓ `54.54545` → ✓ `54.5454545454545`

### Q54 · Time series

UTC sleep episodes: 2026-04-04T23:40:00Z to 2026-04-05T07:00:00Z, 2026-04-06T00:22:00Z to 2026-04-06T08:00:00Z. Return circular population SD of sleep onset in hours on a 24-hour clock (sqrt of minus twice log resultant length, converted to hours).

Reference `0.35024534753520226` · [`sleep-variability`](../../docs/api/lifestyle.md#sleep-variability) · field `onset_sd_hours`

- GPT-6.2 Sol ✓ `0.35025` → ✓ `0.35024534753520226`
- Claude Opus 5.5 ✓ `0.350247` → ✓ `0.35024534753520226`
- Gemini 4 Argon ✓ `0.350245` → ✓ `0.350245347535202`

### Q55 · Time series

UTC sleep episodes: 2026-04-04T21:24:00Z to 2026-04-05T07:00:00Z, 2026-04-05T23:54:00Z to 2026-04-06T08:00:00Z. Return circular population SD of sleep onset in hours on a 24-hour clock (sqrt of minus twice log resultant length, converted to hours).

Reference `1.261432447993395` · [`sleep-variability`](../../docs/api/lifestyle.md#sleep-variability) · field `onset_sd_hours`

- GPT-6.2 Sol ✓ `1.26143` → ✓ `1.2614324`
- Claude Opus 5.5 ✓ `1.26143` → ✓ `1.261432448`
- Gemini 4 Argon ✓ `1.26123` → ✓ `1.26143244799339`

### Q56 · Time series

Compute the raw Sleep Regularity Index, scaled from -100 to 100. Start 2026-02-01T00:00:00Z, hourly epochs, 1 asleep, 0 awake. Day 1: 111111100000000000000001, day 2: 111111000000000000000011. Use every valid 24-hour pair.

Reference `83.33333333333334` · [`sleep-regularity-index`](../../docs/api/lifestyle.md#sleep-regularity-index) · field `score`

- GPT-6.2 Sol ✓ `83.333333` → ✓ `83.333333`
- Claude Opus 5.5 ✓ `83.333` → ✓ `83.333`
- Gemini 4 Argon ✓ `83.33333` → ✓ `83.3333333333333`

### Q57 · Time series

On 2026-06-08 UTC, CGM readings at 10:00, 10:04, 10:09, 10:20 and 10:23 were 67, 95, 182, 110 and 159 mg/dL. End at 10:30. Hold each reading forward until the next or end, capped at five minutes. Exclude gaps. Return time-weighted average in mg/dL.

Reference `126.27272727272727` · [`glucose-monitoring`](../../docs/api/lifestyle.md#glucose-monitoring) · field `mean_mg_dl`

- GPT-6.2 Sol ✓ `126.27273` → ✓ `126.27273`
- Claude Opus 5.5 ✓ `126.27273` → ✓ `126.27273`
- Gemini 4 Argon ✗ `124.55` → ✓ `126.272727272727`

### Q58 · Time series

On 2026-06-08 UTC, CGM readings at 10:00, 10:04, 10:09, 10:20 and 10:23 were 67, 95, 182, 110 and 159 mg/dL. End at 10:30. Hold each reading forward until the next or end, capped at five minutes. Exclude gaps. Return percent of observed time within 70–180 mg/dL.

Reference `59.09090909090909` · [`glucose-monitoring`](../../docs/api/lifestyle.md#glucose-monitoring) · field `time_percent.in_range`

- GPT-6.2 Sol ✓ `59.090909` → ✓ `59.090909`
- Claude Opus 5.5 ✓ `59.090909` → ✓ `59.090909`
- Gemini 4 Argon ✗ `77.777778` → ✓ `59.0909`

### Q59 · Time series

Caffeine log in UTC on 2026-05-04: 89 mg at 09:00, 56 mg at 15:30 and 18 mg at 17:45. Bedtime 23:30 UTC. How many mg in the preceding eight hours including the boundary?

Reference `74` · [`caffeine-timing`](../../docs/api/lifestyle.md#caffeine-timing) · field `within_window_mg`

- GPT-6.2 Sol ✓ `74` → ✓ `74`
- Claude Opus 5.5 ✓ `74.0` → ✓ `74.0`
- Gemini 4 Argon ✓ `74` → ✓ `74`

### Q60 · Time series

Fiber diary in g per consecutive day: [21, 16, 34, None, 19, 25, 18]. Ignore the missing day. Return the population standard deviation in g for observed days.

Reference `5.983774357005414` · [`dietary-intake-summary`](../../docs/api/lifestyle.md#dietary-intake-summary) · field `summary.fiber_g.sd`

- GPT-6.2 Sol ✓ `5.98377` → ✓ `5.983774357005414`
- Claude Opus 5.5 ✓ `5.98377` → ✓ `5.983774357`
- Gemini 4 Argon ✓ `5.983774357` → ✓ `5.98377435700541`
