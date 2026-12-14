import json
import tomllib
from pathlib import Path

from scripts.release_gate import CHECKS, blockers
from scripts.snapshot import export


def test_gate():
    v = "1.0.0"
    record = dict(
        version=v,
        review={k: dict(reviewer="test", evidence="fixture", decision="cleared") for k in CHECKS},
    )
    assert not blockers("v" + v, v, record)
    record["review"]["who_growth"]["decision"] = "excluded"
    assert blockers("v" + v, v, record)
    record["review"]["who_growth"]["decision"] = "cleared"
    assert blockers("v1.0.0rc3", v, record)
    assert blockers("v" + v, v, dict(version=v, review={}))
    record["review"]["scientific_review"]["decision"] = "excluded"
    assert blockers("v" + v, v, record)
    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    if "rc" in version:
        assert blockers("v" + version, version, json.loads(Path("release-review.json").read_text()))


def test_snapshot(tmp_path):
    tree = tmp_path / "review"
    export(tree)
    assert {f.name for f in (tree / "biomathkit/datasets").iterdir()} == {
        "manifest.json",
        "cdc.json",
        "retention.json",
    }
    assert (tree / "docs/api.md").is_file()
    assert (tree / ".github/workflows/check.yml").is_file()
    assert (tree / "tests/test_reference.py").is_file()
    if Path("benchmarks/calculations").is_dir():
        for name in ("test_benchmark.py", "trials.jsonl", "additional.jsonl"):
            assert (tree / "benchmarks/calculations" / name).is_file()
    assert (tree / "docs/brand/wordmark-dark.svg").is_file()
    assert not any(
        (tree / name).exists()
        for name in ["dist", ".env", ".git", ".venv", "secrets", "scripts/sdk-smoke/node_modules"]
    )


def test_https_reserves_distinct_addresses():
    from ipaddress import ip_address, ip_network

    from scripts.deployment import render

    config = render("https", "biomathkit:ci")
    subnet = ip_network(config["networks"]["backend"]["ipam"]["config"][0]["subnet"])
    api = config["services"]["biomathkit"]
    proxy = config["services"]["proxy"]
    trusted = proxy["networks"]["backend"]["ipv4_address"]
    backend = api["networks"]["backend"]["ipv4_address"]
    assert ip_address(trusted) in subnet and ip_address(backend) in subnet
    assert trusted != backend
    assert api["environment"]["BIOMATHKIT_TRUSTED_PROXIES"] == trusted
    assert "ports" not in api
    assert render("proxy", "biomathkit:ci")["services"]["biomathkit"]["networks"] == ["backend"]
    assert render("local", "biomathkit:ci")["services"]["biomathkit"]["ports"] == ["127.0.0.1:8000:8000"]


def test_publication_review():
    import yaml

    record = json.loads(Path("release-review.json").read_text())
    assert record["version"] == tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    assert CHECKS == set(record["review"])
    assert all(entry["evidence"].strip() for entry in record["review"].values())
    for name, job in [("pages", "site"), ("pypi", "publish")]:
        jobs = yaml.safe_load(Path(".github/workflows", name + ".yml").read_text())["jobs"]
        assert jobs[job]["needs"] == "review"
        assert jobs["review"]["uses"] == "./.github/workflows/review.yml"


def test_science_waiver_is_scoped_to_owner_and_exact_versions():
    reviews = {k: dict(reviewer="test", evidence="fixture", decision="cleared") for k in CHECKS}
    waiver = dict(reviewer="Teemu Arina", evidence="fixture", decision="waived", version="1.0.0")
    reviews["scientific_review"] = waiver
    record = dict(version="1.0.0", review=reviews)
    assert not blockers("v1.0.0", "1.0.0", record)
    for field in ("version", "reviewer", "evidence"):
        reviews["scientific_review"] = waiver | {field: ""}
        assert blockers("v1.0.0", "1.0.0", record)
    reviews["scientific_review"] = waiver
    reviews["who_growth"] = waiver
    assert blockers("v1.0.0", "1.0.0", record)
    reviews["who_growth"] = dict(reviewer="test", evidence="fixture", decision="cleared")
    record["version"] = "1.0.1"
    reviews["scientific_review"] = waiver | {"version": "1.0.1"}
    assert blockers("v1.0.1", "1.0.1", record)


def test_preview_policy():
    v = "2.0.0rc2"
    reviews = {k: dict(reviewer="test", evidence="fixture", decision="cleared") for k in CHECKS}
    reviews["scientific_review"] = dict(decision="pending", evidence="Under review")
    record = dict(version=v, channel="prerelease", review=reviews)
    assert not blockers("v" + v, v, record, preview=True)
    assert blockers("v" + v, v, record)
    assert blockers("v2.0.0", "2.0.0", record | {"version": "2.0.0"})
    assert blockers("v2.0.0", "2.0.0", record | {"version": "2.0.0"}, preview=True)
    assert blockers("v" + v, v, record | {"channel": "stable"}, preview=True)
    reviews["nutrition_and_lifestyle"]["decision"] = "pending"
    assert blockers("v" + v, v, record, preview=True)


def test_stable_v2_science_decision_cannot_waive_other_reviews():
    reviews = {k: dict(reviewer="test", evidence="fixture", decision="cleared") for k in CHECKS}
    reviews["scientific_review"] = dict(
        reviewer="Teemu Arina", evidence="fixture", decision="waived", version="2.0.0"
    )
    record = dict(version="2.0.0", review=reviews)
    assert not blockers("v2.0.0", "2.0.0", record)
    assert blockers("v2.0.1", "2.0.1", record | {"version": "2.0.1"})
    reviews["scientific_review"]["version"] = "2.0.1"
    assert not blockers("v2.0.1", "2.0.1", record | {"version": "2.0.1"})
    assert blockers("v2.0.2", "2.0.2", record | {"version": "2.0.2"})
    reviews["scientific_review"]["version"] = "2.0.2"
    assert not blockers("v2.0.2", "2.0.2", record | {"version": "2.0.2"})
    assert blockers("v2.5.0", "2.5.0", record | {"version": "2.5.0"})
    reviews["scientific_review"]["version"] = "2.5.0"
    assert not blockers("v2.5.0", "2.5.0", record | {"version": "2.5.0"})
    assert blockers("v2.6.0", "2.6.0", record | {"version": "2.6.0"})
    reviews["scientific_review"]["version"] = "2.6.0"
    assert not blockers("v2.6.0", "2.6.0", record | {"version": "2.6.0"})
    assert blockers("v2.6.1", "2.6.1", record | {"version": "2.6.1"})
    reviews["scientific_review"]["version"] = "2.6.1"
    assert not blockers("v2.6.1", "2.6.1", record | {"version": "2.6.1"})
    reviews["scientific_review"]["version"] = "2.6.2"
    assert blockers("v2.6.2", "2.6.2", record | {"version": "2.6.2"})
    assert blockers("v2.5.1", "2.5.1", record | {"version": "2.5.1"})
    reviews["scientific_review"]["version"] = "2.0.3"
    assert blockers("v2.0.3", "2.0.3", record | {"version": "2.0.3"})
    reviews["scientific_review"]["version"] = "2.0.0"
    reviews["nutrition_and_lifestyle"] = reviews["scientific_review"].copy()
    assert blockers("v2.0.0", "2.0.0", record)
