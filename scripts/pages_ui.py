"""Install presentation-only updates on a checksummed, matching v2 site."""

import argparse
import shutil
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"
CONTROLS = ["controls.js", "controls.css", "controls-licenses.txt"]
WEBSITE = '<a class="website" href="https://biomathkit.com/">Website ↗</a>'


def write_explorer(dest):
    index = (
        (DOC / "index.html")
        .read_text()
        .replace("<body>", '<body data-pages="true">')
        .replace('href="usage.md" id="start"', 'href="start.html#quick-start" id="start"')
        .replace('.md">', '.html">')
    )
    (dest / "index.html").write_text(index)


def refresh(dest, tag):
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    if tag != "v" + version or not tag.startswith("v2."):
        raise ValueError("The documentation checkout must match the released v2 tag")
    for name in ("catalog.js", "openapi.json", "evidence.json"):
        if (dest / name).read_bytes() != (DOC / name).read_bytes():
            raise ValueError(f"Released reference differs: {name}")
    for page in [*dest.glob("*.html"), *dest.glob("api/*.html")]:
        if page.name == "index.html":
            continue
        text = page.read_text()
        if WEBSITE not in text:
            marker = "<nav><a href="
            if text.count(marker) != 1:
                raise ValueError(f"Unrecognized guide header in {page}")
            page.write_text(text.replace(marker, "<nav>" + WEBSITE + "<a href="))
    for name in ["app.js", "style.css", *CONTROLS]:
        shutil.copyfile(DOC / name, dest / name)
    write_explorer(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("tag")
    args = parser.parse_args()
    refresh(args.site, args.tag)
