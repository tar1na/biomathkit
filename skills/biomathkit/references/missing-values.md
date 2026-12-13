# Missing values and partial results

- **Required for the requested value**. Ask for the missing measurement, unit, reference edition or time boundary. Explain briefly why it matters. For example, protein per 1,000 kcal needs both protein and energy for the same amount of food.
- **Partial result supported**. Preserve supplied fields and leave unknown optional inputs absent when the schema permits omission. Use explicit null only where accepted. A reported zero is data. A blank is unknown.
- **Unavailable dataset**. Check `biomathkit verify` for installed reference files. Ask for the appropriate reference installation or offer an applicable alternative for the user to select. Never silently change the reference population.
- **Missing time samples**. Preserve gaps. For the sleep regularity state string, use `?` for a missing epoch, `0` for wake and `1` for sleep. Do not collapse the timeline.

Read `quality.complete`, `quality.missing_inputs`, `quality.estimated_inputs` and the requested result field independently. A successful call can still return null for that field.

For a meal, `result.amounts` holds totals, `result.known` holds reported contributions and `result.coverage` describes reported weight coverage. If a total is null, name the known subtotal and its coverage separately. Never extrapolate it into a full total or describe coverage as confidence.

A validation error, a missing dataset and a computed null have different meanings. Preserve which one occurred. For a batch, check each entry before combining results.
