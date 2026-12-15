"""Write self-contained Compose files for the exact tested image."""

import argparse
import re
from pathlib import Path

import yaml


class Compose(yaml.SafeDumper):
    pass


Compose.add_representer(
    str, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style="|" if "\n" in s else None)
)


def render(mode, image):
    env = {
        "BIOMATHKIT_" + k: "${BIOMATHKIT_" + k + ":-" + str(v) + "}"
        for k, v in dict(
            RATE_LIMIT=120,
            ENABLE_SPECIALIST=0,
            MAX_BATCH_SIZE=100,
            MAX_BODY_BYTES=1048576,
            MAX_CONCURRENCY=32,
            REQUEST_TIMEOUT=15,
            LOG_LEVEL="INFO",
        ).items()
    }
    server = dict(
        image=image,
        init=True,
        restart="unless-stopped",
        read_only=True,
        tmpfs=["/tmp:rw,noexec,nosuid,size=32m"],
        cap_drop=["ALL"],
        security_opt=["no-new-privileges:true"],
        mem_limit="512m",
        pids_limit=128,
        environment=env,
    )
    services = {"biomathkit": server}
    doc = dict(name="biomathkit-" + mode, services=services)
    if mode == "local":
        env.update(BIOMATHKIT_LOCAL_CONTAINER="1")
        server.update(ports=["127.0.0.1:8000:8000"])
        if not image:
            server.pop("image")
            server["build"] = "."
        return doc
    domain = "${BIOMATHKIT_DOMAIN:?Set BIOMATHKIT_DOMAIN to your DNS hostname}"
    server["secrets"] = ["client_keys", "operator_keys"]
    doc["secrets"] = dict(
        client_keys=dict(file="${BIOMATHKIT_KEYS_PATH:-./secrets/api_keys}"),
        operator_keys=dict(file="${BIOMATHKIT_OPERATOR_PATH:-./secrets/operator_keys}"),
    )
    env.update(
        BIOMATHKIT_REQUIRE_AUTH="1",
        BIOMATHKIT_API_KEYS_FILE="/run/secrets/client_keys",
        BIOMATHKIT_OPERATOR_KEYS_FILE="/run/secrets/operator_keys",
        BIOMATHKIT_CORS_ORIGINS="${BIOMATHKIT_CORS_ORIGINS:-}",
        BIOMATHKIT_MCP_ENABLED="${BIOMATHKIT_MCP_ENABLED:-0}",
        BIOMATHKIT_METRICS_ENABLED="${BIOMATHKIT_METRICS_ENABLED:-1}",
        BIOMATHKIT_ALLOWED_HOSTS="localhost,127.0.0.1," + domain,
        BIOMATHKIT_REDIS_URL="${BIOMATHKIT_REDIS_URL:-}",
    )
    server["networks"] = ["backend"]
    if mode == "proxy":
        env.update(
            BIOMATHKIT_ROOT_PATH="${BIOMATHKIT_ROOT_PATH:-}",
            BIOMATHKIT_TRUSTED_PROXIES="${BIOMATHKIT_TRUSTED_PROXIES:?Set the proxy IP}",
        )
        doc["networks"] = {
            "backend": dict(external=True, name="${BIOMATHKIT_PROXY_NETWORK:?Specify existing network}")
        }
        return doc
    # The API starts first and could otherwise claim Caddy's trusted address.
    server["networks"] = {"backend": {"ipv4_address": "172.29.17.3"}}
    env["BIOMATHKIT_TRUSTED_PROXIES"] = "172.29.17.2"
    doc["networks"] = dict(
        backend=dict(internal=True, ipam=dict(config=[dict(subnet="172.29.17.0/28")])), edge={}
    )
    services["proxy"] = dict(
        image="caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0",
        restart="unless-stopped",
        depends_on={"biomathkit": {"condition": "service_healthy"}},
        ports=["80:80", "443:443"],
        networks={"backend": {"ipv4_address": env["BIOMATHKIT_TRUSTED_PROXIES"]}, "edge": {}},
        environment=dict(
            BIOMATHKIT_DOMAIN=domain, BIOMATHKIT_MAX_BODY_BYTES=env["BIOMATHKIT_MAX_BODY_BYTES"]
        ),
        configs=[dict(source="caddy", target="/etc/caddy/Caddyfile")],
        volumes=["caddy-data:/data", "caddy-config:/config"],
    )
    doc["volumes"] = {"caddy-data": {}, "caddy-config": {}}
    doc["configs"] = {"caddy": dict(content=Path("deploy/Caddyfile").read_text().replace("$", "$$"))}
    return doc


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--image")
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    if a.image:
        if not re.fullmatch(
            r"(?:localhost:5000|ghcr\.io)/[a-z0-9./_-]+@sha256:[0-9a-f]{64}|biomathkit:ci", a.image
        ):
            p.error("Require a registry digest or local CI image")
        (a.out / "image.txt").write_text(a.image + "\n")
    for mode in ["local", "https", "proxy"] if a.image else ["local"]:
        filename = "compose.yaml" if mode == "local" else "compose." + mode + ".yaml"
        (a.out / filename).write_text(
            yaml.dump(render(mode, a.image), Dumper=Compose, sort_keys=False, width=180)
        )
