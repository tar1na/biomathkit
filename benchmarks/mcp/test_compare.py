import asyncio
import json
from pathlib import Path

from fastmcp import Client

from biomathkit.mcp import build_mcp

from .compare import MODES, TASKS, TRANSFER, catalog, run, summary, trial


def test_pilot_calculations_and_aggregates():
    pilot = json.loads(Path(__file__).with_name("gemma.json").read_text())
    observed = asyncio.run(run())
    assert set(observed) == set(pilot) == set(MODES)
    for mode in MODES:
        row = pilot[mode]
        assert row["tools"] == {"full": 95, "grouped": 18, "compact": 5, "search": 2}[mode]
        assert observed[mode]["tools"] == {"full": 114, "grouped": 21, "compact": 5, "search": 2}[mode]
        assert row["metrics"] == summary(list(row["cases"].values()))
        assert row["transfer"] == summary([row["cases"][k] for k in TRANSFER])
        assert set(row["cases"]) == set(TASKS)
    assert observed["grouped"]["catalog_bytes"] < observed["full"]["catalog_bytes"] / 3


def test_replay_does_not_conflate_tool_use_and_final_answer():
    async def simulate():
        async with Client(build_mcp()) as client:
            tools, _ = await catalog(client)
            call = {
                "id": "example",
                "type": "function",
                "function": {
                    "name": "calculate_body_composition",
                    "arguments": json.dumps(
                        {"method": "bmi", "inputs": {"age_years": 50, "height_cm": 180, "weight_kg": 81}}
                    ),
                },
            }
            messages = iter([{"tool_calls": [call]}, {"content": "24"}])

            async def ask(history, tools):
                return {"message": next(messages)}, dict(prompt_tokens=5, completion_tokens=2)

            result = await trial(client, tools, ask, "bmi")
            assert result["matching_inputs"] and result["tool_result_correct"] and not result["correct"]

    asyncio.run(simulate())


def test_markdown_matches_final_pilot():
    text = Path(__file__).with_name("README.md").read_text()
    pilot = json.loads(Path(__file__).with_name("gemma.json").read_text())
    for name, row in pilot.items():
        m = row["metrics"]
        t = row["transfer"]
        line = next(line for line in text.splitlines() if line.startswith("| " + name.title() + " |"))
        fields = [s.strip() for s in line.strip("|").split("|")]
        assert fields[6] == f"{100 * m['correct'] / m['trials']:.1f}%"
        assert fields[7] == f"{100 * t['correct'] / t['trials']:.1f}%"
