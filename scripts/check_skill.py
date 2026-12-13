"""Replay the agent skill's synthetic examples without contacting a model."""

import asyncio
import json
import math
import re
import subprocess
import sys
from pathlib import Path

from fastmcp import Client

from biomathkit import calculate
from biomathkit.mcp import build_mcp

SKILL = Path(__file__).resolve().parents[1] / "skills" / "biomathkit"


def compare_example(expected, actual):
    """Allow only platform math rounding in saved floats. Live transports must agree."""
    assert type(expected) is type(actual)
    if isinstance(expected, dict):
        assert expected.keys() == actual.keys()
        for key in expected:
            compare_example(expected[key], actual[key])
    elif isinstance(expected, list):
        for left, right in zip(expected, actual, strict=True):
            compare_example(left, right)
    elif isinstance(expected, float):
        assert math.isclose(expected, actual, rel_tol=1e-12, abs_tol=1e-12)
    else:
        assert expected == actual


async def check():
    entry = (SKILL / "SKILL.md").read_text()
    examples = sorted((SKILL / "examples").glob("*.md"))
    assert examples
    for target in re.findall(r"\]\(((?:examples|references)/[^)]+)\)", entry):
        assert (SKILL / target).is_file(), target
    async with Client(build_mcp()) as client:
        for path in examples:
            assert f"(examples/{path.name})" in entry
            request, expected = map(
                json.loads, re.findall(r"```json\n(.*?)\n```", path.read_text(), re.S)
            )
            inputs = request["arguments"]["inputs"]
            slug = expected["calculator"]
            response = calculate(slug, **inputs)
            compare_example(expected, response)
            tool = await client.call_tool(request["name"], request["arguments"])
            assert not tool.is_error and tool.structured_content == response, path
            stdout = subprocess.check_output(
                [str(Path(sys.executable).with_name("biomathkit")), "calculate", slug, "--stdin"],
                input=json.dumps(inputs, allow_nan=False),
                text=True,
            )
            assert json.loads(stdout) == response, path
            print(f"{path.name} passed on Python, MCP and CLI")


if __name__ == "__main__":
    asyncio.run(check())
