"""Generate offline examples and the authenticated OpenAPI artifact."""

import json
from pathlib import Path
from pprint import pformat

from biomathkit import REGISTRY, __version__, calculate
from biomathkit.api import create_app
from biomathkit.calculators.energy import activity_levels
from biomathkit.config import Settings
from biomathkit.references import SOURCES
from examples.cases import CASES, MODES
from scripts.reference import conditions, generate

out = Path("docs")
spec = create_app(Settings({"BIOMATHKIT_API_KEYS": "x" * 64})).openapi()
(out / "openapi.json").write_text(json.dumps(spec, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


def scenario(slug, request):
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
    body = json.dumps(request, indent=2)
    examples = dict(
        json=body,
        python=f'from biomathkit import calculate\n\ninputs = {pformat(request, width=64)}\nprint(calculate("{slug}", **inputs))',
        curl=f"curl -fsS http://127.0.0.1:8000/v1/calculate/{slug} \\\n  -H 'Content-Type: application/json' \\\n  -d '{body}'",
    )
    response = calculate(slug, **request)
    if slug == "dietary-reference":
        # Never publish a reference table row as a generated example.
        response["result"]["values"] = {}
        label = "Example with nutrient values omitted"
    return dict(label=label, response=response, examples=examples)


methods = []
for slug, m in sorted(REGISTRY.items()):
    inputs = [CASES[slug][0], *[r for name, r in MODES if name == slug]]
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
        dict(methods=methods, sources=SOURCES, version=__version__, activity=activity_levels()),
        sort_keys=True,
        ensure_ascii=False,
        indent=2,
    )
    + ";\n"
)
generate(spec, methods, SOURCES)
