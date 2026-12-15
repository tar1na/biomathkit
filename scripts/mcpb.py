"""Package the staged universal wheel and locked MCP runtime for Claude Desktop."""

import argparse
import hashlib
import json
import tomllib
from email.parser import BytesParser
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "desktop"


def build(destination: Path, *, wheel: Path | None = None) -> Path:
    manifest = json.loads((SOURCE / "manifest.json").read_bytes())
    version = manifest["version"]
    project = tomllib.loads((SOURCE / "pyproject.toml").read_text())["project"]
    package = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    if version != project["version"] or version != package["version"]:
        raise ValueError("Manifest, launcher and package must agree")
    dependencies = {
        d.split(";")[0]
        for d in (
            package["dependencies"]
            + package["optional-dependencies"]["mcp"]
            + package["optional-dependencies"]["optimization"]
        )
    }
    if dependencies != set(project["dependencies"]):
        raise ValueError("Desktop dependencies differ from the MCP and optimization runtime")
    wheel = wheel or destination / f"biomathkit-{version}-py3-none-any.whl"
    prefix = f"biomathkit-{version}.dist-info/"
    with ZipFile(wheel) as distribution:
        metadata = BytesParser().parsebytes(distribution.read(prefix + "METADATA"))
        if metadata["Name"] != "biomathkit" or metadata["Version"] != version:
            raise ValueError("Wheel does not match the manifest")
        contents = {}
        for name in distribution.namelist():
            if (
                not name.startswith(("biomathkit/", prefix))
                or ".." in PurePosixPath(name).parts
                or "\\" in name
                or name in contents
            ):
                raise ValueError("Unexpected wheel entry")
            contents[name] = distribution.read(name)
        if "biomathkit/mcp.py" not in contents:
            raise ValueError("Missing MCP server")
    destination.mkdir(parents=True, exist_ok=True)
    artifact = destination / f"biomathkit-{version}.mcpb"
    files = {name: SOURCE / name for name in ("manifest.json", "pyproject.toml", "uv.lock", "server.py")}
    files.update({"icon.png": ROOT / "docs/brand/symbol-light.png", "LICENSE": ROOT / "LICENSE"})
    with ZipFile(artifact, "w") as archive:
        # Keep the wheel contents byte-identical, including RECORD and license files.
        for name, path in files.items():
            raw = path.read_bytes()
            contents[name] = raw if name == "icon.png" else raw.replace(b"\r\n", b"\n")
        for name, data in sorted(contents.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    artifact.with_suffix(".mcpb.sha256").write_bytes(f"{digest}  {artifact.name}\n".encode())
    return artifact


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    print(build(parser.parse_args().destination))
