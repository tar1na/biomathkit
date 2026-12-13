"""Check release identity and launch arguments without signing in or publishing."""

import argparse
import json
import re
import tomllib
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
NAME = "io.github.tar1na/biomathkit"
REPO = "https://github.com/tar1na/biomathkit"
MARKER = f"<!-- mcp-name: {NAME} -->"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def check(version, server, launch):
    require(server["name"] == NAME, "Unexpected MCP namespace")
    require(server["repository"] == {"url": REPO, "source": "github"}, "Wrong repository")
    require(server["websiteUrl"] == "https://biomathkit.com/", "Wrong website")
    require(server["version"] == version, "Server version differs from the package")
    require("remotes" not in server, "No public remote endpoint is offered")
    (package,) = server["packages"]
    require(package["identifier"] == "biomathkit" and package["version"] == version, "Wrong package")
    require(
        package["registryType"] == "pypi" and package["registryBaseUrl"] == "https://pypi.org",
        "Use PyPI",
    )
    require(package["transport"] == {"type": "stdio"} and launch["type"] == "stdio", "Use local stdio")
    require(package["runtimeHint"] == launch["command"] == "uvx", "Use uvx")
    args = []
    for arg in package["runtimeArguments"]:
        require(arg["type"] == "named", "Expected named uvx argument")
        args.extend([arg["name"], arg["value"]])
    args.append("biomathkit==" + version)
    require(package["packageArguments"] == [{"type": "positional", "value": "mcp"}], "Expected mcp")
    args.append("mcp")
    require(args == launch["args"], "Plugin and registry commands differ")
    require(
        args[:4] == ["--python", "3.13", "--with", "biomathkit[mcp],tzdata"], "Check extras and Python"
    )
    return args


def validate():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    launch = read("plugin/mcp.json")["mcpServers"]["biomathkit"]
    check(version, read("server.json"), launch)
    for path in ["plugin/plugin.json", "plugin/.claude-plugin/plugin.json"]:
        manifest = read(path)
        require(manifest["version"] == version and manifest["name"] == "biomathkit", f"Check {path}")
        require(
            manifest["repository"] == REPO and manifest["license"] == "AGPL-3.0-only", f"Check {path}"
        )
    require(
        read("plugin/.claude-plugin/plugin.json")["mcpServers"] == "./mcp.json", "Invalid plugin config"
    )
    market = read(".claude-plugin/marketplace.json")
    require(
        market["plugins"][0]["source"] == "./plugin" and market["plugins"][0]["name"] == "biomathkit",
        "Wrong plugin directory",
    )
    require(read("glama.json")["maintainers"] == ["tar1na"], "Wrong Glama maintainer")
    require(
        MARKER in (ROOT / "README.md").read_text(encoding="utf-8").splitlines(),
        "Missing ownership marker",
    )
    return version


def get(url):
    with urlopen(url, timeout=30) as resp:
        return json.load(resp)


def check_pypi(version):
    info = get(f"https://pypi.org/pypi/biomathkit/{version}/json")["info"]
    require(info["version"] == version and info["name"] == "biomathkit", "Wrong distribution")
    require(
        MARKER in info["description"].splitlines(),
        "The released PyPI description lacks the MCP ownership marker",
    )
    require("mcp" in info["provides_extra"], "Missing MCP extra")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag")
    parser.add_argument("--pypi", action="store_true")
    parser.add_argument("--registry", action="store_true")
    args = parser.parse_args()
    version = validate()
    if args.tag:
        require(
            args.tag == "v" + version and re.fullmatch(r"\d+\.\d+\.\d+", version),
            "Expected matching stable tag",
        )
    if args.pypi:
        check_pypi(version)
    if args.registry:
        item = get(
            f"https://registry.modelcontextprotocol.io/v0.1/servers/{quote(NAME, safe='')}/versions/{version}"
        )
        check(version, item["server"], read("plugin/mcp.json")["mcpServers"]["biomathkit"])
    print("Validated", NAME, version)
