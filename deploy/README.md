# Deploy BioMathKit

Use the repository's root Compose file to build from source. Standalone release files use the exact registry digest verified in CI. A published release is required for the download commands below. Release candidates can be downloaded by their exact tag.

## Local Docker

Use Docker Engine with Compose 2.23.1 or later on Linux AMD64 or ARM64. In an empty directory, after publication, run

```sh
curl -fsSLO https://github.com/tar1na/biomathkit/releases/latest/download/compose.yaml
docker compose up -d --wait
curl -fsS http://127.0.0.1:8000/ready
```

Only loopback port 8000 is published. This profile permits anonymous requests from the host and containers on its private network. Keep untrusted containers off that network. Native `biomathkit serve` defaults to loopback. The `LOCAL_CONTAINER` override is reserved for the isolated local Compose profile.

## Shared HTTPS with Caddy

Point a hostname at the host. Open TCP ports 80 and 443 for Caddy. Keep port 8000 private. Use a clean directory, keep the keys out of Git and run as a user who can manage Docker.

```sh
curl -fsSLO https://github.com/tar1na/biomathkit/releases/latest/download/compose.https.yaml
printf 'BIOMATHKIT_DOMAIN=api.example.org\n' > .env
mkdir -m 700 secrets
(umask 077; openssl rand -hex 32 > secrets/api_keys; openssl rand -hex 32 > secrets/operator_keys)
chmod 444 secrets/api_keys secrets/operator_keys
docker compose -f compose.https.yaml config -q
docker compose -f compose.https.yaml run --rm --no-deps biomathkit biomathkit preflight --require-auth
docker compose -f compose.https.yaml up -d --wait
```

Replace the example domain before starting. The private directory protects the files on the host. The unprivileged application UID must be able to read the individual mounted files. Use separate operator keys for metrics. The standalone shared profiles expect both files.

Caddy renews certificates, redirects HTTP and enforces the request size limit. Preserve its data volume. Only Caddy publishes ports. On the private backend network, the API uses `172.29.17.3` and trusts only Caddy at `172.29.17.2`. If the subnet conflicts with another Docker network, change the subnet, both backend addresses and the trusted proxy setting together.

Confirm that a missing key produces 401, then test with a key read through standard input.

```sh
url=https://api.example.org/v2/calculate/bmi
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$url"
{ printf 'Authorization: Bearer '; head -1 secrets/api_keys; } | \
  curl -fsS -H @- -H 'Content-Type: application/json' \
   -d '{"weight_kg":70,"height_cm":175,"age_years":35}' "$url"
```

## Authentication and key rotation

Use one 256-bit random key per caller. Generate with `biomathkit key generate` or `openssl rand -hex 32`. Put one per line in each file. The server reads secrets at startup. Add a replacement alongside the old key, recreate the app service, migrate the caller, remove the old value and recreate again. For a compromised key remove it immediately. Replace the file atomically within the private directory before recreating the service.

```sh
docker compose -f compose.https.yaml up -d --no-deps --force-recreate --wait biomathkit
```

Client keys authorize calculation, batch and enabled remote MCP requests. Operator keys only authorize metrics. Public GET endpoints include discovery, docs, health and source. No authentication tokens in URLs or browser bundles. Use a server-side backend for browser applications.

## Existing reverse proxy

Use `compose.proxy.yaml` on an external Docker network shared with a trusted proxy. Supply `BIOMATHKIT_DOMAIN`, `BIOMATHKIT_PROXY_NETWORK` and `BIOMATHKIT_TRUSTED_PROXIES` with the proxy's exact IP. No host port is published. Restrict network membership. Terminate TLS at the existing proxy and overwrite forwarded headers. The backend is `biomathkit:8000`. Use the same key files as the HTTPS profile.

For existing Caddy, include the site block from [Caddyfile](Caddyfile). For Nginx use the following inside a TLS virtual host with the intended server name.

```nginx
location / {
    client_max_body_size 1m;
    proxy_pass http://biomathkit:8000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Forwarded-For $remote_addr;
    proxy_set_header Authorization $http_authorization;
    proxy_buffering off;
    proxy_read_timeout 20s;
    access_log off;
}
```

