"""MCP adapter. All modes validate and execute through the same calculation registry."""

from collections.abc import Callable
from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.exceptions import ValidationError as ArgumentError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.base import ToolResult
from mcp_types import CallToolRequestParams, ToolAnnotations
from pydantic import Field, ValidationError, WithJsonSchema

from .calculators.optimization import SolverUnavailable
from .core import Contract, Data, DatasetUnavailable
from .mcp_catalog import (
    GROUPS,
    HINTS,
    PANEL_CHOICES,
    ROUTES,
    SPECIALIST_GROUPS,
    Group,
    Mode,
    compact_index,
    describe,
    discover,
    explicit_age,
    method_name,
    signature,
    tool_name,
)
from .registry import POPULATIONS, REGISTRY, Method, catalog

_INSTRUCTIONS = (
    "Use BioMathKit for health calculations. Confirm units, age and missing inputs before calling. "
    "Complete inputs do not establish clinical validity. Local calculations can read installed reference files. "
    "Never infer a measurement from its magnitude. Keep the calculator ID, original inputs, "
    "method version, result, quality, evidence and warnings. Do not diagnose or prescribe. "
    "Show any warnings prominently. Skip empty warnings and notes sections in prose. "
    "Include notes only when relevant. Method limitations are available via discovery. "
    "An empty warning list does not imply clinical safety. "
)
_METHODS = (
    "Use only the fields listed for your method. "
    "A question mark marks optional fields. Use find_calculator for exact constraints."
)
_LOCAL = "Read-only local stdio. No record changes, network calls, API key or request quota."
_GUIDANCE = (
    "Invalid inputs return an error. Check quality for gaps and estimates, "
    "warnings for issues, notes for context and evidence for sources."
)
_INPUT_HELP = {
    (
        "convert_lab_units",
        "target",
    ): "Destination unit or si or conventional for lab_conversion. Omit for concentration.",
    (
        "convert_lab_units",
        "comparator",
    ): "Use = for an exact value. Keep the reported bound or use missing or not_detected with null.",
    (
        "analyze_lab_panel",
        "target",
    ): "Choose a unit convention or supported calculator ID. The panel prepares inputs without making a diagnosis.",
    (
        "calculate_blood_markers",
        "population",
    ): "Use the documented liver disease population. APRI supports chronic_hcv only.",
    (
        "calculate_energy",
        "equation",
    ): "Resting regression: mifflin (ages 19–78) or roza (revised Harris–Benedict).",
    (
        "calculate_energy",
        "pal",
    ): "Physical activity level. FAO for tdee, DRI for energy_requirement. The bands differ.",
    (
        "calculate_lipids",
        "equation",
    ): "For lipid_panel select an LDL equation or omit for non-HDL. The shortcut methods already select their equation.",
    (
        "calculate_child_growth",
        "reference",
    ): "BMI chart only. Confirm the WHO or CDC series and its age range.",
    (
        "optimize_diet",
        "objective",
    ): "minimum_cost by default. minimum_change minimizes absolute changes from current_g. Both include penalties.",
    (
        "convert_lab_units",
        "analyte",
    ): "Canonical lab ID, e.g. glucose or vitamin_d_25oh. For concentration use glucose, cholesterol or triglycerides.",
    (
        "calculate_kidney_function",
        "creatinine_mg_dl",
    ): "Serum creatinine for eGFR, spot urine creatinine for urine_acr. Both use mg/dL.",
    (
        "calculate_body_composition",
        "height_cm",
    ): "Standing height in cm. reference_weight requires at least 152.4 cm.",
    (
        "calculate_energy",
        "height_cm",
    ): "Height in cm. For energy_requirement before age two use recumbent length.",
    (
        "calculate_nutrition",
        "stage",
    ): "Life stage for the selected reference. Lactation suffixes in protein_requirement refer to months.",
    (
        "calculate_cardiovascular",
        "sex",
    ): "Sex for the selected reference. For blood_pressure supply at ages 1–12 only.",
    (
        "calculate_biomarker_trends",
        "analyte",
    ): "One quantity measured consistently across all observations.",
}


