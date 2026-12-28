"""Generate GitHub-native endpoint documentation from the shipped contracts."""

import json
from pathlib import Path

from biomathkit import __version__
from biomathkit.http_contracts import ERRORS
from biomathkit.references import CDC_NOTICE

DOC = Path("docs")
RULES = {
    "pregnancy-dates": "Use as_of and either clinical_due_date alone or last_period with a confirmed regular cycle of 21–35 days. Use ISO dates. Other cycles need an established due date.",
    "acid-base-gaps": "Use gap_excess_mmol_l for the increase above the reference gap. delta_gap_mmol_l also subtracts the bicarbonate deficit. Supply both albumin values or omit both.",
    "supplement-schedule": "Align every array to the same calendar days. exclude_ids removes whole products from the scenario. Leave unknown amounts null.",
    "sleep-midpoints": "Supply offset-aware timestamps in chronological order and an IANA zone. The midpoint uses elapsed time across clock changes.",
    "nutrient-gaps": "Use the same nutrient IDs in keys and daily records. Incomplete series have no shortfall. An AI comparison cannot establish deficiency.",
    "home-blood-pressure": "Provide four to seven consecutive calendar days. Each morning and evening requires two seated readings at least one minute apart.",
    "body-fat": "For men provide abdomen_cm only, for women waist_cm and hip_cm only. The circumference sum must exceed neck_cm.",
    "waist-ratios": "Include hip_cm or height_cm, or both. For adults supply weight_kg to enable the BMI eligibility check.",
    "blood-pressure": "Systolic pressure must exceed diastolic. Supply sex and a height percentile column only for ages 1 through 12.",
    "bmi-for-age": "Choose who-2006 through day 1826, who-2007 after day 1826 through completed month 228, or cdc-2022 at 24 to under 240 months.",
    "weight-for-age": "The upper limit is the end of completed month 120.",
    "energy-requirement": "Before age three omit PAL and activity. From age three supply exactly one. From gestational week 14 include pre_pregnancy_bmi. Pregnancy and lactation are mutually exclusive and require the female reference from ages 14 through 50.",
    "dietary-reference": "For infants omit energy_kcal. Pregnancy and lactation use the female reference from ages 14 through 50. Nutrient types, daily units and exceptions are in the method notes.",
    "resting-energy": "Mifflin requires age 19 through 78. Specify the regression explicitly.",
    "target-heart-rate": "Supply intensity_percent or zones or both. Reserve needs resting_bpm below the maximum. Use increasing non-overlapping zone bounds.",
    "macronutrients": "The three percentages must sum to 100.",
    "lipid-panel": "TC must cover HDL. Omit equation to skip estimation. For LDL include triglycerides and the chosen equation. Invalid estimates are rejected.",
    "lipid-ratios": "Supply at least one of LDL, total cholesterol or triglycerides in addition to HDL.",
    "kdm": "Use a positive residual SD for each marker and at least one nonzero slope.",
    "metabolic-criteria": "Systolic pressure must exceed diastolic. Provide the appropriate waist threshold for the population.",
    "resting-energy-ffm": "Supply fat_free_mass_kg alone or weight_kg with body_fat_percent from the same assessment. Also supply age_years.",
    "efsa-water": "Select the life stage explicitly. Pregnancy and lactation use the female reference from ages 18 through 50. Use only in moderate conditions.",
    "framingham-heart-age": "Requires prior_cvd=false. HDL cannot exceed total cholesterol. Report the ten-year risk with the age or its bound.",
    "framingham-cvd": "Requires prior_cvd=false. HDL cannot exceed total cholesterol.",
    "ada-risk": "Use the official weight-chart points. Gestational diabetes must be false for the male questionnaire.",
    "findrisc": "If relatives in both groups have diabetes, use first_degree. Use the reference form for eligibility.",
    "quicki": "The sum of the two logarithms must be positive.",
}


