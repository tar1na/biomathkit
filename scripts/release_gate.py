"""Block stable publishing until the reviewed version and recorded decisions agree."""

import json
import re
import sys
import tomllib
from pathlib import Path

CHECKS = set(
    "original_code_and_agpl scientific_review who_growth cdc_growth aap_blood_pressure health_canada_references ada_and_findrisc nice_guidance martin_hopkins nutrition_and_lifestyle".split()
)


def still_present(key):
    manifest = json.loads(Path("biomathkit/datasets/manifest.json").read_text())
    refs = {
        r
        for group in json.loads(
            Path("docs/catalog.js")
            .read_text()
            .removeprefix("const catalog = ")
            .strip()
            .removesuffix(";")
        )["methods"]
        for r in group["references"]
    }
    table_names = {
        "who_growth": set("bfa bmi hc hfa len wei wfa wfh wfl".split()),
        "cdc_growth": {"cdc"},
        "health_canada_references": {"dri"},
        "aap_blood_pressure": {"aap"},
    }
    reference_ids = {
        "nutrition_and_lifestyle": {"usda-portion", "hei-2020", "sri-2017", "cost-diet"},
        "nice_guidance": {"nice-ng246"},
        "ada_and_findrisc": {"ada-risk", "findrisc-form"},
        "martin_hopkins": {"martin-2013"},
        "health_canada_references": {"dri-tables", "dri-energy-2023"},
        "cdc_growth": {"cdc-2022"},
        "aap_blood_pressure": {"aap-2017"},
        "who_growth": {"who-2006", "who-2007"},
    }
    return bool(reference_ids[key] & refs) or any(
        name + ".json" in manifest or Path("biomathkit/datasets", name + ".json").exists()
        for name in table_names.get(key, set())
    )


def distribution_issues():
    root = Path("biomathkit/datasets")
    allowed = {"manifest.json", "cdc.json", "retention.json"}
    files = {f.name for f in root.iterdir() if f.name != "__pycache__"}
    if files != allowed or any((root / name).is_symlink() for name in allowed):
        return [
            "The release must include only the manifest, CDC coefficients and USDA retention factors"
        ]
    return []


def blockers(tag, version, record, *, preview=False):
    reasons = distribution_issues()
    if preview:
        if tag != "v2.0.0rc2" or version != tag[1:] or record.get("channel") != "prerelease":
            reasons.append("Preview publication is restricted to the reviewed candidate")
    elif tag != "v" + version or not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        reasons.append("A stable vX.Y.Z tag must match the package")
    if record.get("version") != version:
        reasons.append("Release reviews must name this exact version")
    entries = record.get("review", {})
    for k in sorted(CHECKS):
        entry = entries.get(k)
        # Only the explicitly identified research preview can show an open scientific review.
        if (
            preview
            and k == "scientific_review"
            and isinstance(entry, dict)
            and entry.get("decision") == "pending"
            and isinstance(entry.get("evidence"), str)
            and entry["evidence"].strip()
            and "independent scientific review" in Path("README.md").read_text()
        ):
            continue
        # Explicit version-specific owner decisions. Data reviews always apply.
        if (
            k == "scientific_review"
            and isinstance(entry, dict)
            and entry.get("decision") == "waived"
            and version == entry.get("version")
            and version in {"1.0.0", "2.0.0", "2.0.1", "2.0.2", "2.5.0", "2.6.0", "2.6.1"}
            and not preview
            and entry.get("reviewer") == "Teemu Arina"
            and isinstance(entry.get("evidence"), str)
            and entry["evidence"].strip()
        ):
            continue
        if (
            not isinstance(entry, dict)
            or entry.get("decision") not in ("cleared", "excluded")
            or not all(
                isinstance(entry.get(f), str) and entry[f].strip() for f in ("reviewer", "evidence")
            )
        ):
            reasons.append(f"Review pending for {k}")
        elif entry["decision"] == "excluded" and k in ("scientific_review", "original_code_and_agpl"):
            reasons.append(f"Cannot omit {k}")
        elif entry["decision"] == "excluded" and still_present(k):
            reasons.append(f"Excluded material remains in the release for {k}")
    return reasons


if __name__ == "__main__":
    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    issues = blockers(
        sys.argv[1],
        version,
        json.loads(Path("release-review.json").read_text()),
        preview=sys.argv[2:] == ["--preview"],
    )
    if issues:
        sys.exit("\n".join(issues))
