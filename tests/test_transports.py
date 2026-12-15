import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from fastmcp import Client

from biomathkit import REGISTRY, calculate
from biomathkit.api import create_app
from biomathkit.config import ConfigurationError, Settings
from biomathkit.mcp import build_mcp
from examples.cases import BODY, CASES, MODES

KEY = "a" * 64
NEXT = "b" * 64
OPS = "o" * 64
ORIGIN = "https://app.example.org"
AUTH = {"Authorization": "Bearer " + KEY}
BMI = "/v2/calculate/bmi"


def cfg(**env):
    return Settings({"BIOMATHKIT_" + k: v for k, v in env.items()})


def client(**env):
    return TestClient(create_app(cfg(**env)), base_url="http://localhost")


@pytest.fixture(scope="module")
def api():
    with client(API_KEYS=KEY, RATE_LIMIT="500") as http:
        yield http


def test_inventory(api):
    assert set(CASES) == set(REGISTRY) == {i["id"] for i in api.get("/v2/calculators").json()}
    spec = api.get("/openapi.json").json()
    assert spec["paths"][BMI]["post"]["security"]
    assert spec["paths"][BMI]["post"]["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    assert not any(i["id"] == "bmi" for i in api.get("/v2/calculators?age_years=9").json())


@pytest.mark.parametrize("slug", CASES)
def test_reference_and_http(slug, api):
    inputs, key, expected, tol = CASES[slug]
    result = calculate(slug, **inputs)
    got = result["result"]
    for component in key.split("."):
        got = got[int(component) if component.isdecimal() else component]
    assert got == (pytest.approx(expected, abs=tol) if tol else expected)
    assert api.post("/v2/calculate/" + slug, json=inputs, headers=AUTH).json() == result
    assert api.post("/v2/calculate/" + slug, json=inputs).status_code == 401
    assert api.get("/v2/calculators/" + slug).status_code == 200


def transport_cases():
    return [(slug, case[0]) for slug, case in CASES.items()] + MODES


def test_additional_modes(api):
    batch = [{"calculator": slug, "inputs": inputs} for slug, inputs in MODES]
    results = api.post("/v2/batch", json=batch, headers=AUTH).json()
    assert len(results) == len(MODES)
    for (slug, inputs), item in zip(MODES, results, strict=True):
        expected = calculate(slug, **inputs)
        assert item == expected
        assert api.post("/v2/calculate/" + slug, json=inputs, headers=AUTH).json() == expected


@pytest.mark.filterwarnings("error:Pydantic serializer warnings:UserWarning")
def test_mcp():
    async def verify():
        async with Client(build_mcp(mode="full")) as mcp:
            assert len(await mcp.list_tools()) == len(CASES)
            for slug, inputs in transport_cases():
                res = await mcp.call_tool(slug.replace("-", "_"), {"inputs": inputs})
                assert res.structured_content == calculate(slug, **inputs)

    asyncio.run(verify())


def test_cli():
    for slug, inputs in transport_cases():
        fields = [
            item for k, v in inputs.items() for item in ["--" + k.replace("_", "-"), json.dumps(v)]
        ]
        assert json.loads(
            subprocess.check_output(
                [str(Path(sys.executable).with_name("biomathkit")), "calculate", slug, *fields]
            )
        ) == calculate(slug, **inputs)


def test_rotation_and_metrics(tmp_path):
    keys = tmp_path / "keys"
    ops = tmp_path / "ops"
    ops.write_text(OPS)
    for contents, expected in [(KEY, 200), (KEY + "\n" + NEXT, 200), (NEXT, 401)]:
        keys.write_text(contents)
        with client(API_KEYS_FILE=str(keys), OPERATOR_KEYS_FILE=str(ops)) as c:
            assert c.post(BMI, json=BODY, headers=AUTH).status_code == expected
            for key, code in [(OPS, 200), (NEXT, 401)]:
                r = c.get("/metrics", headers={"Authorization": "Bearer " + key})
                assert r.status_code == code and key not in r.text
            assert c.post(BMI, headers={"Authorization": "Bearer " + OPS}, json=BODY).status_code == 401
    keys.write_text("")
    with pytest.raises(ConfigurationError):
        cfg(API_KEYS_FILE=str(keys))


@pytest.mark.parametrize(
    "env",
    [
        dict(API_KEYS_FILE="/nonexistent"),
        dict(REQUIRE_AUTH="1"),
        dict(API_KEYS=""),
        dict(API_KEYS="short"),
        dict(API_KEYS=KEY, API_KEYS_FILE="test"),
        dict(CORS_ORIGINS="*", API_KEYS=KEY),
        dict(HOST="0.0.0.0"),
        dict(TRUSTED_PROXIES="0.0.0.0/0", API_KEYS=KEY),
        dict(MCP_ENABLED="1"),
    ],
)
def test_preflight(env):
    with pytest.raises(ConfigurationError):
        cfg(**env)


def test_access_and_cors(caplog):
    with client(API_KEYS=KEY, CORS_ORIGINS=ORIGIN) as c:
        pre = {
            "Origin": ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        }
        r = c.options(BMI, headers=pre)
        assert r.status_code == 200 and r.headers["access-control-allow-origin"] == ORIGIN
        assert c.options(BMI, headers=dict(pre, Origin="https://other.invalid")).status_code == 400
        r = c.post(BMI + "?key=" + KEY, json=BODY, headers={"Origin": ORIGIN})
        assert r.status_code == 401 and r.headers["www-authenticate"] == "Bearer"
        assert r.headers["access-control-allow-origin"] == ORIGIN
        assert c.get("/health", headers={"Host": "other.invalid"}).status_code == 400
        assert (
            c.post(BMI, json=BODY, headers=dict(AUTH, Origin="https://other.invalid")).status_code == 403
        )
        assert c.get("/metrics", headers=AUTH).status_code == 404
        assert c.post(BMI, json=BODY, headers=AUTH).headers["cache-control"] == "no-store"
        r = c.post(BMI, json=dict(BODY, height_cm="SECRET-INPUT"), headers=AUTH)
        assert r.status_code == 422 and "SECRET-INPUT" not in r.text + caplog.text


def test_limits():
    with client(API_KEYS=KEY, RATE_LIMIT="3", MAX_BODY_BYTES="800", MAX_BATCH_SIZE="2") as c:
        assert c.post(BMI, content="x", headers=AUTH).status_code == 415
        assert c.post(BMI, json={"x": "x" * 800}, headers=AUTH).status_code == 413
        item = dict(calculator="bmi", inputs=BODY)
        assert c.post("/v2/batch", json=[item] * 3, headers=AUTH).status_code == 422
        r = c.post("/v2/batch", json=[item, dict(item, inputs={})], headers=AUTH)
        assert r.json()[0] == calculate("bmi", **BODY)
        assert r.json()[1]["error"]
        assert c.post(BMI, json=BODY, headers=AUTH).status_code == 200
        r = c.post(BMI, json=BODY, headers=AUTH)
        assert r.status_code == 429 and r.headers["retry-after"]


def test_remote_mcp():
    with client(API_KEYS=KEY, MCP_ENABLED="1") as c:
        init = {
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "tests", "version": "1"},
            },
            "id": 1,
        }
        assert c.post("/mcp/", json=init).status_code == 401
        r = c.post("/mcp/", json=init, headers=dict(AUTH, Accept="application/json, text/event-stream"))
        assert r.status_code == 200 and "result" in r.json()
