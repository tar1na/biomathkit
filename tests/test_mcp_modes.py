"""Offline regression tests for initial visibility, discovery and strict dispatch."""

import asyncio
import subprocess
import sys
from pathlib import Path

import pytest
from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from jsonschema import Draft202012Validator

from biomathkit import REGISTRY, calculate, catalog
from biomathkit.mcp import build_mcp
from biomathkit.mcp_catalog import GROUPS, HINTS, ROUTES, describe, discover, search
from examples.cases import CASES, MODES


def test_catalog_is_total_and_disjoint():
    keys = [key for g in GROUPS for key in g.methods] + ["verify-answer"]
    assert len(keys) == len(set(keys)) == len(REGISTRY)
    assert set(ROUTES) == set(HINTS) == set(catalog(include_specialist=True))
    assert len({g.name for g in GROUPS}) == 19
    with pytest.raises(ValueError):
        build_mcp("other")


@pytest.mark.parametrize("mode,count", [("grouped", 21), ("compact", 5), ("search", 2)])
def test_mcp_modes(mode, count):
    async def verify():
        async with Client(build_mcp(mode)) as mcp:
            tools = {t.name: t for t in await mcp.list_tools()}
            assert len(tools) == count
            assert "find_calculator" in tools
            for slug, inputs in [(name, case[0]) for name, case in CASES.items()] + MODES:
                spec = REGISTRY[slug]
                match = describe(spec, mode, include_schema=False)
                assert match["tool"] in tools
                result = await mcp.call_tool(match["tool"], dict(**match["selectors"], inputs=inputs))
                assert result.structured_content == calculate(slug, **inputs), slug
            if mode == "grouped":
                for group in GROUPS:
                    schema = tools[group.name].model_dump(mode="json", by_alias=True)["inputSchema"][
                        "properties"
                    ]
                    for key in group.methods:
                        Draft202012Validator(schema["inputs"]).validate(CASES[key][0])
                        fields = REGISTRY[key].request.model_fields
                        assert set(fields) <= schema["inputs"]["properties"].keys()
                        name = key.replace("-", "_")
                        assert name in schema["method"]["enum"]
                        assert name + "(" in schema["inputs"]["description"]
                        assert name in tools[group.name].description
                        assert (
                            HINTS[key] == describe(REGISTRY[key], mode, include_schema=False)["purpose"]
                        )
            else:
                for key in ("bmi", "egfr-u25", "lab-conversion", "verify-answer"):
                    r = await mcp.call_tool("find_calculator", dict(query=key))
                    match = r.structured_content["matches"][0]
                    assert match["calculator"] == key
                    assert match["input_schema"] == REGISTRY[key].request.model_json_schema()
                    actual = await mcp.call_tool(
                        match["tool"], dict(**match["selectors"], inputs=CASES[key][0])
                    )
                    assert actual.structured_content == calculate(key, **CASES[key][0])
                if mode == "compact":
                    out = await mcp.call_tool("describe_calculator", dict(calculator="egfr_u25"))
                    assert (
                        out.structured_content["output_schema"]
                        == REGISTRY["egfr-u25"].response.model_json_schema()
                    )

    asyncio.run(verify())


@pytest.mark.parametrize(
    "query,age,expected",
    [
        ("total daily energy expenditure", None, "tdee"),
        ("corrected QT interval", None, "qtc"),
        ("plan meals for a week", None, "meal-plan-optimization"),
        ("single day minimum cost diet", None, "diet-optimization"),
        ("cheapest meal with protein and fiber targets", None, "diet-optimization"),
        ("least expensive lunch", None, "diet-optimization"),
        ("minimize cost of a recipe", None, "diet-optimization"),
        ("lowest price for breakfast and dinner", None, "meal-plan-optimization"),
        ("cheapest weekly menu", None, "meal-plan-optimization"),
        ("meal-nutrients", None, "meal-nutrients"),
        ("recipe-nutrients", None, "recipe-nutrients"),
        ("daily caffeine exposure", None, "caffeine-exposure"),
        ("caffeine before bed", None, "caffeine-timing"),
        ("HOMA IR", None, "homa1"),
        ("QUICKI", None, "quicki"),
        ("Klemera Doubal", None, "kdm"),
        ("healthy eating index", 1, "healthy-eating-index-toddler"),
        ("healthy eating index", 2, "healthy-eating-index"),
        ("kidney function", 12, "egfr-u25"),
        ("kidney function", 26, "egfr"),
        ("BMI", 10, "bmi-for-age"),
        ("Martin Hopkins divisor", None, "lipid-panel"),
        ("lipid ratios", None, "lipid-ratios"),
        ("serum creatinine conversion", None, "lab-conversion"),
    ],
)
def test_search(query, age, expected):
    assert search(query, age, 3)[0].slug == expected


