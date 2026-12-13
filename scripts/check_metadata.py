"""Fail if project metadata or the PyPI description loses release links."""

import re
import sys
import tarfile
import tomllib
import zipfile
from email.parser import BytesParser
from pathlib import Path

from bs4 import BeautifulSoup
from readme_renderer.markdown import render

dist = Path(sys.argv[1])
project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
version = project["version"]
wheel = dist / f"biomathkit-{version}-py3-none-any.whl"
sdist = dist / f"biomathkit-{version}.tar.gz"
with zipfile.ZipFile(wheel) as z, tarfile.open(sdist) as t:
    for source in (z.namelist(), t.getnames()):
        assert {Path(f).name for f in source if "biomathkit/datasets/" in f and f.endswith(".json")} == {
            "manifest.json",
            "cdc.json",
            "retention.json",
        }
        assert not any(
            "/.git/" in f
            or "/secrets/" in f
            or "rc2-research" in f
            or "/node_modules/" in f
            or "/.env" in f
            and not f.endswith(".env.example")
            for f in source
        )
    for payload in [
        z.read(f"biomathkit-{version}.dist-info/METADATA"),
        t.extractfile(f"biomathkit-{version}/PKG-INFO").read(),
    ]:
        meta = BytesParser().parsebytes(payload)
        assert meta["Name"] == "biomathkit" and meta["Version"] == version
        assert set(meta.get_all("Provides-Extra")) == {"api", "mcp", "optimization"}
        assert meta["License-Expression"] == "AGPL-3.0-only"
        desc = meta.get_payload(decode=True).decode("utf-8")
        assert "<!-- mcp-name: io.github.tar1na/biomathkit -->" in desc.splitlines()
        assert "raw.githubusercontent.com/tar1na/biomathkit/" in desc
        assert "https://github.com/tar1na/biomathkit/blob/main/docs/api.md" in desc
        assert not re.search(r"\]\((?!https?://|#)", desc)
        assert "<picture>" not in desc
        rendered = BeautifulSoup(render(desc), "html.parser")
        assert rendered.select_one('img[alt="BioMathKit"]')["src"].endswith(
            "/docs/brand/wordmark-light.png"
        )
        assert rendered.select_one('a[href$="/docs/api.md"]')
        assert len(rendered.select("table")) >= 1
        assert all(
            a["href"].startswith(("https://", "http://", "#")) for a in rendered.select("a[href]")
        )
        assert len(meta.get_all("Project-URL")) >= 4
print("Wheel and sdist metadata verified", version)
