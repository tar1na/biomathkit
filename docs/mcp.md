# MCP integration

## Optional agent skill

The [BioMathKit skill](https://github.com/tar1na/biomathkit/tree/main/skills/biomathkit) guides an agent through input checks, method selection and reporting. It includes worked examples for lipids, meals and sleep. Calculations require a configured MCP server or the installed BioMathKit CLI.

### Install with the Skills CLI

With Node.js installed, run this command from your project directory.

```sh
npx skills add tar1na/biomathkit --skill biomathkit
```

Select your agent and installation scope. Choose **Project** for the current repository or **Global** to use the skill across projects. Check the installation with `npx skills list` for a project or `npx skills list -g` for a global installation.

To target a specific agent, append `-a codex` or `-a claude-code` to the install command. See the [Skills CLI documentation](https://skills.sh/docs/cli) for more options.

### Install from Codex without Node.js

Paste this request into Codex instead of running a shell command.

```text
$skill-installer install https://github.com/tar1na/biomathkit/tree/main/skills/biomathkit
```

### Check the result

Try the [synthetic meal example](https://github.com/tar1na/biomathkit/blob/main/skills/biomathkit/examples/nutrition.md) with the skill enabled. Confirm that the fiber total remains null and that the known subtotal stays separate.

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
