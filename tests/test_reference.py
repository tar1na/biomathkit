"""Check the published surfaces against real, isolated service responses."""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

from biomathkit import REGISTRY, __version__
from biomathkit.api import create_app
from biomathkit.config import Settings
from examples.cases import CASES, MODES
from scripts.site import render

ROOT = Path(__file__).parents[1]
DOC = ROOT / "docs"
SPEC = json.loads((DOC / "openapi.json").read_text())
CATALOG = json.loads(
    (DOC / "catalog.js").read_text().removeprefix("const catalog = ").strip().removesuffix(";")
)


def blocks(text, lang):
    return re.findall(r"^```" + lang + r"\n(.*?)\n```", text, re.S | re.M)


def test_shared_schema():
    api = create_app(Settings({"BIOMATHKIT_API_KEYS": "A" * 64}))
    assert api.openapi() == SPEC
    assert SPEC["info"]["version"] == __version__ == CATALOG["version"]
    assert set(SPEC["components"]["securitySchemes"]) == {"OperatorKey", "ClientKey"}
    guide = (DOC / "api.md").read_text()
    for path, operations in SPEC["paths"].items():
        for verb, op in operations.items():
            assert op.get("description"), path
            assert all(p.get("description") for p in op.get("parameters", []))
            assert f"{verb.upper()} `{path}`" in guide or f"`{verb.upper()} {path}`" in guide, path
            assert ("security" in op) == (verb == "post" or path == "/metrics")
            if verb == "post":
                assert {"401", "413", "415", "422", "429", "503"} <= op["responses"].keys()
                assert op["responses"]["422"]["content"]["application/json"]["schema"]["$ref"].endswith(
                    "/ApiError"
                )
    assert set(SPEC["paths"]["/metrics"]["get"]["responses"]["200"]["content"]) == {"text/plain"}
    for name, schema in SPEC["components"]["schemas"].items():
        for key, node in schema.get("properties", {}).items():
            assert node.get("description"), (name, key)


def test_markdown_and_catalog():
    methods = CATALOG["methods"]
    assert {m["id"] for m in methods} == set(CASES) == set(REGISTRY)
    assert sum(len(m["scenarios"]) for m in methods) == len(CASES) + len(MODES)
    for m in methods:
        slug = m["id"]
        text = (
            (DOC / "api" / (m["category"] + ".md"))
            .read_text()
            .split(f"\n## {slug}\n", 1)[1]
            .split("\n## ", 1)[0]
        )
        assert m["formula"] in text and m["limitations"] in text
        assert all("../references.md#" + k in text for k in m["references"])
        assert all(f"`{k}`" in text for k in m["requestSchema"]["properties"])
        for case in m["scenarios"]:
            assert case["examples"]["curl"] in text and case["examples"]["python"] in text
            assert case["response"] in [json.loads(b) for b in blocks(text, "json")]
            inputs = json.loads(case["examples"]["json"])
            expected = REGISTRY[slug].evaluate(REGISTRY[slug].request.model_validate(inputs))
            if slug == "dietary-reference":
                assert expected["result"]["values"]
                expected["result"]["values"] = {}
            assert case["response"] == expected
            Draft202012Validator(m["requestSchema"]).validate(inputs)
            Draft202012Validator(m["responseSchema"]).validate(case["response"])


def test_readme(capsys, tmp_path, monkeypatch):
    # Never point executable README examples at a developer's real client settings.
    for name in (
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "XDG_CONFIG_HOME",
        "CLAUDE_CONFIG_DIR",
        "CODEX_HOME",
        "GROK_HOME",
    ):
        monkeypatch.setenv(name, str(tmp_path))

    readme = (ROOT / "README.md").read_text() + (DOC / "examples.md").read_text()
    env = {"__name__": "__main__"}
    for block in blocks(readme, "python"):
        exec(compile(block, "README.md", "exec"), env)
    output = capsys.readouterr().out.splitlines()
    for label, expected in re.findall(
        r"^\| (Martin–Hopkins|Sampson–NIH|Friedewald) \| ([0-9.]+) \|$", readme, re.M
    ):
        key = label.lower().replace("–nih", "").replace("–", "-")
        assert any(
            line.startswith(key + " ") and float(line.split()[-1]) == float(expected) for line in output
        )
    assert "44.8" in output
    with TestClient(create_app(Settings({})), base_url="http://127.0.0.1:8000") as client:
        for block in blocks(readme, "sh"):
            for line in block.replace("\\\n", " ").splitlines():
                args = shlex.split(line)
                if not args:
                    continue
                if args[0] == "curl":
                    r = client.post(args[2], json=json.loads(args[args.index("-d") + 1]))
                    assert r.status_code == 200
                    if args[2].endswith("/bmi"):
                        assert r.json() == json.loads(blocks(readme, "json")[0])
                    elif args[2].endswith("/target-heart-rate"):
                        assert r.json()["result"]["zones"][1]["upper_bpm"] == 170.5
                    elif args[2].endswith("/batch"):
                        assert len(r.json()) == 2
                if args[0] == "biomathkit":
                    subprocess.run(
                        [Path(sys.executable).with_name("biomathkit"), *args[1:]],
                        check=True,
                        capture_output=True,
                    )
    records = json.loads(blocks((DOC / "mcp.md").read_text(), "json")[4])
    assert records["mcpServers"]["biomathkit"]["args"] == ["mcp"]


