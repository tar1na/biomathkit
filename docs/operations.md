# Operations

Start with the [deployment guide](../deploy/README.md) for local and shared Compose files, secret permissions, origin and proxy configuration, upgrade and rollback. Use the [HTTP reference](api.md) to check a response format.

## Run a preflight

```sh
biomathkit verify
biomathkit preflight --require-auth
```

The first command checks all calculation schemas and the integrity of every installed table. It reports bundled and optional files separately. The [11 optional references](methods.md#optional-reference-files) can be installed individually. Missing optional files leave other calculations available. A corrupt file fails verification. The second requires a valid key configuration. Run it with the same environment, secret mounts and UID that will serve traffic. Redis connectivity is tested during application startup.

## Monitor the deployment

- Probe GET /health for liveness and GET /ready for readiness. Allow time for startup. Drain traffic when readiness returns 503.
- Read GET /metrics with a separate operator key. It returns Prometheus text and is disabled without operator credentials. Watch request counts by HTTP status, latency, concurrent requests and available process metrics.
- Check 401 responses against the caller's key, 403 against browser origins, 413 against proxy and service byte limits, and 429 against both the client and IP windows. A batch costs one calculation per item.
- Disable access logs that include query strings or authorization headers. Use request IDs for support. See [private reporting](../SECURITY.md).

## Scaling

The default process holds fixed-minute counters in memory. For replicas configure BIOMATHKIT_REDIS_URL to point to a shared private Redis instance. Test that two replicas consume one budget and deny requests when Redis is unavailable. Use synthetic traffic when benchmarking. The [benchmark script](../scripts/benchmark.py) sends 100 requests to loopback with eight concurrent clients.

## Workload limits

Meals and recipes accept up to 250 ingredients. A glucose series accepts 20,000 readings, a sleep regularity record 500,000 epochs and a diary 366 days. The HTTP request size limit still applies. CLI clients can use `--stdin` for large JSON inputs.

The container includes the optimization extra. A service process accepts one active solve at a time. Multiple worker processes have separate solver capacity. Each model allows at most 64 candidate foods, 48 constrained nutrient identifiers, seven days, six meals per day and 384 candidate slots. HiGHS uses a three-second solve limit and a 20,000-node limit. These limits apply to solving, excluding imports and model assembly. Always check the returned solver status. A busy solver returns `solver_unavailable`.


## Specialist access

Leave `BIOMATHKIT_ENABLE_SPECIALIST` unset for the standard profile. Set it to `true` in the server process environment before startup to add ten methods to the whole deployment, including remote MCP. Use a separate deployment with its own keys and access policy if only some users should have access. Inspect the running OpenAPI schema after restarting. See [configuration examples](prevention.md).
