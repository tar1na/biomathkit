"""MCP adapter. All modes validate and execute through the same calculation registry."""

from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.exceptions import ValidationError as ArgumentError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.base import ToolResult
from mcp_types import CallToolRequestParams
from pydantic import Field, ValidationError, WithJsonSchema

from .calculators.optimization import SolverUnavailable
from .core import Contract, Data, DatasetUnavailable
from .mcp_catalog import (
    GROUPS,
    HINTS,
    PANEL_CHOICES,
    ROUTES,
    Group,
    Mode,
    describe,
    explicit_age,
    method_name,
    search,
    signature,
)
from .registry import POPULATIONS, REGISTRY, Method

_INSTRUCTIONS = (
    "Use BioMathKit for health calculations. Confirm units, age and missing inputs before calling. "
    "Never infer a measurement from its magnitude. Keep the calculator ID, original inputs, "
    "method version, result, quality, evidence and warnings. Do not diagnose or prescribe. "
)
_METHODS = "Choose a listed method. Pass its fields in inputs. A question mark marks optional fields."
_RESULT = "Returns calculator, method, method_version, result, warnings, quality and evidence."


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
        raise ToolError("Install the BioMathKit optimization extra to use this method.") from None
    except ValueError:
        raise ToolError(
            f"Inputs outside the applicable domain for {spec.slug}. {spec.limitation}"
        ) from None


def _direct(server: FastMCP, spec: Method, name: str) -> None:
    def tool(inputs: Contract) -> Contract:
        return spec.evaluate_model(inputs)

    tool.__annotations__["inputs"] = spec.request
    tool.__annotations__["return"] = spec.response
    server.tool(tool, name=name, description=f"{HINTS[spec.slug]} {spec.formula} {spec.limitation}")


def _compact(node: Data, defs: Data) -> Data:
    """Inline local refs for MCP clients and omit presentation-only annotations."""
    if "$ref" in node:
        return _compact(defs[node["$ref"].split("/")[-1]], defs)
    result: Data = {}
    for key, value in node.items():
        if key in {"title", "description", "default", "$defs"}:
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


def _choices(methods: dict[str, Method]) -> Data:
    """Expose field names directly even to clients that do not expand nested unions."""
    shapes: dict[str, list[Data]] = {}
    required = []
    for spec in methods.values():
        schema = spec.request.model_json_schema()
        required.append(set(schema.get("required", [])))
        for key, node in schema["properties"].items():
            options = shapes.setdefault(key, [])
            shape = _compact(node, schema.get("$defs", {}))
            if shape not in options:
                options.append(shape)
    return dict(
        type="object",
        properties={k: opts[0] if len(opts) == 1 else {"anyOf": opts} for k, opts in shapes.items()},
        required=sorted(set.intersection(*required)),
        additionalProperties=False,
        description=_METHODS + "\n" + "\n".join(signature(spec) for spec in methods.values()),
    )


def _group(server: FastMCP, group: Group) -> None:
    methods = {method_name(REGISTRY[k]): REGISTRY[k] for k in group.methods}
    aliases = PANEL_CHOICES if "lipid-panel" in group.methods else {}
    names = (*methods, *aliases)
    hints = " ".join(f"{key}: {HINTS[spec.slug]}" for key, spec in methods.items())
    if len(hints) > 850:
        # Keep the purpose of each calculation visible without repeating long IDs.
        hints = " ".join(HINTS[spec.slug] for spec in methods.values())
    if aliases:
        hints += " martin_hopkins, sampson and non_hdl use lipid_panel inputs with the equation fixed by the method."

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
    tool.__annotations__["method"] = Literal[*names]
    tool.__annotations__["inputs"] = Annotated[dict[str, Any], WithJsonSchema(_choices(methods))]
    server.tool(
        tool,
        name=group.name,
        description=f"{group.description} {hints} Put method beside inputs, never inside it. {_RESULT}",
    )


def _discovery(server: FastMCP, mode: Mode) -> None:
    def find_calculator(
        query: Annotated[
            str,
            Field(
                min_length=1,
                max_length=160,
                description="Keywords, acronym or exact calculator ID. Do not include personal data.",
            ),
        ],
        age_years: Annotated[float, Field(ge=0, lt=125)] | None = None,
        age_months: Annotated[float, Field(ge=0, lt=1500)] | None = None,
        population: str | None = None,
        limit: Annotated[int, Field(ge=1, le=5)] = 3,
        include_schema: bool = True,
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
        return dict(
            age_years=age,
            matches=[
                describe(spec, mode, include_schema=include_schema)
                for spec in search(query, age, limit, population)
            ],
        )

    find_calculator.__annotations__["population"] = Literal[*POPULATIONS] | None
    server.tool(
        find_calculator,
        description=(
            "Find a health calculator by purpose, acronym or exact ID. Supply age_years or age_months separately for age filtering. "
            "Each match gives a tool name, top-level selectors, limitations and the JSON schema for inputs. "
            "Use include_schema=false for short results. Confirm applicability before calculating."
        ),
    )


def _generic(server: FastMCP, mode: Mode) -> None:
    def resolve(calculator: str) -> Method:
        spec = REGISTRY.get(calculator.replace("_", "-"))
        if spec is None:
            raise ToolError("Unknown calculator. Use find_calculator to get a registered ID.")
        return spec

    def calculate(calculator: str, inputs: dict[str, Any]) -> dict[str, Any]:
        return _execute(resolve(calculator), inputs)

    def describe_calculator(calculator: str) -> dict[str, Any]:
        spec = resolve(calculator)
        return dict(
            **describe(spec, mode, include_schema=True), output_schema=spec.response.model_json_schema()
        )

    server.tool(
        calculate,
        description="Execute a registered BioMathKit calculator ID with its exact input fields. "
        + _RESULT,
    )
    if mode == "compact":
        server.tool(
            describe_calculator,
            description="Look up input and output schemas, selection guidance, references and limits by calculator ID.",
        )


def build_mcp(mode: Mode = "grouped") -> FastMCP:
    if mode not in ("grouped", "full", "compact", "search"):
        raise ValueError("Invalid MCP mode")
    if set(ROUTES) != set(REGISTRY):
        raise RuntimeError("The MCP catalog and calculator registry differ")
    instructions = _INSTRUCTIONS
    if mode == "grouped":
        instructions += (
            'Domain calls have exactly two top-level arguments: {"method":"bmi","inputs":{"age_years":42,"height_cm":170,"weight_kg":65}}. '
            "Use only the selected method's fields. Never invent an age, unit, value or fasting state. Use find_calculator for exact schemas or ambiguous choices. "
            "Use verify_answer with the original calculator ID and inputs to check a proposed result."
        )
    elif mode == "full":
        instructions += "Each tool accepts one inputs object."
    else:
        instructions += "Use find_calculator for lab units, nutrition, growth, sleep, kidney, cardiovascular, energy, body or other metrics, then call the returned tool with its selectors and inputs."
    server = FastMCP(
        "BioMathKit", instructions=instructions, mask_error_details=True, strict_input_validation=True
    )
    server.add_middleware(_SafeArguments())
    if mode == "full":
        for spec in REGISTRY.values():
            _direct(server, spec, method_name(spec))
        return server
    _discovery(server, mode)
    if mode == "grouped":
        for group in GROUPS:
            _group(server, group)
    else:
        _generic(server, mode)
        if mode == "compact":
            _direct(server, REGISTRY["lab-conversion"], "convert_lab_units")
    if mode != "search":
        _direct(server, REGISTRY["verify-answer"], "verify_answer")
    return server
