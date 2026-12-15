"""Start the local, grouped BioMathKit MCP server over standard I/O."""

from biomathkit.core import verify_data
from biomathkit.mcp import build_mcp

if __name__ == "__main__":
    verify_data()
    build_mcp(mode="grouped").run(transport="stdio", show_banner=False)