def conditions(m):
    slug = m["id"]
    notes = []
    if "age_days" in m["requestSchema"]["properties"]:
        notes.append("Supply one age field or both ISO dates, never both forms.")
    if slug in ("height-for-age", "bmi-for-age", "weight-for-length-height"):
        notes.append("Before 24 months use length_cm alone. From 24 months use height_cm alone.")
    if slug in RULES:
        notes.append(RULES[slug])
    return " ".join(notes)


def write(page, lines):
    path = DOC / page
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def typename(s):
    if "$ref" in s:
        return s["$ref"].split("/")[-1]
    if "anyOf" in s:
        return " or ".join(typename(k) for k in s["anyOf"])
    if "const" in s:
        return f"`{json.dumps(s['const'])}`"
    if "enum" in s:
        return ", ".join(f"`{x}`" for x in s["enum"])
    if "prefixItems" in s:
        return "[" + ", ".join(typename(k) for k in s["prefixItems"]) + "]"
    if s.get("type") == "array":
        return "array of " + typename(s["items"])
    if s.get("type") == "object" and isinstance(s.get("additionalProperties"), dict):
        return "map of " + typename(s["additionalProperties"])
    return s.get("type", "JSON value")


def fields(schema, defs, prefix=""):
    for k, node in schema.get("properties", {}).items():
        label = prefix + k
        desc = node["description"]
        bounds = []
        for key, sign in [
            ("minimum", "≥"),
            ("maximum", "≤"),
            ("exclusiveMinimum", ">"),
            ("exclusiveMaximum", "<"),
            ("minItems", "min items"),
            ("maxItems", "max items"),
            ("pattern", "pattern"),
        ]:
            for branch in [node, *node.get("anyOf", []), node.get("items", {})]:
                if key in branch:
                    bounds.append(
                        ("each " if branch is node.get("items") else "") + f"{sign} `{branch[key]}`"
                    )
        required = "Yes" if k in schema.get("required", []) else "No"
        if "default" in node:
            bounds.append("default `" + json.dumps(node["default"]) + "`")
        if bounds:
            desc += " " + ", ".join(bounds)
        yield f"| `{label}` | {typename(node)} | {required} | {desc.replace('|', '&#124;')} |"
        sub = node.get("items", node.get("additionalProperties", node))
        if not isinstance(sub, dict):
            continue
        if "$ref" in sub:
            inner = defs[sub["$ref"].split("/")[-1]]
            if "properties" in inner:
                yield from fields(
                    inner,
                    defs,
                    label
                    + ("[]." if "items" in node else "{}." if "additionalProperties" in node else "."),
                )


def table(schema):
    return [
        "| Field | Type or choices | Required | Meaning and constraints |",
        "|---|---|---|---|",
        *fields(schema, schema.get("$defs", {})),
    ]


def fence(lang, body):
    return f"```{lang}\n{body}\n```"


def result(obj):
    return fence("json", json.dumps(obj, indent=2, ensure_ascii=False))