def test_find_and_dispatch():
    async def verify():
        async with Client(build_mcp()) as c:
            for age, expected in [(18, "healthy-eating-index-toddler"), (24, "healthy-eating-index")]:
                r = await c.call_tool(
                    "find_calculator", {"query": "Healthy Eating Index", "age_months": age}
                )
                (match,) = r.structured_content["matches"]
                assert match["calculator"] == expected
                assert match["tool"] == "calculate_nutrition"
                assert match["selectors"] == dict(method=expected.replace("-", "_"))
            toddler = await c.call_tool(
                "find_calculator", dict(query="healthy eating index for 16-month-old")
            )
            assert [r["calculator"] for r in toddler.structured_content["matches"]] == [
                "healthy-eating-index-toddler"
            ]
            for payload in [dict(query="abcxyz"), dict(query="HEI", age_months=11)]:
                r = await c.call_tool("find_calculator", payload)
                assert r.structured_content["matches"] == []
            both = await c.call_tool(
                "find_calculator",
                dict(query="kidney function", age_years=20, limit=2, include_schema=False),
            )
            assert {r["calculator"] for r in both.structured_content["matches"]} == {"egfr", "egfr-u25"}
            assert all("input_schema" not in r for r in both.structured_content["matches"])
            pediatric = await c.call_tool("find_calculator", dict(query="BMI", population="pediatric"))
            assert pediatric.structured_content["matches"][0]["calculator"] == "bmi-for-age"
            for bad in [
                dict(query=" "),
                dict(query="BMI for 1 year old and 5 year old"),
                dict(query="healthy eating index for 18-month-old", age_months=25),
                dict(query="BMI for 300 year old"),
                dict(query="bmi", age_years=1, age_months=12),
                dict(query="BMI", age_years=7, population="adult"),
                dict(query="bmi", limit=0),
            ]:
                assert (await c.call_tool("find_calculator", bad, raise_on_error=False)).is_error
            panel = {k: v for k, v in CASES["lipid-panel"][0].items() if k != "equation"}
            for method, eq in [
                ("martin_hopkins", "martin-hopkins"),
                ("sampson", "sampson"),
                ("non_hdl", None),
            ]:
                req = dict(method=method, inputs=panel)
                assert (await c.call_tool("calculate_lipids", req)).structured_content == calculate(
                    "lipid-panel", **panel, equation=eq
                )
            for req in [
                dict(method="bmi", inputs=CASES["bmi"][0]),
                dict(method="sampson", inputs=CASES["lipid-panel"][0]),
                dict(method="non_hdl", inputs={"hdl_mg_dl": 100, "total_cholesterol_mg_dl": 20}),
                dict(method="lipid_ratios", inputs=dict(hdl_mg_dl="SECRET_VALUE")),
            ]:
                r = await c.call_tool("calculate_lipids", req, raise_on_error=False)
                assert r.is_error and "SECRET_VALUE" not in str(r.content)

    asyncio.run(verify())