def test_pages(tmp_path):
    render(tmp_path / "biomathkit")
    assert not list(tmp_path.rglob("*.py"))
    root = tmp_path / "biomathkit"
    index = (root / "index.html").read_text()
    assert "api.html" in index and "controls.js" in index and "controls.css" in index
    for page in root.rglob("*.html"):
        assert 'href="https://biomathkit.com/"' in page.read_text().split("</header>")[0], page


def test_pages_interface_refresh(tmp_path):
    import tomllib

    from scripts.pages_ui import WEBSITE, refresh

    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    tag = "v" + version
    for name in ("catalog.js", "openapi.json", "evidence.json"):
        (tmp_path / name).write_bytes((ROOT / "docs" / name).read_bytes())
    guide = tmp_path / "api.html"
    body = '<nav><a href="openapi.json">OpenAPI</a></nav><main>Original text</main>'
    guide.write_text(body)
    mcp = tmp_path / "mcp.html"
    mcp.write_text(
        '<head></head><nav><a href="openapi.json">OpenAPI</a></nav><main class="guide"><pre><code>command</code></pre></main>'
    )
    standalone = tmp_path / "benchmark-explorer.html"
    standalone.write_text("Standalone interactive report")
    refresh(tmp_path, tag)
    refresh(tmp_path, tag)
    assert mcp.read_text().count('src="./clipboard.js"') == 1
    assert (tmp_path / "clipboard.js").read_bytes() == (DOC / "clipboard.js").read_bytes()
    assert standalone.read_text() == "Standalone interactive report"
    assert guide.read_text().count(WEBSITE) == 1
    assert guide.read_text().replace(WEBSITE, "") == body
    assert (tmp_path / "controls.js").is_file()
    with pytest.raises(ValueError, match="match"):
        refresh(tmp_path, "v1.0.0")
    (tmp_path / "catalog.js").write_text("different")
    with pytest.raises(ValueError, match="catalog"):
        refresh(tmp_path, tag)


def test_optional_redis(monkeypatch):
    import os
    from uuid import uuid4

    url = os.getenv("TEST_REDIS_URL")
    if not url:
        pytest.skip("Set TEST_REDIS_URL to an isolated local Redis instance")
    key = uuid4().hex
    # Stay in one fixed minute even across a slow test run.
    import time
    from types import SimpleNamespace

    import biomathkit.security as security

    fixed = time.time()
    monkeypatch.setattr(security, "time", SimpleNamespace(time=lambda: fixed, monotonic=time.monotonic))
    cfg = Settings(
        {"BIOMATHKIT_RATE_LIMIT": "1", "BIOMATHKIT_API_KEYS": key, "BIOMATHKIT_REDIS_URL": url}
    )
    for status in [200, 429]:
        with TestClient(create_app(cfg), base_url="http://localhost") as c:
            assert c.get("/ready").status_code == 200
            assert (
                c.post(
                    "/v2/calculate/bmi", headers={"Authorization": "Bearer " + key}, json=CASES["bmi"][0]
                ).status_code
                == status
            )


def test_preventive_guide(capsys):
    from examples.cases import SPECIALIST_CASES

    for block in blocks((DOC / "prevention.md").read_text(), "python"):
        exec(compile(block, "prevention.md", "exec"), {})
    out = capsys.readouterr().out
    assert "'relative_percent': None" in out and out.endswith("1.0\n")
    evidence = json.loads((DOC / "evidence.json").read_text())
    assert evidence["specialist_methods"].keys() == SPECIALIST_CASES.keys()
    guide = (DOC / "api/specialist.md").read_text()
    examples = blocks(guide, "python")
    assert len(examples) == len(SPECIALIST_CASES)
    for block in examples:
        assert "include_specialist=True" in block
        exec(compile(block, "specialist.md", "exec"), {})