def _register(
    server: FastMCP,
    fn: Callable[..., Any],
    description: str,
    *,
    name: str | None = None,
    calculation: bool = True,
) -> None:
    """Apply the same MCP behavior hints to every layout, including lookup tools."""
    behavior = _LOCAL + " " + _GUIDANCE if calculation else _LOCAL
    server.tool(
        fn,
        name=name or fn.__name__,
        description=description + "\n\n" + behavior,
        annotations=ToolAnnotations(
            read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False
        ),
    )


class _SafeArguments(Middleware):
    """Do not return SDK validation messages that include raw caller measurements."""

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        try:
            return await call_next(context)
        except (ArgumentError, ValidationError):
            raise ToolError(
                "Invalid tool arguments. Check the listed schema, required fields and units."
            ) from None


def _execute(spec: Method, inputs: Data) -> Data:
    if "method" in inputs and "method" not in spec.request.model_fields:
        raise ToolError("Remove method from inputs. Only the domain tool takes a top-level method.")
    if inputs.keys() - spec.request.model_fields.keys():
        raise ToolError(f"Remove fields not listed in {signature(spec)}. Never invent missing inputs.")
    try:
        return spec.evaluate(spec.request.model_validate(inputs))
    except ValidationError as exc:
        # Never echo measurements or untrusted keys from validation errors.
        fields = sorted(
            {
                str(e["loc"][0])
                for e in exc.errors(include_input=False)
                if e["loc"] and e["loc"][0] in spec.request.model_fields
            }
        )
        hint = ", ".join(fields) or "fields and constraints"
        raise ToolError(
            f"Invalid inputs for {spec.slug}. Check {hint}. Expected {signature(spec)}."
        ) from None
    except DatasetUnavailable:
        raise ToolError(
            f"{spec.slug} requires an optional reference file. Run biomathkit verify."
        ) from None
    except SolverUnavailable:
        raise ToolError(
            "Solver unavailable. Check the optimization extra or retry if the solver is busy."
        ) from None
    except ValueError:
        raise ToolError(
            f"Inputs outside the applicable domain for {spec.slug}. {spec.limitation}"
        ) from None


def _verification_description(mode: Mode) -> str:
    example = describe(REGISTRY["lipid-panel"], mode, include_schema=False)
    fresh = example["tool"]
    for key, value in example["selectors"].items():
        fresh += f' with {key}="{value}"'
    return (
        "Check a number, pregnancy date or gestational duration against the original calculation.\n"
        f"• For a new lipid panel or a different LDL equation, call {fresh}.\n"
        "• To verify, reuse the calculator ID and put the original fields in inputs.inputs. "
        "Pair missing, not_detected or unsupported with a null reported_value.\n"
        "• Check resolved_field first. If matches is false, read reason. "
        "A match with unit_checked=false leaves the unit unverified.\n"
        "Replay cannot detect incorrect source inputs or compare equations. "
        "Optimization and recursive verification are excluded."
    )


def _direct(server: FastMCP, spec: Method, mode: Mode) -> None:
    def tool(inputs: Contract) -> Contract:
        return spec.evaluate_model(inputs)

    input_help = (
        "Only the named calculator's fields, with the original units. Omit unknown optional fields."
    )
    description = f"{HINTS[spec.slug]}\n{spec.formula}\n{spec.limitation}"
    if spec.slug == "lab-conversion":
        nutrition = "nutrient_conversion" if mode == "full" else "nutrient-conversion"
        description = (
            f"Lab concentrations only. For supplement or food amounts such as vitamin IU use {nutrition}. A result with convertible=false means unsupported conversion. "
            + description
        )
    if spec.slug == "verify-answer":
        input_help = "Claim with original inputs, calculator ID, result path and proposed number, ISO date or gestational duration."
        description = _verification_description(mode)
        schema = spec.request.model_json_schema()
        claim = _compact(schema, schema.get("$defs", {}))
        claim["description"] = input_help
        fields = claim["properties"]
        fields["calculator"]["description"] = (
            "Original calculator ID, for example lipid-panel. Use the ID from the response."
        )
        fields["inputs"]["description"] = (
            "The original calculation fields only, including any equation. Omit the MCP tool name and method selector."
        )
        fields["reported_comparator"]["description"] = (
            "Use = for a point, preserve <, <=, > or >= for a bound, or specify missing, not_detected or unsupported with null."
        )
        tool.__annotations__["inputs"] = Annotated[spec.request, WithJsonSchema(claim)]
    else:
        tool.__annotations__["inputs"] = Annotated[spec.request, Field(description=input_help)]
    tool.__annotations__["return"] = spec.response
    _register(server, tool, description, name=tool_name(spec, mode))


