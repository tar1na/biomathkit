"""Optional adapter. FastMCP receives only registered calculation tools."""

from fastmcp import FastMCP

from .core import Contract
from .registry import REGISTRY, Method


def build_mcp() -> FastMCP:
    server = FastMCP("BioMathKit", mask_error_details=True, strict_input_validation=True)

    def attach(spec: Method) -> None:
        def tool(inputs: Contract) -> Contract:
            return spec.evaluate_model(inputs)

        tool.__annotations__["inputs"] = spec.request
        tool.__annotations__["return"] = spec.response
        server.tool(
            tool, name=spec.slug.replace("-", "_"), description=f"{spec.formula} {spec.limitation}"
        )

    for spec in REGISTRY.values():
        attach(spec)
    return server