def test_executable_aliases():
    exe = Path(sys.executable).with_name("biomathkit.exe" if sys.platform == "win32" else "biomathkit")

    async def cli(args, n):
        async with Client(StdioTransport(command=str(exe), args=["mcp", *args])) as c:
            assert len(await c.list_tools()) == n

    for args, n in [
        ([], 21),
        (["--model", "full"], 114),
        (["--mode", "full"], 114),
        (["--mode", "compact"], 5),
        (["--mode", "search"], 2),
    ]:
        asyncio.run(cli(args, n))
    assert (
        subprocess.run([exe, "mcp", "--mode", "unknown"], capture_output=True, timeout=10).returncode
        == 2
    )


def test_no_measurements_in_tool_errors():
    async def verify():
        payload = {"age_years": 35, "height_cm": 175, "weight_kg": "PRIVATE_MEASUREMENT"}
        for mode, tool, options in [
            ("full", "bmi", {}),
            ("grouped", "calculate_body_composition", {"method": "bmi"}),
            ("compact", "calculate", {"calculator": "bmi"}),
            ("search", "calculate", {"calculator": "bmi"}),
        ]:
            async with Client(build_mcp(mode)) as c:
                result = await c.call_tool(tool, dict(inputs=payload, **options), raise_on_error=False)
                assert result.is_error
                assert "PRIVATE_MEASUREMENT" not in str(result.content)

    asyncio.run(verify())


def test_error_paths(monkeypatch):
    from dataclasses import replace

    from fastmcp.exceptions import ToolError

    from biomathkit.calculators.optimization import SolverUnavailable
    from biomathkit.core import DatasetUnavailable
    from biomathkit.mcp import _execute

    spec = REGISTRY["bmi"]
    for exc in (SolverUnavailable, DatasetUnavailable):

        def unavailable(*_, error=exc):
            raise error("PRIVATE_MEASUREMENT")

        with pytest.raises(ToolError) as caught:
            _execute(replace(spec, fn=unavailable), CASES["bmi"][0])
        assert "PRIVATE_MEASUREMENT" not in str(caught.value)

    async def verify():
        async with Client(build_mcp()) as c:
            for inputs in [
                dict(method="bmi", **CASES["bmi"][0]),
                dict(unknown="PRIVATE_MEASUREMENT", **CASES["bmi"][0]),
            ]:
                result = await c.call_tool(
                    "calculate_body_composition", dict(method="bmi", inputs=inputs), raise_on_error=False
                )
                assert result.is_error and "PRIVATE_MEASUREMENT" not in str(result.content)
        async with Client(build_mcp("search")) as c:
            result = await c.call_tool(
                "calculate", dict(calculator="unregistered", inputs={}), raise_on_error=False
            )
            assert result.is_error

    asyncio.run(verify())
    assert describe(spec, "full", include_schema=False)["tool"] == "bmi"
    assert search("general-atwater", None, 2)[0].slug in {"macronutrients", "meal-energy"}
    monkeypatch.delitem(REGISTRY, "bmi")
    with pytest.raises(RuntimeError, match="catalog"):
        build_mcp()


def check_input_help(node, path):
    if isinstance(node, dict):
        for name, field in node.get("properties", {}).items():
            assert field.get("description", "").strip(), f"{path}.{name}"
        for key, value in node.items():
            check_input_help(value, f"{path}.{key}")
    elif isinstance(node, list):
        for value in node:
            check_input_help(value, path)


@pytest.mark.parametrize("mode", ["grouped", "full", "compact", "search"])
def test_wire_safety_and_help(mode):
    async def verify():
        async with Client(build_mcp(mode)) as c:
            for tool in await c.list_tools():
                wire = tool.model_dump(mode="json", by_alias=True, exclude_none=True)
                assert wire["annotations"] == {
                    "readOnlyHint": True,
                    "destructiveHint": False,
                    "idempotentHint": True,
                    "openWorldHint": False,
                }
                check_input_help(wire["inputSchema"], tool.name)
                assert "Read-only local stdio" in tool.description
                assert len(tool.description) <= 1024
                if tool.name not in {"find_calculator", "describe_calculator"}:
                    for word in ("quality", "warnings", "evidence", "error"):
                        assert word in tool.description
                if mode == "full" and tool.name != "verify_answer":
                    assert HINTS[tool.name.replace("_", "-")] in tool.description

    asyncio.run(verify())


