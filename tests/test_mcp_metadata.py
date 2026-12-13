"""Registry preparation must not silently change the launch command or claim ownership."""

import json

import pytest

from scripts import mcp_registry as registry


def test_registry_and_clients_agree():
    version = registry.validate()
    server = registry.read("server.json")
    launch = registry.read("plugin/mcp.json")["mcpServers"]["biomathkit"]
    args = registry.check(version, server, launch)
    assert args[-2:] == ["biomathkit==" + version, "mcp"]
    with pytest.raises(ValueError, match="commands differ"):
        registry.check(version, server, dict(launch, args=args[2:]))
    with pytest.raises(ValueError, match="version"):
        registry.check("0.0.0", server, launch)
    with pytest.raises(ValueError, match="remote"):
        registry.check(version, dict(server, remotes=[{"url": "https://example.invalid"}]), launch)


def test_pypi_proof_checks_the_released_readme(monkeypatch):
    version = registry.validate()
    info = dict(name="biomathkit", version=version, provides_extra=["mcp"], description="BioMathKit")
    monkeypatch.setattr(registry, "get", lambda url: {"info": info})
    with pytest.raises(ValueError, match="ownership"):
        registry.check_pypi(version)
    info["description"] += "\n" + registry.MARKER
    registry.check_pypi(version)


def test_desktop_json_and_agent_config():
    guide = (registry.ROOT / "docs/mcp.md").read_text(encoding="utf-8")
    blocks = [json.loads(b.split("```", 1)[0]) for b in guide.split("```json\n")[1:]]
    mac, windows, grok = [v["mcpServers"]["biomathkit"] for v in blocks if "mcpServers" in v]
    assert mac["args"] == windows["args"] == ["mcp"]
    assert grok == {"command": "biomathkit", "args": ["mcp"]}
    assert mac["command"].endswith("/biomathkit")
    assert windows["command"].endswith(r"\biomathkit.exe")
    assert registry.read(".claude-plugin/marketplace.json")["name"] == "biomathkit"
