#!/usr/bin/env bash
# Run only on a disposable Docker host. Never inspect a live operator deployment.
set -euo pipefail
kit=$(mktemp -d)
project=bmk-test-$$
export BIOMATHKIT_DOMAIN=localhost BIOMATHKIT_CORS_ORIGINS=https://client.example
export BIOMATHKIT_PROXY_NETWORK="$project-edge" BIOMATHKIT_TRUSTED_PROXIES=172.29.17.2
cp "$1"/compose*.yaml "$kit/"
cd "$kit"
local_stack=(docker compose -p "$project-local" -f compose.yaml)
# Only the disposable test proxy uses random host ports. The distributed
# Compose file still binds 80/443. Keep the original URL for Host and SNI.
cat > test-ports.yaml <<'YAML'
services:
  proxy:
    ports: !override
      - "127.0.0.1::80"
      - "127.0.0.1::443"
YAML
shared=(docker compose -p "$project-shared" -f compose.https.yaml -f test-ports.yaml)
trap '"${local_stack[@]}" down -v; "${shared[@]}" down -v; rm -rf "$kit"' EXIT
mkdir -m 700 secrets
openssl rand -hex 32 >secrets/api_keys
openssl rand -hex 32 >secrets/operator_keys
chmod 444 secrets/*
docker compose -f compose.proxy.yaml config -q
"${local_stack[@]}" up -d --wait --wait-timeout 120
body='{"age_years":30,"weight_kg":70,"height_cm":175}'
curl -fsS -H 'Content-Type: application/json' -d "$body" http://127.0.0.1:8000/v2/calculate/bmi | grep -q '22.857'
# Recreate after a configuration change and restore the original settings.
for cap in 30 120; do
  BIOMATHKIT_RATE_LIMIT=$cap "${local_stack[@]}" up -d --force-recreate --wait --wait-timeout 120
  curl -fsS -H 'Content-Type: application/json' -d "$body" http://127.0.0.1:8000/v2/calculate/bmi | grep -q '22.857'
done
# On a release verification host, upgrade and roll back using immutable digests.
if [[ -n "${BIOMATHKIT_PREVIOUS_IMAGE:-}" ]]; then
  printf 'services:\n  biomathkit:\n    image: %s\n' "$BIOMATHKIT_PREVIOUS_IMAGE" > previous.yaml
  for revision in previous current previous; do
    override=()
    if [[ "$revision" == previous ]]; then override=(-f previous.yaml); fi
    "${local_stack[@]}" "${override[@]}" up -d --force-recreate --wait --wait-timeout 120
    curl -fsS -H 'Content-Type: application/json' -d "$body" "http://127.0.0.1:8000/v2/calculate/bmi" | grep -q '22.857'
  done
fi
"${local_stack[@]}" down
"${shared[@]}" run --rm --no-deps biomathkit biomathkit preflight --require-auth
"${shared[@]}" up -d --wait --wait-timeout 120
test "$(docker inspect --format '{{len .HostConfig.PortBindings}}' "$("${shared[@]}" ps -q biomathkit)")" = 0
http_port=$("${shared[@]}" port proxy 80)
https_port=$("${shared[@]}" port proxy 443)
[[ "$http_port" == 127.0.0.1:* && "$https_port" == 127.0.0.1:* ]]
tls=(--connect-to "localhost:443:$https_port" --cacert root.crt)
for i in {1..30}; do
  if "${shared[@]}" cp proxy:/data/caddy/pki/authorities/local/root.crt ./root.crt 2>/dev/null && curl -fsS "${tls[@]}" https://localhost/ready;then break;fi
  sleep 1
done
req=(curl -sS "${tls[@]}" -H 'Content-Type: application/json' -d "$body" https://localhost/v2/calculate/bmi)
test "$("${req[@]}" -o /dev/null -w '%{http_code}')" = 401
{ printf 'Authorization: Bearer '; head -1 secrets/api_keys; } | "${req[@]}" -f -H @- -H "Origin: $BIOMATHKIT_CORS_ORIGINS" -D response.headers | grep -q '22.857'
grep -iq '^access-control-allow-origin: https://client.example' response.headers
test "$(curl -sS --connect-to "localhost:80:$http_port" -o /dev/null -w '%{http_code}' http://localhost/health)" = 308
# Replace a client secret and verify both rotation and revocation.
old=$(head -1 secrets/api_keys)
openssl rand -hex 32 > secrets/replacement
chmod 444 secrets/replacement
mv secrets/replacement secrets/api_keys
"${shared[@]}" up -d --no-deps --force-recreate --wait --wait-timeout 120 biomathkit
test "$(printf 'Authorization: Bearer %s\n' "$old" | "${req[@]}" -H @- -o /dev/null -w '%{http_code}')" = 401
{ printf 'Authorization: Bearer '; head -1 secrets/api_keys; } | "${req[@]}" -H @- -f | grep -q '22.857'
{ printf 'Authorization: Bearer '; head -1 secrets/operator_keys; } | curl -fsS "${tls[@]}" -H @- https://localhost/metrics | grep 'biomathkit_requests' >/dev/null
