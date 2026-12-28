"""Render explicitly selected guides as HTML. No checkout or API needed at runtime."""

import argparse
import html
import json
import os
import shutil
from pathlib import Path
from urllib.parse import urlsplit

import markdown
from bs4 import BeautifulSoup

from scripts.pages_ui import CONTROLS, WEBSITE, guide_controls, write_explorer

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"
REPO = "https://github.com/tar1na/biomathkit"
GUIDES = [
    "api",
    "calculators",
    "benchmark",
    "references",
    "usage",
    "examples",
    "mcp",
    "operations",
    "prevention",
    "methods",
    "laboratory",
    "audit",
    "nutrients",
    "retention",
    "verification",
    "legacy-methods",
    "release-notes",
]
EXTERNAL = {
    "README.md": "start",
    "CHANGELOG.md": "changelog",
    "THIRD_PARTY.md": "sources",
    "SECURITY.md": "security",
    "deploy/README.md": "deploy",
    "CONTRIBUTING.md": "contributing",
}
ASSETS = [
    *CONTROLS,
    "app.js",
    "clipboard.js",
    "style.css",
    "catalog.js",
    "benchmark-explorer.html",
    "evidence.json",
    "openapi.json",
    "wordmark.svg",
    "favicon.svg",
    "brand/favicon.png",
    "brand/wordmark-dark.svg",
    "brand/wordmark-light.svg",
    "brand/social.png",
    "brand/example-chat.svg",
    "brand/example-ldl.svg",
    "brand/example-meal.svg",
    "brand/example-sleep.svg",
]
MENU = {
    "index": "Explorer",
    "start": "Quick start",
    "usage": "Usage",
    "examples": "Examples",
    "calculators": "Calculators",
    "benchmark": "AI benchmark",
    "api": "HTTP API",
    "mcp": "MCP",
    "prevention": "Prevention",
    "methods": "Methods",
    "laboratory": "Lab results",
    "audit": "Food",
    "verification": "Checks",
    "references": "Sources",
    "operations": "Operations",
    "deploy": "Deploy",
    "release-notes": "Releases",
}


def render(dest):
    if dest.exists() and any(dest.iterdir()):
        raise ValueError("Choose an empty output directory to avoid stale site assets")
    dest.mkdir(parents=True, exist_ok=True)
    for f in ASSETS:
        (dest / f).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(DOC / f, dest / f)
    files = {DOC / (n + ".md"): dest / (n + ".html") for n in GUIDES}
    files.update({ROOT / f: dest / (name + ".html") for f, name in EXTERNAL.items()})
    files.update({p: dest / "api" / (p.stem + ".html") for p in (DOC / "api").glob("*.md")})
    for src, page in files.items():
        page.parent.mkdir(exist_ok=True, parents=True)
        base = os.path.relpath(dest, page.parent) + "/"
        body = BeautifulSoup(
            markdown.markdown(
                src.read_text().replace("<details>", '<details markdown="1">'),
                extensions=["tables", "fenced_code", "toc", "md_in_html"],
            ),
            "html.parser",
        )
        for tag in body.select("a[href], img[src], source[srcset]"):
            attr = {"a": "href", "img": "src", "source": "srcset"}[tag.name]
            link = urlsplit(tag[attr])
            if tag.name == "a" and link.scheme in ("https", "http"):
                tag["target"] = "_blank"
                tag["rel"] = "noopener noreferrer"
            if link.scheme or not link.path:
                continue
            local = (src.parent / link.path).resolve()
            if local in files:
                href = os.path.relpath(files[local], page.parent)
            elif local == DOC / "index.html" or local in [DOC / n for n in ASSETS]:
                href = base + local.relative_to(DOC).as_posix()
            else:
                if not local.exists():
                    raise ValueError(f"Broken link in {src}: {link.path}")
                href = (
                    REPO
                    + ("/tree/" if local.is_dir() else "/blob/")
                    + "main/"
                    + local.relative_to(ROOT).as_posix()
                )
            tag[attr] = href + ("#" + link.fragment if link.fragment else "")
        # Keep the illustrated tour usable under the project prefix and offline.
        for anchor in body.select('a[href^="https://tar1na.github.io/biomathkit/#"]'):
            anchor["href"] = base + "index.html#" + urlsplit(anchor["href"]).fragment
            anchor.attrs.pop("target", None)
        title = html.escape(body.h1.get_text(strip=True) if body.h1 else "Getting started")
        menu = "".join(f'<a href="{base}{name}.html">{caption}</a>' for name, caption in MENU.items())
        page.write_text(
            guide_controls(
                f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · BioMathKit</title>
<link rel="icon" href="{base}favicon.svg"><link rel="stylesheet" href="{base}style.css"></head>
<body><a class="skip" href="#guide">Skip navigation</a><header><a href="{base}index.html"><img src="{base}wordmark.svg" width="209" alt="BioMathKit"></a>
<nav>{WEBSITE}<a href="{base}openapi.json">OpenAPI</a><a href="{REPO}">GitHub</a></nav></header>
<main id="guide" class="guide"><nav class="menu">{menu}</nav>{body}</main></body></html>''',
                base,
            )
        )
    write_explorer(dest)
    (dest / ".nojekyll").touch()
    validate(dest)


def validate(dest):
    pages = {f.resolve(): BeautifulSoup(f.read_text(), "html.parser") for f in dest.rglob("*.html")}
    for page, soup in pages.items():
        for tag in soup.select("[href],[src],[srcset]"):
            link = urlsplit(tag.get("href") or tag.get("src") or tag.get("srcset"))
            if link.scheme:
                continue
            target = (page.parent / link.path).resolve() if link.path else page
            if not target.is_file() or not target.is_relative_to(dest.resolve()):
                raise ValueError((page, link))
            if (
                link.fragment
                and target.name != "index.html"
                and not pages[target].find(id=link.fragment)
            ):
                if target.name == "benchmark-explorer.html":
                    payload = json.loads(pages[target].select_one("#data").string)
                    if any(q["id"] == link.fragment for q in payload["questions"]):
                        continue
                raise ValueError((page, link.fragment))
    print(f"Validated local links in {len(pages)} pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    render(parser.parse_args().destination)