def endpoint(m):
    slug = m["id"]
    limit = f"{m['min_years']:g} ≤ age < {m['max_years_exclusive']:g} years"
    if m["category"] == "growth":
        limit = {
            "bmi-for-age": "Birth to under 20 years, depending on reference",
            "height-for-age": "Birth through completed month 228",
            "weight-for-age": "Birth through completed month 120",
        }.get(slug, "Birth through day 1826")
    if "age_years" not in m["requestSchema"]["properties"]:
        limit = "No age parameter"
    lines = [
        f"## {slug}",
        " ",
        f"`POST /v2/calculate/{slug}` · [Authentication](../api.md#authentication) · [Errors](../api.md#errors)",
        "",
        f"**{m['method']}** · Revision {m['method_version']} · {limit}",
        "",
        "**Calculation**",
        "",
        "Evidence type `" + m["evidence_type"] + "`",
        "",
        m["formula"],
        "",
        m["limitations"],
        "",
        conditions(m),
        "",
        "Sources include " + ", ".join(f"[{x}](../references.md#{x})" for x in m["references"]) + ".",
        "",
        "### Inputs",
        "",
        *table(m["requestSchema"]),
        "",
        "### Response",
        "",
        *table(m["responseSchema"]),
        "",
    ]
    charts = {
        "lipid-panel": (
            "ldl",
            "The three LDL estimates span 150.00 to 163.85 mg/dL for the same synthetic fasting panel.",
        ),
        "meal-nutrients": (
            "meal",
            "A blank fiber field gives an unknown total. Zero gives 6 g and 2 g gives 8 g.",
        ),
        "sleep-variability": (
            "sleep",
            "For 23:50 and 00:10 the circular standard deviation is about 10 minutes.",
        ),
    }
    if slug in charts:
        name, description = charts[slug]
        lines.extend(
            [
                "### Worked comparison",
                "",
                f"![{description}](../brand/example-{name}.svg)",
                "",
                "[Open the notebook](../../examples/biomathkit-tour.ipynb)",
                "",
            ]
        )
    for case in m["scenarios"]:
        lines.extend(
            [
                "### " + case["label"],
                "",
                fence("sh", case["examples"]["curl"]),
                "",
                fence("python", case["examples"]["python"]),
                "",
                result(case["response"]),
                "",
            ]
        )
    return [s.rstrip() for s in lines]


def link(m):
    return f"[{m['id']}](api/{m['category']}.md#{m['id']})"


