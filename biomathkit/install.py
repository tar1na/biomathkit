"""Install a local stdio registration in one client's user settings."""

import json
import os
import sys
import tempfile
import tomllib
from decimal import Decimal
from importlib.util import find_spec
from pathlib import Path
from typing import Any

from .core import verify_data

CLIENTS = ("claude-desktop", "claude-code", "codex", "grok-build", "grok-build-desktop")


class InstallError(Exception):
    """A safe message, without config contents or credentials."""


def config_path(client: str) -> Path:
    home = Path.home()
    if client == "claude-desktop":
        if sys.platform == "darwin":
            folder = home / "Library/Application Support"
        elif sys.platform == "win32":
            folder = Path(os.getenv("APPDATA") or home / "AppData/Roaming")
        else:
            folder = Path(os.getenv("XDG_CONFIG_HOME") or home / ".config")
        return folder / "Claude/claude_desktop_config.json"
    if client == "claude-code":
        return Path(os.getenv("CLAUDE_CONFIG_DIR") or home) / ".claude.json"
    if client == "codex":
        return Path(os.getenv("CODEX_HOME") or home / ".codex") / "config.toml"
    if client == "grok-build":
        return Path(os.getenv("GROK_HOME") or home / ".grok") / "config.toml"
    if client == "grok-build-desktop":
        return home / ".cursor/mcp.json"
    raise InstallError("Unknown client")


def executable() -> Path:
    name = "biomathkit.exe" if os.name == "nt" else "biomathkit"
    current = Path(sys.argv[0]).absolute()
    # Preserve the stable uv tool link across upgrades.
    if current.name != name or not current.is_file():
        current = Path(sys.executable).with_name(name)
    if not current.is_file() or not os.access(current, os.X_OK):
        raise InstallError("No BioMathKit executable found. Install the CLI with the mcp extra.")
    return current


def _unique(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(items)
    if len(result) != len(items):
        raise InstallError("Duplicate JSON keys. Resolve them before installing.")
    return result


def _current(path: Path) -> bytes | None:
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise InstallError("Expected a regular settings file. Configure this client manually.")
    return path.read_bytes() if path.exists() else None


def _updated(text: str, entry: dict[str, Any], use_toml: bool) -> str | None:
    key = "mcp_servers" if use_toml else "mcpServers"
    try:
        if use_toml:
            data = tomllib.loads(text)
        else:
            data = json.loads(text or "{}", object_pairs_hook=_unique)
        if not isinstance(data, dict) or not isinstance(data.get(key, {}), dict):
            raise InstallError(f"Expected a settings object with an optional {key} object.")
        servers = data.setdefault(key, {})
        if "biomathkit" in servers:
            saved = servers["biomathkit"]
            if isinstance(saved, dict) and all(saved.get(k) == v for k, v in entry.items()):
                return None
            raise InstallError(
                "A different biomathkit registration exists. Review it before changing it."
            )
        if use_toml:
            # Append a table to preserve comments, formatting and unrelated settings.
            stanza = "\n".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in entry.items())
            updated = text + ("\n\n" if text else "") + f"[mcp_servers.biomathkit]\n{stanza}\n"
            servers["biomathkit"] = entry
            if tomllib.loads(updated) != data:
                raise InstallError("Cannot safely append the BioMathKit table.")
            return updated
        # Do not silently lose precision in unrelated settings when encoding JSON.
        original = json.loads(text or "{}", parse_float=Decimal)
        original.setdefault(key, {})["biomathkit"] = entry
        servers["biomathkit"] = entry
        updated = json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        if json.loads(updated, parse_float=Decimal) != original:
            raise InstallError("Cannot preserve existing JSON settings. Configure this client manually.")
        return updated
    except (ValueError, RecursionError) as exc:
        raise InstallError(
            "Cannot merge this settings file safely. Check its syntax or configure manually."
        ) from exc


def _save(path: Path, original: bytes | None, replacement: bytes) -> Path | None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    backup = None
    temp: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temp = Path(handle.name)
            handle.write(replacement)
        if original is not None:
            with tempfile.NamedTemporaryFile(
                dir=path.parent, prefix=path.name + ".", suffix=".bak", delete=False
            ) as handle:
                handle.write(original)
                backup = Path(handle.name)
            if _current(path) != original:
                raise InstallError(
                    "Settings changed during installation. Close the client and try again."
                )
            os.replace(temp, path)
        else:
            # Link atomically without overwriting a file another process just created.
            os.link(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
    return backup


def install(client: str, mode: str, dry_run: bool) -> str:
    if find_spec("fastmcp") is None:
        raise InstallError("Install BioMathKit with the mcp extra before connecting an AI client.")
    path = config_path(client)
    if not path.is_absolute():
        raise InstallError("The client configuration directory must be an absolute path.")
    command = executable()
    args = ["mcp"] if mode == "grouped" else ["mcp", "--mode", mode]
    entry: dict[str, Any] = dict(command=str(command), args=args)
    if client == "claude-code":
        entry["type"] = "stdio"
    try:
        verify_data()
        raw = _current(path)
        updated = _updated((raw or b"").decode("utf-8-sig"), entry, path.suffix == ".toml")
        if updated is None:
            return f"BioMathKit is already registered in {path}."
        if dry_run:
            return f"Would register BioMathKit in {path}\n{json.dumps(entry, ensure_ascii=False)}"
        backup = _save(path, raw, updated.encode("utf-8"))
    except (OSError, UnicodeError, RuntimeError) as exc:
        raise InstallError(
            f"Could not install BioMathKit at {path}. Check permissions, file encoding and biomathkit verify."
        ) from exc
    result = f"Registered BioMathKit in {path}."
    if backup is not None:
        result += f"\nPrivate backup saved to {backup}."
    return result + "\nRestart the client and check its MCP tools."