def _compact(node: Data, defs: Data) -> Data:
    """Inline local refs without losing field help, constraints or meaningful defaults."""
    if "$ref" in node:
        target = defs[node["$ref"].split("/")[-1]]
        return _compact({**target, **{k: v for k, v in node.items() if k != "$ref"}}, defs)
    result: Data = {}
    for key, value in node.items():
        if key in {"title", "$defs"} or (key == "default" and value is None):
            continue
        if key == "properties":
            result[key] = {k: _compact(v, defs) for k, v in value.items()}
        elif isinstance(value, dict):
            result[key] = _compact(value, defs)
        elif key in {"prefixItems", "anyOf", "oneOf", "allOf"}:
            result[key] = [_compact(v, defs) for v in value]
        else:
            result[key] = value
    return result


def _choices(group: Group, methods: dict[str, Method]) -> Data:
    """Expose field names directly even to clients that do not expand nested unions."""
    shapes: dict[str, list[Data]] = {}
    required = []
    descriptions: dict[str, dict[str, str]] = {}
    for name, spec in methods.items():
        schema = spec.request.model_json_schema()
        required.append(set(schema.get("required", [])))
        for key, node in schema["properties"].items():
            options = shapes.setdefault(key, [])
            shape = _compact(node, schema.get("$defs", {}))
            descriptions.setdefault(key, {})[name] = shape.pop("description")
            if shape not in options:
                options.append(shape)
    properties: Data = {}
    for key, options in shapes.items():
        labels = descriptions[key]
        help_text = _INPUT_HELP.get((group.name, key))
        if not help_text:
            help_text = (
                next(iter(labels.values()))
                if len(set(labels.values())) == 1
                else " ".join(f"{method} — {text}" for method, text in labels.items())
            )
        properties[key] = dict(
            options[0] if len(options) == 1 else {"anyOf": options}, description=help_text
        )
    return dict(
        type="object",
        properties=properties,
        required=sorted(set.intersection(*required)),
        additionalProperties=False,
        description=_METHODS + "\n" + "\n".join(signature(spec) for spec in methods.values()),
    )


def _group(server: FastMCP, group: Group, enabled: dict[str, Method]) -> None:
    methods = {method_name(enabled[k]): enabled[k] for k in group.methods}
    aliases = PANEL_CHOICES if "lipid-panel" in group.methods else {}
    names = (*methods, *aliases)

    def tool(method: str, inputs: dict[str, Any]) -> dict[str, Any]:
        if method in aliases:
            equation = aliases[method]
            if inputs.get("equation", equation) != equation:
                raise ToolError("The method and equation disagree. Use one explicit lipid equation.")
            return _execute(methods["lipid_panel"], {**inputs, "equation": equation})
        if method not in methods:
            raise ToolError("Choose a method from this tool's method list.")
        return _execute(methods[method], inputs)

    # Literal generates a top-level enum visible to clients before any call.
    tool.__annotations__["method"] = Annotated[
        Literal[*names],
        Field(
            description="Select one method from this domain. Send it at the top level, beside inputs."
        ),
    ]
    tool.__annotations__["inputs"] = Annotated[dict[str, Any], WithJsonSchema(_choices(group, methods))]
    _register(server, tool, group.description, name=group.name)