def generate(spec, methods, sources):
    version = f"Generated for BioMathKit {__version__} from the registered methods and [OpenAPI](openapi.json)."
    standard = [m for m in methods if m["category"] != "specialist"]
    note = "The ten [specialist calculations](api/specialist.md) require explicit opt-in. The default OpenAPI schema and offline explorer cover the standard catalog."
    index = [
        "# Calculator index",
        "",
        version,
        "",
        note,
        "",
        "[HTTP guide](api.md) · [Scientific conventions](methods.md) · [Bibliography](references.md)",
        "",
    ]
    for category in sorted({m["category"] for m in methods}):
        group = [m for m in methods if m["category"] == category]
        index.extend(
            [f"## {category.title()}", "", "| Calculator | Method | Population |", "|---|---|---|"]
        )
        lines = [
            f"# {category.title()} calculations",
            "",
            f"BioMathKit {__version__} · [All calculators](../calculators.md) · [HTTP guide](../api.md) · [Method notes](../methods.md)",
            "",
            "Use these synthetic examples with a local server. On a shared service add a client bearer key. Python calls run locally. A 422 response means the input failed validation or a mathematical constraint.",
            "",
            " · ".join(f"[{m['id']}](#{m['id']})" for m in group),
            "",
        ]
        if category == "specialist":
            lines.extend(
                [
                    "Enable these ten adult methods on a separate server with `BIOMATHKIT_ENABLE_SPECIALIST=true` before using the HTTP examples. Use `biomathkit mcp --include-specialist` for stdio. Check each method’s eligibility and units. These calculations cannot determine treatment, drug doses or emergency care.",
                    "",
                ]
            )
        if category == "growth":
            lines.extend([CDC_NOTICE, ""])
        for m in group:
            index.append(f"| {link(m)} | {m['method']} | {m['population']} |")
            lines += endpoint(m)
        index.append("")
        write("api/" + category + ".md", lines)
    write("calculators.md", index)
    refs = [
        "# References",
        "",
        version,
        "",
        CDC_NOTICE,
        "",
        "Reference IDs match the identifiers returned in the response envelope. See [dataset provenance](../THIRD_PARTY.md) for the numerical files.",
        "",
    ]
    for k, v in sorted(sources.items()):
        related = [link(m) for m in methods if k in m["references"]]
        if related:
            refs.extend(
                [
                    "## " + k,
                    "",
                    f"[Source record]({v})" if v.startswith("http") else v,
                    "",
                    "Used by " + ", ".join(related) + ".",
                    "",
                ]
            )
    write("references.md", refs)
    methods = standard
    api = [
        "# HTTP API reference",
        "",
        version,
        "",
        f"The service has {len(spec['paths'])} HTTP operations, including {len(methods)} typed calculator endpoints. Start with the [calculator index](calculators.md), [usage guide](usage.md) or [MCP guide](mcp.md).",
        "",
        note,
        "",
        "## Authentication",
        "",
        "Local Compose listens at `http://127.0.0.1:8000`. Shared services require HTTPS and `Authorization: Bearer <key>` on every calculation and batch. Metrics require a separate operator key. The downloadable schema describes the authenticated profile. The server generates its own security requirements for the active configuration.",
        "",
        "Send JSON using POST. Never place keys or measurements in URLs. Use the same base path when deploying under a reverse proxy. See [operations](operations.md) for origins, key rotation and rate limits.",
        "",
        "## Errors",
        "",
        "An application failure returns an error code with an optional request ID. The service omits submitted values. The host validator and reverse proxy may return plain text.",
        "",
        result({"error": {"code": "invalid_inputs"}}),
        "",
        "| Status | Meaning |",
        "|---|---|",
        *[f"| {code} | {meaning} |" for code, meaning in ERRORS.items()],
        "",
        "Responses through the application gate carry `X-Request-ID` and `Cache-Control: no-store`. Missing credentials return a bearer challenge. Respect `Retry-After` on HTTP 429.",
        "",
        "## Discovery and operations",
        "",
        "Interactive endpoints include [Swagger UI](http://127.0.0.1:8000/docs), [ReDoc](http://127.0.0.1:8000/redoc) and [the running schema](http://127.0.0.1:8000/openapi.json). The optional MCP mount has its [own protocol](mcp.md).",
        "",
    ]
    for path, entries in spec["paths"].items():
        if path.startswith("/v2/calculate/"):
            continue
        for verb, op in entries.items():
            auth = (
                "Operator key"
                if path == "/metrics"
                else "Shared client key"
                if op.get("security")
                else "Public"
            )
            api.extend([f"### {verb.upper()} `{path}`", "", auth + ". " + op["description"], ""])
            for param in op.get("parameters", []):
                api.append(
                    f"- `{param['name']}` ({param['in']}, {typename(param['schema'])}) {param['description']}"
                )
            if op.get("parameters"):
                api.append("")
            content = op["responses"]["200"]["content"]
            media = next(iter(content))
            schema = content[media]["schema"]
            api.extend([f"HTTP 200 · `{media}` · {typename(schema)}", ""])
            model = schema.get("items", schema.get("additionalProperties", schema))
            if isinstance(model, dict) and "$ref" in model:
                d = spec["components"]["schemas"]
                api.extend(
                    [
                        "| Field | Type or choices | Required | Meaning and constraints |",
                        "|---|---|---|---|",
                        *fields(d[typename(model)], d),
                        "",
                    ]
                )
            if path == "/v2/batch":
                api.extend(
                    [
                        "Use 1 to 100 items by default, each with a string `calculator` ID and its `inputs` object. A bad item produces `invalid_inputs` or `unknown_calculator`. Bad envelopes return HTTP 422.",
                        "",
                        result(
                            [
                                {
                                    "calculator": "bmi",
                                    "inputs": {"age_years": 35, "height_cm": 175, "weight_kg": 70},
                                },
                                {"calculator": "qtc", "inputs": {}},
                            ]
                        ),
                        "",
                        "See [batch examples](usage.md#batch-requests) for the individual response formats.",
                        "",
                    ]
                )
    api.extend(
        [
            "## Calculations",
            "",
            "Each link includes input and output types, measurement units, defaults, population, constraints, citations, Python and curl code and the computed JSON response.",
            "",
            "| Operation | Reference |",
            "|---|---|",
        ]
    )
    api.extend(f"| `POST /v2/calculate/{m['id']}` | {link(m)} |" for m in methods)
    write("api.md", api)
