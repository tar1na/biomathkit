# BioMathKit for AI agents

Run BioMathKit’s local calculation tools over MCP. The default server exposes 21 tools covering 114 calculators for research and education. To use the 114 standard tools directly, follow the [full-mode instructions](../docs/mcp.md#choose-a-tool-layout). It cannot diagnose a condition. Clients may send prompts and results to a model provider even when calculations run locally.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) first. To install this repository’s plugin from Claude Code, enter

```text
/plugin marketplace add tar1na/biomathkit
/plugin install biomathkit@biomathkit
```

Reload plugins or start a fresh session. The first launch uses uvx to download Python and the published BioMathKit package with its MCP dependencies and time-zone data. For restricted networks or long first starts, see the [persistent installation](https://github.com/tar1na/biomathkit/blob/main/docs/mcp.md#install-once). Choose one registration per client.

Try asking the agent to call `calculate_body_composition` with method `bmi` for a 35-year-old adult, 175 cm tall and weighing 70 kg, then display the original JSON. Expect about 22.86 kg/m². Some other tools need [optional reference files](https://tar1na.github.io/biomathkit/methods.html#optional-reference-files) or the optimization extra.

The portable manifests are `plugin.json` and `mcp.json`. The Claude Code adapter points to the same MCP definition. The separate [BioMathKit skill](https://github.com/tar1na/biomathkit/tree/main/skills/biomathkit) helps agents check units and report the original values.

[Documentation](https://tar1na.github.io/biomathkit/) · [Source and issues](https://github.com/tar1na/biomathkit) · [AGPL-3.0-only](https://github.com/tar1na/biomathkit/blob/main/LICENSE)