For Traefik configure an HTTPS router with a Host rule, TLS certificate resolver, an existing Docker network and a load balancer on port 8000. Set the request buffering limit and disable body and credential logging. For a prefix such as `/math`, strip it at the proxy and set `BIOMATHKIT_ROOT_PATH=/math` on the application.

With Cloudflare, use strict origin TLS, lock inbound access to the trusted edge and bypass caching for the service. Only accept client IP headers from verified edge addresses. Review the processor and logging path before sending sensitive information through a third party.

## Configuration

Use [.env.example](../.env.example) for supported Compose variables. Native processes read the environment directly. Prefix each setting below with `BIOMATHKIT_`.

| Setting | Meaning |
|---|---|
| HOST, PORT | Native defaults are 127.0.0.1 and 8000 |
| DOMAIN, ALLOWED_HOSTS | Public DNS name for Compose and comma-separated exact hostnames for native deployments |
| REQUIRE_AUTH | Set to 1 in shared deployments. Startup fails without client keys |
| API_KEYS_FILE, API_KEYS | Use a secret file in production. Inline comma-separated keys are an exclusive alternative for development |
| OPERATOR_KEYS_FILE | Dedicated metrics access. Without this file metrics are disabled |
| CORS_ORIGINS | Empty disables cross-origin access. Supply exact origins such as `https://app.example.org,https://admin.example.org:8443`. Wildcards and cookie credentials are disabled |
| ROOT_PATH, TRUSTED_PROXIES | Prefix stripped upstream and trusted proxy addresses or restricted networks |
| MCP_ENABLED | 1 enables authenticated, stateless Streamable HTTP at `/mcp/`. Requires a client supporting a preconfigured bearer header. No OAuth discovery server |
| RATE_LIMIT, MAX_BATCH_SIZE | Default 120 calculations per key per fixed minute and up to 100 per batch. A separate IP ceiling throttles unauthenticated traffic |
| MAX_BODY_BYTES, MAX_CONCURRENCY, REQUEST_TIMEOUT | Default 1048576 bytes, 32 simultaneous requests and 15 seconds. Align proxy settings with overrides |
| REDIS_URL | Optional shared counters for multiple service replicas. Default counters live in one process. Redis must be reachable on the backend network. Use a private, authenticated endpoint |
| LOG_LEVEL, METRICS_ENABLED | INFO and 1 by default. Keep access log formats free of URLs, keys and bodies |
| SOURCE_URL | Override the source archive URL for a fork or modified deployment. Use the exact source available to your users |

CORS preflights allow GET, POST and OPTIONS with Authorization and Content-Type. Actual requests still require credentials. Retry-After and X-Request-ID are visible to allowed origins. Browser origin checks also apply to MCP.

## Operations

Monitor readiness, HTTP status totals, in-flight requests, latency and process memory. Alert on sustained 401, 429, 5xx or readiness failures. HTTP 413 indicates oversized JSON, 415 requires application/json and 422 indicates invalid inputs. Avoid retries for validation failures. Honor Retry-After for rate limits. A server timeout releases the response budget but cannot forcibly interrupt an already running synchronous Python calculation.

For upgrades, keep the previous Compose file, config and protected key files. Check the release SHA256SUMS, run preflight and bring up the new digest. Check readiness and run synthetic client and operator calls. Roll back by restoring the previous files and running Compose with `up -d --wait`. Retain the Caddy volume. The calculator has no persistent patient database to migrate.

## Optional tables

To enable WHO growth, pediatric blood pressure for ages 1–12 and dietary reference values, prepare the [local files](../docs/methods.md#optional-reference-files) outside the checkout. Mount that directory read-only into the API container and set `BIOMATHKIT_DATA_DIR` to the path inside the container. For example, merge these keys into the existing service using a Compose override.

```yaml
services:
  biomathkit:
    environment:
      BIOMATHKIT_DATA_DIR: /references
    volumes:
      - /srv/biomathkit/references:/references:ro
```

Check that UID 10001 can read the files. Recreate the service and check GET /v2/datasets. Keep optional files out of images, release artifacts and source archives.
