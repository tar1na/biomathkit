"""Export an independent release-review tree. Never use a Git history clone as the public root."""

import argparse
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
files = """.gitignore .dockerignore .env.example README.md LICENSE THIRD_PARTY.md CONTRIBUTING.md
server.json glama.json .claude-plugin/marketplace.json plugin/plugin.json plugin/mcp.json
plugin/.claude-plugin/plugin.json plugin/.claude-plugin/icon.png plugin/README.md
.github/workflows/mcp-registry.yml .github/workflows/npm.yml
CHANGELOG.md SECURITY.md Dockerfile Makefile compose.yaml pyproject.toml uv.lock release-review.json
.github/dependabot.yml .github/PULL_REQUEST_TEMPLATE.md .github/ISSUE_TEMPLATE/bug.md
.github/ISSUE_TEMPLATE/calculation.md .github/workflows/check.yml .github/workflows/pypi.yml
.github/workflows/pages.yml .github/workflows/review.yml .github/workflows/retry.yml deploy/Caddyfile deploy/README.md scripts/sdk-smoke/package.json
scripts/sdk-smoke/package-lock.json scripts/sdk-smoke/tsconfig.json scripts/sdk-smoke/client.ts
biomathkit/py.typed biomathkit/datasets/manifest.json docs/app.js docs/evidence.json docs/catalog.js docs/style.css
docs/clipboard.js docs/controls.js docs/controls.css docs/controls-licenses.txt
docs/index.html docs/wordmark.svg docs/favicon.svg docs/openapi.json examples/client.ts""".split()
# Distribution archives omit benchmark data. A repository snapshot includes the replay suite.
if (root / "packages/client").is_dir():
    files.extend(
        f"packages/client/{name}"
        for name in (
            ".gitignore",
            "LICENSE",
            "README.md",
            "package.json",
            "package-lock.json",
            "tsconfig.json",
            "src/index.ts",
            "src/transport.ts",
            "src/types.ts",
            "src/wire.ts",
            "scripts/generate.mjs",
            "scripts/check-pack.mjs",
            "test/client.test.mjs",
            "test/integration.mjs",
            "test/reference.py",
            "test/tsconfig.json",
            "test/types.ts",
        )
    )
if (root / "benchmarks/calculations").is_dir():
    files.extend(
        f"benchmarks/calculations/{name}"
        for name in (
            "README.md",
            "cases.py",
            "evaluate.py",
            "additional.py",
            "protocol.json",
            "timeouts.json",
            "report.py",
            "test_benchmark.py",
            "trials.jsonl",
            "additional.jsonl",
            "results.md",
            "additional.md",
        )
    )
if (root / "skills/biomathkit").is_dir():
    files.extend(
        f"skills/biomathkit/{name}"
        for name in (
            "SKILL.md",
            "agents/openai.yaml",
            "references/units.md",
            "references/calculator-selection.md",
            "references/missing-values.md",
            "references/interpretation-limits.md",
            "examples/lipid-panel.md",
            "examples/nutrition.md",
            "examples/sleep.md",
        )
    )
patterns = [
    "benchmarks/__init__.py",
    "benchmarks/laboratory/*.py",
    "benchmarks/laboratory/README.md",
    "benchmarks/laboratory/skill-2.5.0.md",
    "benchmarks/preventive/*.py",
    "benchmarks/preventive/README.md",
    "benchmarks/preventive/report.html",
    "benchmarks/preventive/wellness.json",
    "benchmarks/preventive/wellness-v2.json",
    "benchmarks/preventive/wellness-v3.json",
    "benchmarks/preventive/data-sources.json",
    "benchmarks/preventive/DATA.md",
    "benchmarks/preventive/sources.json",
    "benchmarks/preventive/verification.json",
    "benchmarks/preventive/rules.tsv",
    "benchmarks/preventive/audit.csv",
    "benchmarks/preventive/AUDIT.md",
    "benchmarks/mcp/*.py",
    "benchmarks/wellness/*.py",
    "benchmarks/wellness/*.md",
    "benchmarks/wellness/*.json",
    "benchmarks/wellness/paired.jsonl",
    "benchmarks/mcp/README.md",
    "benchmarks/mcp/gemma.json",
    "benchmarks/mcp/gemma-2.6.1.jsonl",
    "benchmarks/mcp/cloud-2.6.1.jsonl",
    "benchmarks/laboratory/trials.jsonl",
    "docs/benchmark-explorer.html",
    "biomathkit/*.py",
    "biomathkit/calculators/*.py",
    "tests/test_*.py",
    "examples/*.py",
    "examples/agent-prompts.json",
    "examples/biomathkit-tour.ipynb",
    "licenses/*.txt",
    "docs/*.md",
    "docs/api/*.md",
    "docs/brand/*.png",
    "docs/brand/*.svg",
    "scripts/desktop/manifest.json",
    "scripts/desktop/pyproject.toml",
    "scripts/desktop/server.py",
    "scripts/desktop/uv.lock",
    "scripts/explorer/*.mjs",
    "scripts/explorer/*.tsx",
    "scripts/explorer/package*.json",
    "scripts/explorer/ui/*.tsx",
    "scripts/explorer/ui/utils.ts",
    "scripts/explorer/ui/LICENSE",
    "scripts/explorer/controls.css",
    "scripts/*.sh",
    "scripts/*.py",
]


def export(destination):
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError("Use a new empty destination")
    paths = set(files)
    for pattern in patterns:
        paths.update(p.relative_to(root).as_posix() for p in root.glob(pattern))
    paths.update({"biomathkit/datasets/cdc.json", "biomathkit/datasets/retention.json"})
    for name in sorted(paths):
        source = root / name
        if (
            not source.is_file()
            or source.resolve() != source
            or any(part.startswith(("_private", "tmp-", "temp-")) for part in source.parts)
        ):
            raise ValueError(name)
    for name in sorted(paths):
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, target)
    print(f"Copied {len(paths)} review files without private Git history")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    export(parser.parse_args().destination)
