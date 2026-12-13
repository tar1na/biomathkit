"""Resolve a LiteLLM model label to one deployment before sending benchmark questions."""

import hashlib
import json
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Deployment:
    model: str
    route: str
    provider: str
    deployment: str
    fingerprint: str

    def verify(self, headers, returned):
        ident = headers.get("x-litellm-model-id")
        return (
            bool(ident)
            and hashlib.sha256(ident.encode()).hexdigest() == self.fingerprint
            and returned in (self.model, self.route)
        )


def resolve(entries, model):
    # The unqualified Sol label may point to a different provider or model.
    route = "openai/gpt-6.2-sol" if model == "gpt-6.2-sol" else model
    matches = [row for row in entries if row.get("model_name") == route]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one registered deployment for {route}")
    row = matches[0]
    params = row.get("litellm_params") or {}
    meta = row.get("model_info") or {}
    ident = meta.get("id")
    target = params.get("model")
    provider = params.get("custom_llm_provider") or meta.get("litellm_provider")
    if not ident or not provider or not target or target.split("/")[-1] != model:
        raise ValueError(f"Unverified deployment for {route}")
    if model == "gpt-6.2-sol" and (
        provider != "openai"
        or meta.get("litellm_provider") not in (None, "openai")
        or target not in (model, route)
    ):
        raise ValueError("GPT-6.2 Sol requires the explicit OpenAI deployment")
    return Deployment(model, route, provider, target, hashlib.sha256(ident.encode()).hexdigest())


def pin(client, directory, model, has_trials):
    response = client.get("model/info")
    response.raise_for_status()
    selected = resolve(response.json()["data"], model)
    path = directory / "route.json"
    if path.exists():
        if json.loads(path.read_text()) != asdict(selected):
            raise ValueError("Deployment changed. Store a new cohort in a separate directory.")
    elif has_trials:
        raise ValueError("Cannot attribute earlier unpinned trials to a deployment")
    else:
        path.write_text(json.dumps(asdict(selected), indent=2) + "\n")
    return selected
