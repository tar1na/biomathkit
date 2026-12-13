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

## Laboratory observations in 2.5

Use `lab-conversion` for one observation and `lab-panel` for a draw. Supply the original analyte, unit, value and comparator. Preserve the printed number as a string in `reported` when precision matters. For a result such as <0.5 mg/L, submit a value of 0.5 and comparator `<`. For an unavailable result use null and the comparator `missing` or `not_detected`. Never insert a bound as an exact measurement.

For a specific equation, set the panel target to `lipid-panel`, `phenoage`, `homa1`, `quicki` or `estimated-average-glucose`. Confirm a shared draw, sample type and any fasting requirements. Check each observation for an issue, inspect the panel issues and quality, then pass only a non-null `prepared` object to the target method. A missing unit, unconfirmed fasting, incompatible specimen or inconsistent values require clarification. Never manufacture a sample ID to make a panel pass.

Do not convert Lp(a) mass to particle concentration with a universal factor. Keep total and free hormones separate. Distinguish blood urea nitrogen from urea mass. Use the reporting laboratory's own reference intervals. Use `fhir-observation` only with a de-identified supported subset and a trusted source mapping.

### Check a reported bound

Suppose an agent is about to write “CRP was 0.05 mg/dL” from a synthetic report of “<0.5 mg/L”. This MCP request checks the proposed wording.

```json
{
  "name": "verify_answer",
  "arguments": {
    "inputs": {
      "calculator": "lab-conversion",
      "inputs": {
        "analyte": "crp",
        "value": 0.5,
        "unit": "mg/L",
        "comparator": "<",
        "target": "mg/dL"
      },
      "field": "observation.value",
      "reported_value": 0.05,
      "reported_unit": "mg/dL",
      "reported_comparator": "="
    }
  }
}
```

The check returns `comparator_mismatch`. The converted result is **<0.05 mg/dL**. Preserve that inequality and repeat verification with the corrected comparator. If the task requires an exact number, explain that the source provides only a bound.

### Check the reason for a panel issue

A panel with total cholesterol 192 mg/dL, HDL 50 mg/dL and non-HDL 142 mg/dL balances arithmetically. If the source identifies all three measurements as sample A, preserve that ID on every row. Omitting it can produce `unconfirmed_draw`. An issue count alone cannot identify an arithmetic error. Inspect `issues` and compare every submitted input with the source. When the collection context is unknown, ask for it before combining samples. If the source already establishes the context, restore it and rerun the calculation.

When verification returns a mismatch, check `resolved_field`, `original_quality` and the underlying calculation's warnings. A successful replay can still reflect a missing source field or a changed unit. Never revise an answer solely to match a count of unrelated warnings.