def test_scannable_method_selection():
    async def verify():
        async with Client(build_mcp()) as c:
            tools = {
                t.name: t.model_dump(mode="json", by_alias=True, exclude_none=True)
                for t in await c.list_tools()
            }
            for group in GROUPS:
                tool = tools[group.name]
                args = tool["inputSchema"]["properties"]
                assert all(choice in tool["description"] for choice in args["method"]["enum"])
                assert "top level" in args["method"]["description"]
                assert "• " in tool["description"]
            supplements = tools["calculate_supplements"]["description"]
            assert supplements.startswith("Convert supplement units")
            assert "EU label salt" in supplements and "pure NaCl" in supplements
            assert "convert_lab_units" in supplements and "calculate_nutrition" in supplements
            assert "No limit means no comparison" in supplements
            growth = tools["calculate_child_growth"]["description"]
            assert all(
                s in growth for s in ("day 1826", "who-2007", "cdc-2022", "length_cm", "height_cm")
            )
            assert "24 months" in tools["calculate_nutrition"]["description"]
            assert "calculate_nutrition" in tools["calculate_sleep"]["description"]
            assert "calculate_sleep" in tools["calculate_nutrition"]["description"]
            assert "infeasible" in tools["optimize_diet"]["description"]

            def fields(name):
                return tools[name]["inputSchema"]["properties"]["inputs"]["properties"]

            assert fields("optimize_diet")["objective"]["default"] == "minimum_cost"
            assert (
                "serum" in fields("calculate_kidney_function")["creatinine_mg_dl"]["description"].lower()
            )
            assert "urine" in fields("calculate_kidney_function")["creatinine_mg_dl"]["description"]
            assert "original calculation" in fields("verify_answer")["inputs"]["description"]
            assert "not_detected" in fields("verify_answer")["reported_comparator"]["description"]
            assert (
                "per 100"
                in fields("optimize_diet")["candidates"]["items"]["properties"]["nutrients"][
                    "description"
                ]
            )
            assert (
                "fasting"
                in fields("analyze_lab_panel")["measurements"]["items"]["properties"]["fasting"][
                    "description"
                ]
            )

    asyncio.run(verify())


@pytest.mark.parametrize(
    "mode,fresh,selectors",
    [
        ("grouped", "calculate_lipids", {"method": "lipid_panel"}),
        ("full", "lipid_panel", {}),
        ("compact", "calculate", {"calculator": "lipid-panel"}),
    ],
)
def test_verify_answer_routes_to_a_working_fresh_calculation(mode, fresh, selectors):
    async def verify():
        async with Client(build_mcp(mode)) as client:
            tools = {t.name: t for t in await client.list_tools()}
            guidance = tools["verify_answer"].description
            assert f"call {fresh}" in guidance
            for key, value in selectors.items():
                assert f'{key}="{value}"' in guidance
            assert "inputs.inputs" in guidance and "unit_checked=false" in guidance
            claim = CASES["verify-answer"][0]
            panel = await client.call_tool(fresh, {**selectors, "inputs": claim["inputs"]})
            value = panel.structured_content["result"][claim["field"]]
            response = await client.call_tool(
                "verify_answer", {"inputs": {**claim, "reported_value": value}}
            )
            result = response.structured_content["result"]
            assert result["matches"] and not result["unit_checked"]

    asyncio.run(verify())


@pytest.mark.parametrize(
    "query,slug",
    [
        ("Convert serum vitamin D concentration in ng/mL", "lab-conversion"),
        ("Vitamin D supplement IU to micrograms", "nutrient-conversion"),
        ("Convert Lp(a) units", "lab-conversion"),
        ("lipoprotein A conversion", "lab-conversion"),
        ("Exercise energy expenditure at 6 METs", "met-expenditure"),
        ("seven-day moving average", "measurement-trend"),
        ("Theil–Sen slope", "measurement-trend"),
        ("BMI from height and weight", "bmi"),
        ("weight from BMI and height", "weight-at-bmi"),
        ("total zinc from food and supplements", "daily-intake"),
        ("calcium intake in mg per kg", "daily-intake"),
    ],
)
def test_discovery_by_operation(query, slug):
    status, choices = discover(query, None, 3)
    assert status == "matched" and choices[0].slug == slug


