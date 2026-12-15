"""Replay the complete synthetic catalog over stdio on a local executable."""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

from biomathkit import calculate, catalog
from biomathkit.mcp_catalog import describe
from examples.cases import CASES, MODES, SPECIALIST_CASES


async def replay(exe: Path) -> None:
    if not os.getenv("BIOMATHKIT_DATA_DIR"):
        raise SystemExit(
            "Set BIOMATHKIT_DATA_DIR to the directory containing all verified reference files."
        )
    for enabled in (False, True):
        methods = catalog(include_specialist=enabled)
        examples = CASES | SPECIALIST_CASES if enabled else CASES
        assert methods.keys() == examples.keys()
        cases = [(k, v[0]) for k, v in examples.items()] + MODES
        for mode, count in (
            ("grouped", 23 if enabled else 21),
            ("full", len(methods)),
            ("compact", 5),
            ("search", 2),
        ):
            args = ["mcp", "--mode", mode]
            if enabled:
                args.append("--include-specialist")
            async with Client(
                StdioTransport(
                    command=str(exe),
                    args=args,
                    env={"BIOMATHKIT_DATA_DIR": os.environ["BIOMATHKIT_DATA_DIR"]},
                )
            ) as c:
                tools = await c.list_tools()
                assert len(tools) == count
                for slug, inputs in cases:
                    route = describe(methods[slug], mode, include_schema=False)
                    reply = await c.call_tool(route["tool"], dict(**route["selectors"], inputs=inputs))
                    expected = calculate(slug, include_specialist=enabled, **inputs)
                    assert reply.structured_content == expected, (slug, mode, enabled)
            print(
                "expanded" if enabled else "standard",
                mode,
                count,
                "tools",
                len(cases),
                "responses matched",
                flush=True,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--exe",
        type=Path,
        default=Path(sys.executable).with_name(
            "biomathkit.exe" if sys.platform == "win32" else "biomathkit"
        ),
    )
    asyncio.run(replay(parser.parse_args().exe))
