---
name: biomathkit
description: Use BioMathKit to calculate or verify numeric results from health measurements, lab panels, food logs, growth records, and sleep or wearable data. Use when a user needs an equation, reference lookup, unit conversion, or reproducible tool result. Excludes diagnosis, treatment decisions, and food identification.
---

# BioMathKit

Use an actual BioMathKit 2.x calculation. Keep the calculator’s response separate from your explanation. Example outputs are synthetic and must never stand in for a live result.

## Before calculating

1. Identify the requested quantity, output unit, population and time period. Check the original readings and units against the tool schema. Accept clear units already supplied. Ask about ambiguous units, conflicting entries and missing required inputs together. Do not infer units from magnitude. See [Units and time](references/units.md).
2. Choose the calculator and, where applicable, the published equation or reference edition. Check its population, input conditions, domain and limitations. Respect an explicitly requested valid method. When multiple plausible choices would change the answer and the user’s goal does not resolve them, ask which to use or offer a labeled comparison. See [Calculator selection](references/calculator-selection.md).
3. Identify which missing values block the requested calculation and which allow a useful partial result. Do not turn blanks into zero, assume fasting, invent food composition or impute personal characteristics. See [Missing values](references/missing-values.md).

4. For laboratory reports, preserve inequalities, units, specimen and collection context. Check the `lab_panel` method’s issues and missing inputs before using prepared values. Use `lab_conversion` for individual results. Decline incompatible transformations.

## When to stop

Make at most one discovery search per requested result. If the result has `stop=true`, do not repeat the search or substitute a different equation. For `unsupported` or `specialist_disabled`, explain that the requested method is unavailable. For `ambiguous` or `missing_information`, ask for the method or the missing measurements. Never enable specialist access on behalf of the user. An incomplete diary, a missing upper limit or a null ratio cannot establish safety.

## Run the calculation

Use the user’s chosen, authorized interface. Prefer local execution for personal data. Send only required fields and relevant optional inputs. Use neutral item IDs. Do not send measurements to an external service without authorization.

- **MCP**. Inspect the current tool list. In grouped mode call the domain directly with `method` and `inputs`, for example `calculate_lipids` with `method="lipid_panel"`. When uncertain, use `find_calculator` with keywords and a separate age when known. Select a match by its purpose, age range and limitations. Use its `tool`, copy `selectors` as top-level arguments and supply the original measurements under `inputs`. In full mode the calculator ID with underscores is the tool name. In compact or search mode, check the enabled IDs in server instructions or the calculator field examples. When the ID is known, use it as the discovery query to inspect inputs. Keep unit suffixes on nutrient keys. Use the returned selectors for `calculate` or the direct tool. Never guess a method when multiple choices remain applicable. Read the structured result, checking for a tool error first.
- **CLI**. With BioMathKit installed, run `biomathkit list` and `biomathkit describe <calculator-id>`. Pass one JSON object of input fields to `biomathkit calculate <calculator-id> --stdin`. Keep personal data out of command arguments and shell history.
- **Python**. Use `from biomathkit import calculate` and `calculate(calculator_id, **inputs)`. Serialize the returned object directly with `json.dumps(response, indent=2, allow_nan=False)`.

If BioMathKit, a required dataset or a supported method is unavailable, state what is missing. Do not simulate a tool result. If validation fails, correct a mapping error from the supplied data or ask for clarification. Never change a measurement just to pass validation.

## Return a verifiable answer

- Display the full structured response directly in a JSON block when the interface allows it. Preserve numeric values, nulls, units, evidence, quality flags, notes and warnings. Prefer the client’s native result display or an exact JSON attachment for large responses. Honor explicit output constraints such as a single number by extracting only the requested field. If the client requests raw JSON, emit exactly the requested object without Markdown fences or commentary, including for unavailable results.
- Identify the calculator, selected equation or reference, `method_version`, result field and unit. Show result-specific warnings prominently. Explain missing inputs and estimates in plain language. Include notes only when useful. Never add empty warning or note headings to prose. Check general limitations when selecting the method. An empty warning list does not mean a measurement is safe or normal. Use the actual evidence IDs and dataset versions supplied. The package version and method revision are distinct.
- **Check the final answer against the returned field.** When available, call `verify_answer` (or use `calculate` with `calculator="verify-answer"` in search mode) with the original calculator ID, original inputs, result field path, proposed number, comparator, unit and any requested rounding. Resolve any mismatch against the structured result. If unit_checked is false, check the unit separately. Never replace a value with one from memory or a separate mental calculation. If rounding is requested, label the rounded display and preserve the original result. If a number looks surprising, check the inputs and method before rerunning. Explain any discrepancy.
- Explain what the quantity measures and what the inputs cannot establish. Do not diagnose, prescribe or recommend changes to medication. See [Interpretation limits](references/interpretation-limits.md).

## Worked examples

Read the relevant example for [an exact lipid divisor](examples/lipid-panel.md), [a partially reported meal](examples/nutrition.md) or [sleep spanning midnight](examples/sleep.md).
