# Scientific verification for 2.0.2

This version includes 74 methods. Each has a documented numerical rule, a synthetic example with an expected result and a set of references in the [evidence registry](evidence.json). Automated comparisons cover the populations and outputs described below. The [release record](../release-review.json) documents the owner’s decision to publish 2.0.2 without independent scientific review. These software tests do not establish clinical validity.

## Comparisons

| Check | Input and criterion | Observed |
|---|---|---|
| Portions | [USDA FNDDS 2021–23](https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fndds/2021_2023_At_A_Glance.pdf), positive portion weights matched to published energy per 100 g, independent decimal calculation | 22,043 pairs, maximum difference below 0.000000001 kcal |
| Meal sums | [Nutrition5k](https://github.com/google-research-datasets/Nutrition5k), 709 RGB test dishes, supplied ingredient amounts versus dish totals | Maximum errors below 0.000571 kcal and 0.000022 g per macronutrient |
| HEI-2020 | 41 synthetic profiles, decimal scoring using numeric knots extracted from the [NCI macro](https://epi.grants.cancer.gov/hei/sas-code.html) | Maximum total difference below 0.000000001 points |
| Toddler HEI | [NCI scoring standards](https://epi.grants.cancer.gov/hei/hei-2020-table1.html), component boundaries and reference examples | 13 component tests and age eligibility |
| Sleep regularity | [Public sleepreg example](https://github.com/dpwindred/sleepreg), 10-second epochs with noon blocks exceeding six hours missing masked before comparison | 40,350 matching pairs out of 42,378. Raw score 90.4289961773 |
| Growth | Published CDC coefficients and percentiles plus WHO AnthroPlus comparisons | See [method notes](methods.md#verification-record) |
| Diet and meal solvers | [Enumeration tests](../tests/test_optimizer.py) and recalculation from returned quantities | Feasible, infeasible and capped-appearance examples |

The food comparisons check arithmetic with supplied nutrient data. They cannot establish food identity or validate an estimated serving size. Of the 709 dishes, 33 had a mass discrepancy exceeding 1 g. Nutrient checks used the supplied absolute amounts. The USDA portion comparison requires a published nutrient match and a positive weight. No composition was substituted.

The HEI comparison reads scoring constants from a hash-pinned file. It uses separate arithmetic and does not execute SAS. The sleep fixture has about 4.9 valid pair-days. The raw comparison deliberately reports duration and applies no five-day eligibility cutoff.

## Reproduce

From the checkout run the following command. The first run downloads public validation inputs into temporary storage. Each file must match its recorded SHA-256 digest.

```sh
uv run --locked --all-extras --with openpyxl python -m scripts.verify_food
```

For offline checks pass `--inputs DIRECTORY` with the exact files listed in [the verification script](../scripts/verify_food.py). See [source comparisons](../THIRD_PARTY.md#reproduce-the-comparisons) for the growth, energy and cardiovascular checks. The production library performs no downloads.

The [tests](../tests) check units, method applicability, missing data, clock transitions and transport equivalence. Numeric test tolerances are distinct from measurement uncertainty.
