from fastapi.testclient import TestClient

from biomathkit import REGISTRY
from biomathkit.api import create_app
from biomathkit.config import Settings


def test_local_source_and_endpoints(monkeypatch):
    monkeypatch.setenv("BIOMATHKIT_REVISION", "abc123")
    with TestClient(create_app(Settings({})), base_url="http://localhost") as c:
        for path in (
            "/",
            "/health",
            "/ready",
            "/version",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/v2/datasets",
            "/v2/references",
            "/v2/units",
        ):
            assert c.get(path).status_code == 200
        assert c.get("/source").json()["source"].endswith("abc123.tar.gz")
        assert c.get("/mcp/").status_code == 404
        assert c.get("/v2/calculators/unknown").status_code == 404
        items = c.get("/v2/calculators?population=adolescent").json()
        assert "bmi-for-age" in [s["id"] for s in items]
        assert "bmi" not in [s["id"] for s in items]
        assert "head-circumference-for-age" not in [s["id"] for s in items]
        assert not REGISTRY["bmi"].supports("child")
        assert REGISTRY["bmi"].supports(None)


def test_prefix_and_auth():
    key = "Y" * 64
    settings = Settings(dict(BIOMATHKIT_API_KEYS=key, BIOMATHKIT_ROOT_PATH="/math"))
    with TestClient(create_app(settings), base_url="http://localhost", root_path="/math") as c:
        assert c.get("/math/health").status_code == 200
        assert c.post("/math/v2/calculate/bmi", json={}).status_code == 401
        r = c.post(
            "/math/v2/calculate/bmi",
            json={"age_years": 25, "weight_kg": 70, "height_cm": 175},
            headers={"Authorization": "Bearer " + key},
        )
        assert r.status_code == 200


def test_local_errors():
    with TestClient(create_app(Settings({})), base_url="http://localhost") as c:
        assert (
            c.post("/v2/batch", content=b"{", headers={"content-type": "application/json"}).status_code
            == 422
        )
        assert (
            c.post("/v2/batch", json=[{"calculator": "unknown", "inputs": {}}]).json()[0]["error"][
                "code"
            ]
            == "unknown_calculator"
        )
        assert (
            c.post(
                "/v2/calculate/bmi", json={"height_cm": 165, "age_years": 18, "weight_kg": 60}
            ).status_code
            == 422
        )
        assert c.post("/v2/calculate/waist-ratios", json={"waist_cm": 75}).status_code == 422


def test_uninstalled_tables(monkeypatch, tmp_path):
    import pytest

    from biomathkit import DatasetUnavailable, calculate
    from biomathkit.core import verify_data

    child = dict(age_days=0, sex="male", weight_kg=3.5)
    with monkeypatch.context() as env:
        env.delenv("BIOMATHKIT_DATA_DIR", raising=False)
        verify_data()
        with pytest.raises(DatasetUnavailable):
            calculate("weight-for-age", **child)
        env.setenv("BIOMATHKIT_DATA_DIR", str(tmp_path))
        with TestClient(create_app(Settings({})), base_url="http://localhost") as c:
            refs = c.get("/v2/datasets").json()
            assert [k for k, v in refs.items() if v["available"]] == ["cdc.json", "retention.json"]
            r = c.post("/v2/calculate/weight-for-age", json=child)
            assert r.status_code == 503 and r.json()["error"]["code"] == "dataset_unavailable"
            response = c.post(
                "/v2/batch",
                json=[
                    {"calculator": "weight-for-age", "inputs": child},
                    {
                        "calculator": "bmi",
                        "inputs": {"age_years": 29, "height_cm": 170, "weight_kg": 70},
                    },
                ],
            )
            assert response.json()[0]["error"]["code"] == "dataset_unavailable"
            assert response.json()[1]["result"]["bmi_kg_m2"] > 20
        (tmp_path / "wei.json").write_text("{}")
        with pytest.raises(RuntimeError, match="integrity"):
            verify_data()
    verify_data()


def test_v2_metadata_and_solver():
    from biomathkit.calculators.optimization import SLOTS
    from examples.cases import CASES

    with TestClient(create_app(Settings({})), base_url="http://localhost") as client:
        assert client.get("/v2/nutrients").json()["iron_mg"] == "mg"
        assert client.get("/v2/populations").json()["child"] == [1, 10]
        sample = {"calculator": "diet-optimization", "inputs": CASES["diet-optimization"][0]}
        assert client.post("/v2/batch", json=[sample, sample]).status_code == 422
        with SLOTS:
            assert (
                client.post("/v2/calculate/diet-optimization", json=sample["inputs"]).status_code == 503
            )
            assert client.post("/v2/batch", json=[sample]).json() == [
                {"error": {"code": "solver_unavailable"}}
            ]
        assert client.get("/v1/calculators").status_code == 404
