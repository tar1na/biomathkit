# BioMathKit 2.0.0rc1

This research preview includes 74 calculations and 89 HTTP operations. Code is licensed under AGPL-3.0-only. The methods have software tests, with independent numerical comparisons documented in the [verification report](https://tar1na.github.io/biomathkit/v2/verification.html). The release candidate has not undergone independent scientific review or clinical validation.

- Supply measured amounts directly to the new portion, recipe, nutrient exposure and food comparison methods.
- Score dietary patterns using HEI-2020, HEI-Toddlers-2020 and selected Nordic and WHO criteria.
- Summarize time-stamped sleep, glucose and caffeine data, weekly physical activity and daily nutrient records.
- Solve bounded diet and meal planning problems with the optional optimization extra.
- Use `/v2` for HTTP calculations. Read the source IDs and dataset checksums in `evidence` and the input coverage in `quality`.

[Published releases](https://github.com/tar1na/biomathkit/releases)

Install the preview with `python -m pip install "biomathkit==2.0.0rc1"`. See the [API documentation](https://tar1na.github.io/biomathkit/v2/api.html) for the updated request and response contracts. The stable release is [1.0.0](https://github.com/tar1na/biomathkit/releases/tag/v1.0.0).
