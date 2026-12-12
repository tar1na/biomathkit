# BioMathKit 1.0.0

First stable software release by Teemu Arina. Run 43 calculations from Python, the command line, HTTP or MCP. Each result identifies its method and sources. The API includes separate child and adolescent calculations, API keys, origin controls, reverse proxy support and optional shared rate limits.

**For research and education.** This software has automated reference comparisons and has not undergone independent scientific review or clinical validation.

- [Read the documentation](https://tar1na.github.io/biomathkit/) and [install the Python package](https://pypi.org/project/biomathkit/).
- The CDC extended BMI reference is bundled. [Optional reference files](https://tar1na.github.io/biomathkit/methods.html#optional-reference-files) enable WHO growth, blood pressure below age 13 and dietary reference values.
- ADA and FINDRISC scoring use structured inputs. See the [method notes](https://tar1na.github.io/biomathkit/methods.html#diabetes-screening-scores) for the applicable editions.
- This release breaks compatibility with Health Calculator. See the [migration guide](https://tar1na.github.io/biomathkit/audit.html).

# BioMathKit 1.0.0rc6

All 43 calculators are available. Restored structured scoring for ADA and FINDRISC with verified family-history categories and links to the official instruments. ADA now takes `parent_or_sibling_history`. FINDRISC uses `extended` in place of `second_degree` to include first cousins. No questionnaires or weight chart ship with the package.

# BioMathKit 1.0.0rc5

Research candidate with 41 calculations. The CDC reference ships with the package. WHO growth, pediatric blood pressure below age 13 and dietary reference values require [local data](docs/methods.md#optional-reference-files). The server exposes availability at `/v1/datasets` and returns `dataset_unavailable` for missing files. The ADA and FINDRISC scoring endpoints have been removed from the distribution.

# BioMathKit 1.0.0rc4

- Reserved distinct private addresses for the API and Caddy to fix HTTPS startup on a fresh Docker network.
- Added reproducible comparisons against CDC percentiles, Health Canada energy equations and Framingham examples.
- Recorded original code ownership and documented the remaining data and instrument reviews. This candidate stays private.

# BioMathKit 1.0.0rc3

Local release review. Added the Crescent identity, GitHub reference, Pages build, package metadata and native release checks. The HTTP schema documents response types, measurement fields, access and failures. Scientific method revisions are unchanged.

# BioMathKit 1.0.0rc2

Local candidate for review. The previous 41 calculations remain available. The two new IDs are `lipid-panel` and `tdee`.

- Added explicit Sampson–NIH, Martin–Hopkins and Friedewald selection. A two-input panel returns non-HDL independently.
- Added population-aware NICE central adiposity classifications and explicit reasons for missing categories.
- Added adult TDEE from BMR and PAL, numeric DRI activity selection and a public activity-level catalog.
- Added age-specific gram ranges and WHO fat thresholds to dietary references.
- Added measured maximum heart rate, percent-of-maximum mode and multiple caller-defined ranges. RC1 clients using a single intensity retain their target.
- Updated the method versions of expanded contracts to 1.1.0. Strict clients should regenerate types from the new OpenAPI document.

# BioMathKit 1.0.0rc1

First release candidate under the BioMathKit name. The API, Python package, command names and MCP tools break compatibility with Health Calculator.

- Rebuilt 41 typed calculations and unified validation and scientific references across transports.
- Added WHO and CDC growth data, age-specific blood pressure, energy equations and dietary reference tables.
- Removed unsupported scores, duplicate methods, implicit unit guessing and intermediate rounding.
- Added authenticated deployment profiles, a static method explorer and release automation.

See the [migration register](docs/audit.md) and [deployment guide](deploy/README.md). This candidate still requires independent scientific and data rights review before public distribution.