def _discovery(server: FastMCP, mode: Mode, include_specialist: bool) -> None:
    def find_calculator(
        query: Annotated[
            str,
            Field(
                min_length=1,
                max_length=160,
                description="Keywords, acronym or exact calculator ID. Do not include personal data.",
            ),
        ],
        age_years: Annotated[
            float | None,
            Field(
                ge=0,
                lt=125,
                description="Age at measurement in years. Use one age unit. Filters discovery only.",
            ),
        ] = None,
        age_months: Annotated[
            float | None,
            Field(
                ge=0,
                lt=1500,
                description="Age in months, including fractions. Omit age_years when supplied.",
            ),
        ] = None,
        population: str | None = None,
        provided_fields: Annotated[
            list[str] | None,
            Field(
                max_length=100,
                description="Optional known input field names only. Check which required fields are missing without sending values.",
            ),
        ] = None,
        limit: Annotated[
            int,
            Field(
                ge=1, le=5, description="Maximum number of ranked matches. Use 1 for a specific lookup."
            ),
        ] = 3,
        include_schema: Annotated[
            bool,
            Field(description="Include each exact JSON input schema. Set false for shorter results."),
        ] = True,
    ) -> dict[str, Any]:
        if not query.strip() or (age_years is not None and age_months is not None):
            raise ToolError("Supply keywords and at most one age, in years or months.")
        age = age_months / 12 if age_months is not None else age_years
        stated = explicit_age(query)
        if len(stated) > 1 or (age is not None and stated and age not in stated):
            raise ToolError("Age information conflicts. Use a single age for discovery.")
        if any(not 0 <= value < 125 for value in stated):
            raise ToolError("Age outside the catalog range.")
        if age is None and stated:
            age = next(iter(stated))
        if population is not None:
            lower, upper = POPULATIONS[population]
            if age is not None and not lower <= age < upper:
                raise ToolError("The supplied age and population disagree.")
        status, specs = discover(query, age, limit, population, include_specialist=include_specialist)
        missing = []
        if status == "matched" and provided_fields is not None:
            required = specs[0].request.model_fields
            missing = [
                name
                for name, field in required.items()
                if field.is_required() and name not in provided_fields
            ]
            if (
                "age_days" in required
                and not {"age_years", "age_months", "age_days"}.intersection(provided_fields)
                and not {"birth_date", "measurement_date"}.issubset(provided_fields)
            ):
                missing.append("one age or both dates")
            if specs[0].slug == "pregnancy-dates" and "clinical_due_date" not in provided_fields:
                if "last_period" in provided_fields or "cycle_days" in provided_fields:
                    missing.extend(f for f in ("last_period", "cycle_days") if f not in provided_fields)
                else:
                    missing.append("clinical_due_date or both last_period and cycle_days")
            if specs[0].slug == "resting-energy-ffm" and "fat_free_mass_kg" not in provided_fields:
                pair = ("weight_kg", "body_fat_percent")
                if any(f in provided_fields for f in pair):
                    missing.extend(f for f in pair if f not in provided_fields)
                else:
                    missing.append("fat_free_mass_kg or both weight_kg and body_fat_percent")
            if specs[0].slug == "acid-base-gaps":
                pair = ("albumin_g_dl", "reference_albumin_g_dl")
                if any(f in provided_fields for f in pair):
                    missing.extend(f for f in pair if f not in provided_fields)
            if missing:
                status = "missing_information"
        guidance = {
            "matched": "Confirm the method and units before calculating.",
            "unsupported": "Stop. This catalog has no eligible match. Explain that the requested method is unavailable.",
            "specialist_disabled": "Stop. This method requires an operator-enabled specialist catalog.",
            "ambiguous": "Ask which method or population applies. Do not select a substitute.",
            "missing_information": "Ask for the missing inputs before calculating.",
        }
        return dict(
            status=status,
            guidance=guidance[status],
            stop=status != "matched",
            missing_fields=missing,
            age_years=age,
            matches=[describe(spec, mode, include_schema=include_schema) for spec in specs],
        )

    find_calculator.__annotations__["population"] = Annotated[
        Literal[*POPULATIONS] | None,
        Field(
            description="Optional life-stage filter. A method must overlap this group and support any supplied age."
        ),
    ]
    direct = (
        "Call the domain directly if the method and fields are known. "
        if mode == "grouped"
        else "Use calculate directly if the ID and inputs are known. "
    )
    _register(
        server,
        find_calculator,
        direct
        + "Search by keyword, acronym or calculator ID to compare methods or inspect exact fields. "
        "For the cheapest meal meeting targets, search for diet-optimization. "
        "A conflicting age and population returns an error. Age filters never populate calculation inputs.\n"
        "Choose a match by purpose and limitations. Call its tool with selectors as top-level arguments alongside inputs. "
        "Check status. When stop is true, follow guidance and do not search again or substitute another equation.",
        calculation=False,
    )


