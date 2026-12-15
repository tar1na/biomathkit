"""Client configuration and the separate stable Desktop extension."""

import hashlib
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path
from zipfile import ZipFile

import pytest

from biomathkit import __version__
from biomathkit import install as setup
from scripts.mcpb import build


@pytest.fixture
def home(tmp_path, monkeypatch):
    sandbox = tmp_path / "fake home"
    sandbox.mkdir()
    for name in (
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "XDG_CONFIG_HOME",
        "CLAUDE_CONFIG_DIR",
        "CODEX_HOME",
        "GROK_HOME",
    ):
        monkeypatch.setenv(name, str(sandbox))
    return sandbox


@pytest.mark.parametrize("client", setup.CLIENTS)
def test_preserve_and_repeat(home, client):
    path = setup.config_path(client)
    assert path.is_relative_to(home)
    assert str(path) in setup.install(client, "compact", True)
    assert not list(home.iterdir())
    path.parent.mkdir(parents=True, exist_ok=True)
    toml = path.suffix == ".toml"
    before = (
        b'# other settings\n[mcp_servers.other]\ncommand="keep"\n'
        if toml
        else b'{"language":"fr","mcpServers":{"other":{"command":"keep"}}}'
    )
    path.write_bytes(before)
    assert "backup" in setup.install(client, "compact", False)
    after = path.read_bytes()
    data = tomllib.loads(after.decode()) if toml else json.loads(after)
    if toml:
        assert after.startswith(before)
    else:
        assert data["language"] == "fr"
    servers = data["mcp_servers" if toml else "mcpServers"]
    assert servers["other"] == {"command": "keep"}
    entry = servers["biomathkit"]
    assert Path(entry["command"]).is_absolute()
    assert entry["args"] == ["mcp", "--mode", "compact"]
    if client == "claude-code":
        assert entry["type"] == "stdio"
    assert "already" in setup.install(client, "compact", False)
    with pytest.raises(setup.InstallError, match="different"):
        setup.install(client, "full", False)
    assert path.read_bytes() == after
    (backup,) = path.parent.glob("*.bak")
    assert backup.read_bytes() == before
    if os.name != "nt":
        assert not backup.stat().st_mode & 0o077


@pytest.mark.parametrize(
    "bad",
    [
        b"not-json-also-secret",
        b'{"mcpServers":[]}',
        b'{"mcpServers":{},"mcpServers":{}}',
        b'{"mcpServers":{"biomathkit":{"command":"secret"}}}',
    ],
)
def test_bad_input(home, bad):
    path = setup.config_path("claude-code")
    path.write_bytes(bad)
    with pytest.raises(setup.InstallError) as error:
        setup.install("claude-code", "grouped", False)
    assert "secret" not in str(error.value)
    assert list(home.iterdir()) == [path] and path.read_bytes() == bad


def test_desktop_paths(home, monkeypatch):
    for platform, expected in [
        ("win32", "Claude"),
        ("darwin", "Library/Application Support/Claude"),
        ("linux", "Claude"),
    ]:
        monkeypatch.setattr(sys, "platform", platform)
        assert setup.config_path("claude-desktop") == home / expected / "claude_desktop_config.json"


def test_invalid_toml_and_symlinks(home):
    path = setup.config_path("codex")
    path.write_text("mcp_servers = {}")
    with pytest.raises(setup.InstallError):
        setup.install("codex", "full", False)
    assert path.read_text() == "mcp_servers = {}"
    if os.name != "nt":
        path.unlink()
        path.symlink_to(home / "elsewhere")
        with pytest.raises(setup.InstallError):
            setup.install("codex", "full", False)
        assert not (home / "elsewhere").exists()


def test_cli_registration(home):
    cli = Path(sys.executable).with_name("biomathkit.exe" if os.name == "nt" else "biomathkit")
    path = setup.config_path("claude-desktop")
    command = [cli, "install", "claude-desktop"]
    assert b"Would register" in subprocess.check_output([*command, "--dry-run"])
    assert not path.exists()
    subprocess.run(command, check=True)
    entry = json.loads(path.read_bytes())["mcpServers"]["biomathkit"]
    assert Path(entry["command"]).samefile(cli)
    assert entry["args"] == ["mcp"]


def test_extension(tmp_path):
    wheel = tmp_path / f"biomathkit-{__version__}-py3-none-any.whl"
    meta = f"biomathkit-{__version__}.dist-info/METADATA"
    with ZipFile(wheel, "w") as w:
        w.writestr(meta, f"Name: biomathkit\nVersion: {__version__}\n")
        w.writestr("biomathkit/mcp.py", b"# test\r\n")
    archive = build(tmp_path)
    assert (
        archive.with_suffix(".mcpb.sha256").read_text().split()[0]
        == hashlib.sha256(archive.read_bytes()).hexdigest()
    )
    assert build(tmp_path / "repeat", wheel=wheel).read_bytes() == archive.read_bytes()
    with ZipFile(archive) as z:
        assert z.read("biomathkit/mcp.py") == b"# test\r\n"
        assert set(z.namelist()) == {
            meta,
            "biomathkit/mcp.py",
            "LICENSE",
            "icon.png",
            "manifest.json",
            "server.py",
            "pyproject.toml",
            "uv.lock",
        }
        manifest = json.loads(z.read("manifest.json"))
        assert manifest["manifest_version"] == "0.4"
        assert manifest["server"]["type"] == "uv"
        assert manifest["server"]["entry_point"] in z.namelist()
        assert manifest["server"]["mcp_config"]["args"] == [
            "run",
            "--directory",
            "${__dirname}",
            "--frozen",
            "server.py",
        ]
        packages = tomllib.loads(z.read("uv.lock").decode())["package"]
        assert manifest["version"] == __version__
        assert {p["name"] for p in packages}.issuperset(
            {"fastmcp", "tzdata", "pydantic", "scipy", "numpy"}
        )
        assert all(p["name"] != "biomathkit" for p in packages)
    with ZipFile(wheel, "a") as w:
        w.writestr("biomathkit/../unexpected", b"")
    with pytest.raises(ValueError, match="Unexpected wheel entry"):
        build(tmp_path)
