"""Build the standalone Claude Desktop launcher for the published stable release."""

import argparse
import hashlib
import json
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "desktop"


def build(destination: Path) -> Path:
    manifest = json.loads((SOURCE / "manifest.json").read_bytes())
    version = manifest["version"]
    project = tomllib.loads((SOURCE / "pyproject.toml").read_text())["project"]
    if version != project["version"] or f"biomathkit[mcp]=={version}" not in project["dependencies"]:
        raise ValueError("Manifest and stable package must agree")
    destination.mkdir(parents=True, exist_ok=True)
    artifact = destination / f"biomathkit-{version}.mcpb"
    files = {name: SOURCE / name for name in ("manifest.json", "pyproject.toml", "uv.lock", "server.py")}
    files.update({"icon.png": ROOT / "docs/brand/symbol-light.png", "LICENSE": ROOT / "LICENSE"})
    with ZipFile(artifact, "w") as archive:
        for name, path in files.items():
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            data = path.read_bytes()
            if name != "icon.png":
                data = data.replace(b"\r\n", b"\n")
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    artifact.with_suffix(".mcpb.sha256").write_bytes(f"{digest}  {artifact.name}\n".encode())
    return artifact


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    print(build(parser.parse_args().destination))