def _generic(server: FastMCP, mode: Mode, enabled: dict[str, Method]) -> None:
    def resolve(calculator: str) -> Method:
        spec = enabled.get(calculator.replace("_", "-"))
        if spec is None:
            raise ToolError("Unknown calculator. Use find_calculator to get a registered ID.")
        return spec

    def calculate(
        calculator: Annotated[
            str,
            Field(
                description="Exact calculator ID. Use find_calculator with the ID for required inputs.",
                json_schema_extra={"examples": sorted(enabled)},
            ),
        ],
        inputs: Annotated[
            dict[str, Any],
            Field(description="Fields from the selected input schema, with original values and units."),
        ],
    ) -> dict[str, Any]:
        return _execute(resolve(calculator), inputs)

    def describe_calculator(
        calculator: Annotated[
            str, Field(description="One registered calculator ID, with hyphens or underscores.")
        ],
    ) -> dict[str, Any]:
        spec = resolve(calculator)
        return dict(
            **describe(spec, mode, include_schema=True), output_schema=spec.response.model_json_schema()
        )

    _register(
        server,
        calculate,
        "Run a calculation. The calculator field lists the available IDs. Use find_calculator with the ID to check nested fields first. Never infer units or missing measurements.",
    )
    if mode == "compact":
        _register(
            server,
            describe_calculator,
            "Inspect the exact input and output schemas, selection guidance, references and limitations for a known ID. Unknown IDs fail. Use find_calculator to search by task.",
            calculation=False,
        )


def build_mcp(mode: Mode = "grouped", *, include_specialist: bool = False) -> FastMCP:
    if mode not in ("grouped", "full", "compact", "search"):
        raise ValueError("Invalid MCP mode")
    enabled = catalog(include_specialist=include_specialist)
    if set(ROUTES) != set(catalog(include_specialist=True)):
        raise RuntimeError("The MCP catalog and calculator registry differ")
    instructions = (
        _INSTRUCTIONS
        + _LOCAL
        + " The MCP client may log or forward requests. Omit identifiers. "
        + _GUIDANCE
        + " Never substitute a different formula. If a method is unavailable, stop and explain. Search once per requested result. When discovery returns stop=true, do not call any more tools for that request. "
    )
    if mode == "grouped":
        instructions += (
            'Domain calls have exactly two top-level arguments: {"method":"bmi","inputs":{"age_years":42,"height_cm":170,"weight_kg":65}}. '
            "Use only the selected method's fields. Never invent an age, unit, value or fasting state. Use find_calculator for exact schemas or ambiguous choices. "
            "Use verify_answer with the original calculator ID and inputs to check a proposed result."
        )
    elif mode == "full":
        instructions += "Each tool accepts one inputs object."
    else:
        instructions += (
            "For a calculation, choose the exact calculator ID below based on the requested output. "
            "Call find_calculator with that ID as query to get the input schema. Use the returned tool and selectors. "
            "Call calculate directly when you already know the fields. Use one tool at a time. "
            "To choose portions for the cheapest meal meeting nutrition targets, call find_calculator "
            "with query diet-optimization, then calculate with calculator diet-optimization. "
            "Solve each availability scenario separately. Use meal-plan-optimization for multiple meals. "
            "Use meal-nutrients and recipe-nutrients only when quantities are already known. "
            "For nutrient maps use identifiers with units such as energy_kcal, fiber_g, protein_g or sodium_mg. "
            "Use measurement-trend for generic dated observations. Use sleep-variability for elapsed time between sleep and wake, sleep-duration for age targets. "
            "For missing information ask the user. An unavailable conversion or a null result with an issue is not a number. "
            "Use the requested output format exactly, without Markdown when JSON is requested.\n"
            "Available calculator IDs:\n" + compact_index(enabled)
        )
    server = FastMCP(
        "BioMathKit", instructions=instructions, mask_error_details=True, strict_input_validation=True
    )
    server.add_middleware(_SafeArguments())
    if mode == "full":
        for spec in enabled.values():
            _direct(server, spec, mode)
        return server
    _discovery(server, mode, include_specialist)
    if mode == "grouped":
        for group in GROUPS + (SPECIALIST_GROUPS if include_specialist else ()):
            _group(server, group, enabled)
    else:
        _generic(server, mode, enabled)
        if mode == "compact":
            _direct(server, enabled["lab-conversion"], mode)
    if mode != "search":
        _direct(server, enabled["verify-answer"], mode)
    return server
