# Calculator selection

Check the installed calculator with `biomathkit describe <id>`. Read the method, formula, references, limitations and input schema, including any conditional requirements. A field marked optional in the schema can still be necessary for a particular output.

| User’s question | Starting point | Decision that matters |
|---|---|---|
| Reproduce an LDL estimate or divisor | `lipid-panel` | Confirm the reported equation, fasting context and units. For the standard Martin–Hopkins divisor, select `martin-hopkins` and read `result.martin_factor`. An LDL estimate and a divisor are different outputs. |
| Compare LDL equations | `lipid-panel` | Use the same sample for each eligible equation. Label Friedewald, Sampson and standard Martin–Hopkins separately. If a requested variant is unavailable, disclose that. |
| Adult BMI or child growth | `bmi`, `bmi-for-age`, `height-for-age`, `weight-for-length-height` | BioMathKit’s adult BMI categories start at 20. For younger people confirm the growth reference, age precision, measurement type and reference-specific sex field. Identify the requested percentile or z-score. |
| Energy needs | `resting-energy`, `energy-requirement` | Adult resting expenditure and the 2023 DRI daily energy estimate answer different questions. Confirm age, activity and life stage as required by the method. |
| Dietary targets | `dietary-reference`, `protein-requirement` | Confirm the reference system, life stage and weight basis. Check availability of reference tables before promising a lookup. |
| Food, meal or recipe | `food-portion`, `meal-nutrients`, `recipe-nutrients` | Use supplied nutrient composition. For a recipe confirm yields, portions and any retention assumptions before applying them. |
| Sleep timing | `sleep-variability` | Use chronological main sleep intervals, dates and time zone. Clock variability wraps at midnight. |
| Sleep Regularity Index | `sleep-regularity-index` | Requires an equally spaced sleep/wake state series. Bedtimes alone cannot establish the index. |

For a different task, search the installed catalog by population or consult the [method catalog](https://tar1na.github.io/biomathkit/calculators.html). Check the revision that actually ran. Use its evidence IDs to locate [source publications](https://tar1na.github.io/biomathkit/references.html). Describe an arithmetic sum as arithmetic even if an equation was used in a prior step.

## Laboratory and longitudinal methods

For kidney estimates, confirm assay, specimen and age. Use `egfr` for the adult CKD-EPI 2021 equation or `egfr-u25` for the appropriate CKiD population. Explain the overlap at ages 18 through 25. Never substitute serum creatinine for urine creatinine in `urine-acr`.

Use `measurement-trend` only after confirming measurements are comparable. Use `reference-change` only with documented analytical and within-person variation coefficients and appropriate distribution assumptions. Use `mineral-equivalents` only when the exact compound, hydration state and elemental or compound basis are known. Check method warnings and never infer treatment from a score.
