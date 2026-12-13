# Units and time

Read the input schema, the quantity being measured and the original source labels together. State confirmed units in the explanation. If a label is missing, ask for it before converting or calculating.

| Input | Check |
|---|---|
| Laboratory values | Verify the analyte, unit and sample context for each reading. A single panel can mix units. Keep observations from different draws separate. |
| Height, length and weight | Distinguish height in cm from height in m. Confirm whether the method needs measured, reference or pre-pregnancy weight. Do not substitute one for another. |
| Food | Distinguish edible grams, purchased grams, servings and per-100-g values. Confirm whether nutrient quantities refer to the eaten amount or to a reference portion. Match cooked and raw weights to the correct nutrient basis. |
| Nutrients | Read suffixes such as `_mg`, `_ug`, `_g`, `_kcal` and daily or per-serving denominators. Use `biomathkit nutrients` to check recognized nutrient keys. |
| Time series | Verify dates, units, sampling interval and zone. Preserve offsets. For local clock statistics use the named time zone requested by the schema. Ask about repeated or skipped local times at daylight-saving transitions. |

## Conversion

For cholesterol, triglycerides or glucose in mg/dL or mmol/L, inspect `concentration` and supply its `analyte`, `unit` and `value`. Select the cholesterol conversion for total cholesterol and HDL. Triglycerides have their own conversion. Keep the original value alongside the converted value and pass the unrounded conversion into the next calculation. Do not use a generic factor across analytes.

If the user says “my cholesterol is 5.2,” first ask which cholesterol measurement and which unit the report lists. If the task is LDL estimation, ask for the other measurements needed by the selected equation in the same turn.