def test_keep_discovery_boundaries():
    assert discover("calcium intake", None, 3)[0] == "ambiguous"
    assert discover("BMI from weight and height", 12, 3)[1][0].slug == "bmi-for-age"
    assert discover("weight from BMI", 12, 3)[0] == "unsupported"
    assert discover("creatinine clearance units", None, 3) == ("unsupported", [])
    assert discover("FENa", None, 3) == ("specialist_disabled", [])
    assert discover("Framingham", None, 3) == ("ambiguous", [])
    assert discover("weekly weight rolling average", None, 3)[1][0].slug == "weight-trend"


@pytest.mark.parametrize("layout", ["compact", "search"])
@pytest.mark.parametrize("expanded", [False, True])
def test_upfront_index(layout, expanded):
    from biomathkit.quantities import NUTRIENTS

    async def verify():
        async with Client(build_mcp(layout, include_specialist=expanded)) as client:
            tools = {t.name: t for t in await client.list_tools()}
            assert len(tools) == (5 if layout == "compact" else 2)
            schema = tools["calculate"].model_dump(mode="json", by_alias=True)["inputSchema"]
            ids = schema["properties"]["calculator"]["examples"]
            assert ids == sorted(catalog(include_specialist=expanded))
            instructions = client.instructions or client.initialize_result.instructions
            assert [
                s.split(" — ")[0]
                for s in instructions.split("Available calculator IDs:\n")[-1].splitlines()
            ] == ids
            for slug in ("food-portion", "nutrient-density", "dietary-change", "nutrient-gaps"):
                result = await client.call_tool("find_calculator", {"query": slug})
                match = result.structured_content["matches"][0]
                assert match["calculator"] == slug and set(match["nutrient_ids"]) == NUTRIENTS.keys()
                assert "energy_kcal" in match["input_guidance"]
                brief = await client.call_tool(
                    "find_calculator", {"query": slug, "include_schema": False}
                )
                assert "nutrient_ids" not in brief.structured_content["matches"][0]
            valid = await client.call_tool("find_calculator", {"query": "daily-intake"})
            assert "mg_kg_day" in valid.structured_content["matches"][0]["input_guidance"]
            bad = await client.call_tool(
                "calculate",
                dict(
                    calculator="food-portion",
                    inputs={"weight_g": 150, "basis": "per_100g", "nutrients": {"energy": 20}},
                ),
                raise_on_error=False,
            )
            assert bad.is_error

    asyncio.run(verify())


def test_compact_optimizer_discovery():
    async def verify():
        async with Client(build_mcp("compact")) as client:
            instructions = client.instructions or client.initialize_result.instructions
            assert "diet-optimization — choose cheapest" in instructions
            query = "What is the cheapest lunch meeting all my nutrition targets?"
            result = await client.call_tool("find_calculator", {"query": query})
            assert not result.structured_content["stop"]
            (match,) = result.structured_content["matches"]
            assert match["calculator"] == "diet-optimization"
            assert match["tool"] == "calculate"
            for field in ("cost_per_100g", "increment_g", "min_g", "max_g", "optimization extra"):
                assert field in match["input_guidance"]
            rules = dict(protein_g=dict(minimum=20))
            options = [
                dict(id="a", cost_per_100g=1, nutrients=dict(protein_g=16), max_g=150, increment_g=50),
                dict(id="b", cost_per_100g=3, nutrients=dict(protein_g=20), max_g=150, increment_g=50),
            ]
            for foods, cost in [(options, 1.5), (options[1:], 3)]:
                response = await client.call_tool(
                    match["tool"], {**match["selectors"], "inputs": dict(candidates=foods, limits=rules)}
                )
                assert response.structured_content["result"]["cost"] == cost

    asyncio.run(verify())
