# Operations

Start with the [deployment guide](../deploy/README.md) for local and shared Compose files, secret permissions, origin and proxy configuration, upgrade and rollback. Use the [HTTP reference](api.md) to check a response format.

## Run a preflight

```sh
biomathkit verify
biomathkit preflight --require-auth
```

The first command reads the packaged tables and checks schemas. The second requires a valid key configuration. Run it with the same environment, secret mounts and UID that will serve traffic. Redis connectivity is tested during application startup.

## Monitor the deployment

- Probe GET /health for liveness and GET /ready for readiness. Allow time for startup. Drain traffic when readiness returns 503.
- Read GET /metrics with a separate operator key. It returns Prometheus text and is disabled without operator credentials. Watch request counts by HTTP status, latency, concurrent requests and available process metrics.
- Check 401 responses against the caller's key, 403 against browser origins, 413 against proxy and service byte limits, and 429 against both the client and IP windows. A batch costs one calculation per item.
- Disable access logs that include query strings or authorization headers. Use request IDs for support. See [private reporting](../SECURITY.md).

## Scaling

The default process holds fixed-minute counters in memory. For replicas configure BIOMATHKIT_REDIS_URL to point to a shared private Redis instance. Test that two replicas consume one budget and deny requests when Redis is unavailable. Use synthetic traffic when benchmarking. The [benchmark script](../scripts/benchmark.py) sends 100 requests to loopback with eight concurrent clients.
