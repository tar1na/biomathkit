"""Generate offline examples and the authenticated OpenAPI artifact."""

import json
from pathlib import Path
from pprint import pformat

from biomathkit import NUTRIENTS, REGISTRY, __version__, calculate, catalog
from biomathkit.api import create_app
from biomathkit.calculators.energy import activity_levels
from biomathkit.config import Settings
from biomathkit.core import dataset_info, table
from biomathkit.lab_units import LABS
from biomathkit.references import SOURCES
from examples.cases import CASES, MODES, SPECIALIST_CASES
from scripts.charts import generate_charts
from scripts.reference import conditions, generate

out = Path("docs")
spec = create_app(Settings({"BIOMATHKIT_API_KEYS": "x" * 64})).openapi()
(out / "openapi.json").write_text(json.dumps(spec, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


all_methods = catalog(include_specialist=True)
all_cases = CASES | SPECIALIST_CASES


def scenario(slug, request):
    opt = "include_specialist=True, " if slug in SPECIALIST_CASES else ""
    label = {
        "waist-ratios": "Adult with weight" if "weight_kg" in request else "Adolescent",
        "target-heart-rate": "Measured maximum"
        if "measured_max_bpm" in request
        else "Predicted maximum and reserve",
        "energy-requirement": "Adolescent with PAL" if "pal" in request else "Newborn",
        "lipid-panel": {
            "martin-hopkins": "Martin–Hopkins",
            "sampson": "Sampson–NIH",
            "friedewald": "Friedewald",
            None: "Non-HDL only",
        }.get(request.get("equation")),
    }.get(slug, "Example")
    if slug == "meal-nutrients":
        label = {None: "Fiber unknown", 0: "Fiber reported as zero", 2: "Fiber reported as 2 g"}[
            request["items"][1]["nutrients"].get("fiber_g")
        ]
    body = json.dumps(request, indent=2)
    examples = dict(
        json=body,
        python=f'from biomathkit import calculate\n\ninputs = {pformat(request, width=64)}\nprint(calculate("{slug}", {opt}**inputs))',
        curl=f"curl -fsS http://127.0.0.1:8000/v2/calculate/{slug} \\\n  -H 'Content-Type: application/json' \\\n  -d '{body}'",
    )
    response = calculate(slug, include_specialist=slug in SPECIALIST_CASES, **request)
    if slug == "dietary-reference":
        # Never publish a reference table row as a generated example.
        response["result"]["values"] = {}
        label = "Example with nutrient values omitted"
    return dict(label=label, response=response, examples=examples)


methods = []
for slug, m in sorted(all_methods.items()):
    inputs = [all_cases[slug][0], *[r for name, r in MODES if name == slug]]
    methods.append(
        dict(
            **m.info(),
            requestSchema=m.request.model_json_schema(),
            responseSchema=m.response.model_json_schema(),
            scenarios=[scenario(slug, r) for r in inputs],
        )
    )
for method in methods:
    method["conditions"] = conditions(method)
(out / "catalog.js").write_text(
    "const catalog = "
    + json.dumps(
        dict(
            methods=[m for m in methods if m["id"] in REGISTRY],
            sources=SOURCES,
            version=__version__,
            activity=activity_levels(),
            optional=[k for k, v in dataset_info().items() if not v["bundled"]],
        ),
        sort_keys=True,
        ensure_ascii=False,
        indent=2,
    )
    + ";\n"
)
generate(spec, methods, SOURCES)

evidence = {}
for slug, specification in sorted(all_methods.items()):
    _, field, expected, tolerance = all_cases[slug]
    evidence[slug] = dict(
        **specification.info(),
        sources={name: SOURCES[name] for name in specification.references},
        fixture=dict(field=field, expected=expected, absolute_tolerance=tolerance),
        verification="synthetic_example",
    )
(out / "evidence.json").write_text(
    json.dumps(
        dict(
            package_version=__version__,
            methods={k: v for k, v in evidence.items() if k in REGISTRY},
            specialist_methods={k: v for k, v in evidence.items() if k in SPECIALIST_CASES},
            datasets={
                k: {field: v for field, v in row.items() if field != "available"}
                for k, row in dataset_info().items()
            },
        ),
        sort_keys=True,
        ensure_ascii=False,
        indent=2,
    )
    + "\n"
)
(out / "nutrients.md").write_text(
    "\n".join(
        [
            "# Nutrient identifiers",
            "",
            "Use these keys in composition maps. A missing entry is unknown. Use explicit zeros for measured zeros. Equivalent forms and their components overlap and must never be added together. See the [food input guide](audit.md).",
            "",
            "| ID | Unit |",
            "|---|---|",
            *[f"| `{k}` | {v} |" for k, v in sorted(NUTRIENTS.items())],
            "",
        ]
    )
)
(out / "retention.md").write_text(
    "\n".join(
        [
            "# USDA cooking retention codes",
            "",
            "These are preparation-specific factors from [USDA Release 6](../THIRD_PARTY.md). Use a four-digit string in `retention_code` for raw inputs. If a nutrient has no factor its retained amount is unknown. Use `retention` for caller-supplied fractions instead. See [recipe calculations](api/food.md#recipe-nutrients).",
            "",
            "| Code | Preparation | Factors available |",
            "|---|---|---:|",
            *[f"| `{k}` | {v['label']} | {len(v['factors'])} |" for k, v in table("retention").items()],
            "",
        ]
    )
)

generate_charts(methods)

# Keep the human guide and machine-readable discovery aligned.
guide = out / "laboratory.md"
body = guide.read_text().split("<!-- laboratory units -->")[0].rstrip()
lines = [
    "<!-- laboratory units -->",
    "| ID | Specimen | Conventional | SI | Conversion | Source |",
    "|---|---|---|---|---|---|",
]
for name, rule in sorted(LABS.items()):
    conversion = rule.note if name == "hba1c" else f"× {rule.factor:.10g} {rule.note}".strip()
    lines.append(
        f"| `{name}` | {rule.specimen} | {rule.conventional} | {rule.si} | {conversion} | [{rule.source}](references.md#{rule.source}) |"
    )
guide.write_text(body + "\n\n" + "\n".join(lines) + "\n")
