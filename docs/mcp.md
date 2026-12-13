# MCP integration

## Optional agent skill

For a skill-aware client, copy the complete [BioMathKit skill folder](https://github.com/tar1na/biomathkit/tree/main/skills/biomathkit) into the client’s skills directory. It includes worked examples with JSON requests and captured results for lipids, meals and sleep. The instructions also work with the local CLI if MCP is unavailable.

If your client can render a structured response directly, show that object alongside the explanation. The agent can choose the right method and still misreport the answer. In [one benchmark case](https://github.com/tar1na/biomathkit/blob/v2.0.1/benchmarks/calculations/results.md#q48--laboratory), the tool returned a divisor of 7.0 and the model wrote 6.9. The benchmark predates this skill and did not measure its effect.

## Local stdio

Install the MCP extra with `python -m pip install ".[mcp]"` from the checkout. Configure the client with an absolute path to the installed executable when its PATH differs from your terminal.

```json
{"mcpServers":{"biomathkit":{"command":"biomathkit","args":["mcp"]}}}
```

The client starts the process. Local tools call the library directly and need no web server or API key. After publication, an alternative is `uvx --from "biomathkit[mcp]" biomathkit mcp`. Use a pinned package version in automated environments.

## Tool requests

Use the standard tools/list operation to discover input schemas. Tool names correspond to the [calculator IDs](calculators.md) with underscores replacing hyphens. Each tool takes a single object named inputs.

```json
{"name":"bmi","arguments":{"inputs":{"age_years":35,"weight_kg":70,"height_cm":175}}}
```

Read the structured result, method version and warnings. Treat protocol errors and tool errors separately. Never silently fill missing laboratory units or make up a sample’s fasting status.

## Remote HTTP

Install both extras and enable `BIOMATHKIT_MCP_ENABLED=1` with client keys. Connect at `https://api.example.org/mcp/` using Streamable HTTP and the client’s preconfigured bearer header. Preserve Authorization and Host at your proxy. Clients requiring an OAuth discovery server need a separate integration. Operator keys only authorize metrics.

The server processes calculations in memory. An agent, model provider or client may store prompts and tool calls separately. Review those settings before passing sensitive information. See [operations](operations.md).
