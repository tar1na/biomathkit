import json

import httpx
import pytest

from .routes import pin, resolve
from .run import RouteFailure, Router

MODEL = "gpt-6.2-sol"
ROUTE = "openai/" + MODEL


def entry(name=ROUTE, provider="openai", target=MODEL, ident="mock"):
    return {
        "model_name": name,
        "litellm_params": {"model": target},
        "model_info": {"litellm_provider": provider, "id": ident},
    }


def test_explicit_openai_only():
    alias = entry(MODEL, "anthropic", "other")
    azure = entry(MODEL + "-azure", "azure", "azure/" + MODEL)
    assert resolve([alias, azure, entry()], MODEL).route == ROUTE
    for entries in [
        [alias, azure],
        [entry(), entry()],
        [entry(provider="azure")],
        [entry(target="azure/" + MODEL)],
        [entry(target="another-model")],
        [entry(ident=None)],
    ]:
        with pytest.raises(ValueError):
            resolve(entries, MODEL)


def test_pin_and_check_each_response(tmp_path, monkeypatch):
    monkeypatch.setenv("BMK_BENCH_URL", "https://simulation.invalid/v1")
    monkeypatch.setenv("BMK_BENCH_KEY", "dummy")
    replies = iter(["mock", "changed"])

    def respond(req):
        if req.url.path.endswith("/model/info"):
            return httpx.Response(200, json=dict(data=[entry()]))
        assert json.loads(req.content)["model"] == ROUTE
        return httpx.Response(
            200,
            json=dict(model=ROUTE, choices=[dict(message=dict(content="{}"))]),
            headers={"x-litellm-model-id": next(replies)},
        )

    original = httpx.Client
    monkeypatch.setattr(
        httpx, "Client", lambda **kwargs: original(transport=httpx.MockTransport(respond), **kwargs)
    )
    router = Router(1)
    with router.client:
        with pytest.raises(ValueError, match="unpinned"):
            pin(router.client, tmp_path, MODEL, True)
        router.deployment = pin(router.client, tmp_path, MODEL, False)
        assert router.deployment == pin(router.client, tmp_path, MODEL, True)
        assert router(MODEL, []) == "{}"
        with pytest.raises(RouteFailure, match="deployment_mismatch"):
            router(MODEL, [])
        with pytest.raises(RouteFailure, match="route_suspended"):
            router(MODEL, [])
        (tmp_path / "route.json").write_text("{}")
        with pytest.raises(ValueError, match="changed"):
            pin(router.client, tmp_path, MODEL, True)


@pytest.mark.parametrize("status", [401, 402, 403])
def test_stop_after_permission_error(monkeypatch, status):
    monkeypatch.setenv("BMK_BENCH_URL", "https://simulation.invalid/v1")
    monkeypatch.setenv("BMK_BENCH_KEY", "dummy")
    attempts = []

    def respond(req):
        attempts.append(req)
        return httpx.Response(status)

    original = httpx.Client
    monkeypatch.setattr(
        httpx, "Client", lambda **kwargs: original(transport=httpx.MockTransport(respond), **kwargs)
    )
    router = Router(1)
    with router.client:
        with pytest.raises(RouteFailure, match=f"http_{status}"):
            router("qwen4-max", [])
        with pytest.raises(RouteFailure, match="route_suspended"):
            router("qwen4-max", [])
    assert len(attempts) == 1
