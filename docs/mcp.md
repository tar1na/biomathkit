# Connect BioMathKit to an AI agent

BioMathKit is a local [Model Context Protocol](https://modelcontextprotocol.io/) server. Your agent starts `biomathkit mcp`, sends structured requests over stdio and reads the returned values. It does not need a listening port, a BioMathKit account or an API key. The AI client may have its own account requirements.

[Check a recorded AI answer in the live demo](https://biomathkit.com/demo). Inspect the original tool output, then run the same check in Python.

[Tool layouts](#choose-a-tool-layout) · [Mac](#mac) · [Windows](#windows) · [Codex](#codex) · [Claude Code](#claude-code) · [Claude Desktop](#claude-desktop) · [Grok Build](#grok-build) · [Test the connection](#test-the-connection) · [Troubleshooting](#troubleshooting)

## What happens when you call a tool?

The local stdio server runs calculations in memory and can read installed reference files. It does not update records, send data to external services, require an API key or impose a request quota. An AI client may still forward or log your inputs. These statements apply to local MCP. Shared HTTP deployments have [separate access controls](operations.md).

- Check the tool error before using a result. The selected method validates its own fields, units and age range. Ask about missing inputs rather than guessing them.
- Inspect `quality` for missing or estimated data, `warnings` for method limits and `evidence` for the sources and reference files. Complete inputs do not establish clinical validity.
- A successful call can still report an issue. For a lab conversion, check the comparator and `observation.issue`. For an optimization, use a plan only when `result.status` is `optimal`. The solver accepts one request at a time and requires the optimization extra.

## Selecting a calculation

For a local preview, run `uv tool install --python 3.13 --with tzdata ".[api,mcp]"` from the checkout. Versioned installation commands below apply after publication.

`find_calculator` can accept `provided_fields` with measurement **names** only. Supply a specific method or question and inspect `status`, `missing_fields` and `stop`. Use the matched schema for units and conditional requirements. When the result is ambiguous, ask which method applies. If data are missing, ask for them. If the method is unavailable or disabled, explain that limitation and stop. Never retry by silently changing equations.

For a separate local server with ten additional methods, use `biomathkit mcp --include-specialist`. This yields 23 grouped or 124 full tools. Compact and search still expose five and two. The server controls availability for discovery, calls and verification. See [eligibility and configuration](prevention.md).

## Choose a tool layout

BioMathKit 3.0.0rc1 groups all 114 calculators into **21 visible tools** by default. It requires FastMCP 4.2.9 or later in the 4.x series. The installation commands below include this dependency.

**Using a local model?** On 198 laboratory questions, Gemma 4 scored 16.7% alone and 74.2% with full mode. With the skill and verification available, it reached 78.3%. Compact mode scored highest on the separate health questions. [Compare all four layouts](benchmark.md#gemma-4-across-mcp-layouts).

**Upgrading from 2.5.0?** For clients that already call `bmi`, `lipid_panel` or other individual tools, keep the old names by setting the command to `biomathkit` and the arguments to `["mcp", "--mode", "full"]`. The default grouped layout uses different tool names and an explicit method. Restart the client and refresh its tool list after changing versions or modes.

| Mode | Visible tools | How the agent calls a calculator |
|---|---:|---|
| `grouped` | 21 | Choose a domain and a method. Use `find_calculator` only if needed. |
| `full` | 114 | Call the original typed tool directly with `inputs`. Useful when the client can handle a large catalog or already uses individual names. |
| `compact` | 5 | Use `find_calculator`, `describe_calculator` and `calculate`. Single lab conversions and answer verification also have dedicated tools. |
| `search` | 2 | Find a registered calculator, then use `calculate` with its ID and inputs. |

Use `biomathkit mcp --mode full` or the equivalent spelling `biomathkit mcp --model full` after installation. For a CLI registration, append the flag to the server command, for example `codex mcp add biomathkit -- biomathkit mcp --mode full`. A server started manually waits for messages on standard input. The layouts change discovery only. They are not access controls. Every layout can run the same calculators, subject to the same input requirements, reference files and optional dependencies.

For a limited comparison of tool selection, input accuracy, final numbers, latency and token use, see the [four-mode pilot](../benchmarks/mcp/README.md). Full mode gave the highest final-number accuracy in that single-model run. The two search-based layouts used the fewest prompt tokens.

### Make a direct call

The initial `tools/list` response includes each domain's methods, their field lists and the allowed input properties. Put `method` beside `inputs`. Each domain describes the combined set of possible fields. Send only the fields for the selected method. The method's original schema validates the request. A question mark in a signature indicates an optional field.

```json
{
  "name": "calculate_lipids",
  "arguments": {
    "method": "lipid_panel",
    "inputs": {
      "total_cholesterol_mg_dl": 241,
      "hdl_mg_dl": 67,
      "triglycerides_mg_dl": 359,
      "fasting": true,
      "equation": "martin-hopkins"
    }
  }
}
```

Read `result.martin_factor` for the divisor, **7.0**. For a single lab result use `convert_lab_units` with method `lab_conversion`. To verify a proposed answer, call `verify_answer` with its ordinary `inputs` object and use the exact calculator ID from the previous response. Use the complete equation inputs for replay.

### Ask for help when the choice is unclear

```json
{
  "name": "find_calculator",
  "arguments": {
    "query": "healthy eating index",
    "age_months": 18,
    "limit": 2
  }
}
```

The toddler method appears for 12 to under 24 months. From 24 months use the standard method. Supply one age in years or months, or a broad population such as `pediatric`. An age filter narrows discovery. It never fills the calculation's age field. Review the method limits before using any match.

Use the returned `tool`, copy the key-value pairs in `selectors` directly into its arguments, then add `inputs` according to `input_schema`. An exact calculator ID returns the matching contract when eligible. Broad keywords can match multiple methods. For example, adults aged 18 through 25 may need to compare both kidney estimates. An empty list means no suitable match was found. Ask for clarification instead of guessing.

### Domain guide

| Tool | What to use it for |
|---|---|
| `convert_lab_units` | Single lab value and reference interval, preserving qualifiers |
| `analyze_lab_panel` | Mixed-unit panels, consistency checks and FHIR observations |
| `calculate_lipids` | LDL equations, non-HDL and ratios. Use `lipid_ratios` for measured lipids and `lipid_panel` for an estimate. |
| `calculate_kidney_function` | Adult CKD-EPI, CKiD U25 and urine albumin-to-creatinine ratio |
| `calculate_blood_markers` | Blood counts, iron, serum protein, liver and electrolyte calculations |
| `calculate_glucose_metabolism` | Fasting insulin indices, HbA1c estimates, CGM and diabetes scores |
| `calculate_body_composition` | Body mass, circumference and composition measurements |
| `calculate_energy` | Resting metabolic rate, total daily energy expenditure and estimated energy requirement |
| `calculate_nutrition` | Dietary targets, diet scores, caffeine exposure and intake summaries |
| `calculate_food_and_recipes` | Food portions, meals, recipes, labels and cooking changes |
| `calculate_supplements` | Nutrient forms, minerals, salt and supplement exposure |
| `calculate_cardiovascular` | Blood pressure, ECG, exercise and heart rate |
| `calculate_sleep` | Sleep variability, regularity and caffeine consumed before bedtime |
| `calculate_prevention` | Weight scenarios and trends, body composition changes, pressure summaries and pregnancy dates |
| `calculate_recovery` | Sleep efficiency, midpoints, duration, exercise estimates and sweat rate |
| `analyze_diet_diary` | Compare dietary periods, nutrient gaps, supplement schedules, energy balance and protein distribution |
| `calculate_specialist_labs` | Opt-in only. Paired samples, electrolyte gaps, renal scaling and nutrition weight |
| `calculate_specialist_cardiovascular` | Opt-in only. QT correction, hard CHD risk and atrial fibrillation scores |
| `calculate_child_growth` | Pediatric growth and BMI for age |
| `calculate_biomarker_trends` | Trends, reference change, biological age and frailty |
| `optimize_diet` | One daily allocation with `diet_optimization` or multiple meal slots with `meal_plan_optimization` |

## Install once

For a previous installation made with `uv tool install`, update the pinned package and keep any extras you use. This example includes the API and MCP extras.

```sh
uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp]==3.0.0rc1"
biomathkit version
```

The commands below install BioMathKit 3.0.0rc1 with 21 grouped tools. See [the laboratory benchmark](benchmark.md) for examples of what an agent can get wrong after a tool call.

Choose one operating system and one client below. The commands use [uv](https://docs.astral.sh/uv/getting-started/installation/) to manage Python and a separate environment for BioMathKit. Installation requires a network connection. The installed calculator runs offline with the data available on your machine.

### Mac

In Terminal, check `uv --version`. If you need uv and have Homebrew, run `brew install uv`. Alternatively use the official installer.

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Start a new Terminal window and run the following. On Intel Macs, see [Troubleshooting](#troubleshooting) if the first install takes several minutes.

```sh
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.0.0rc1"
biomathkit verify
command -v biomathkit
```

The last command prints the executable path for desktop clients. The same commands work on Linux with uv installed.

### Windows

In PowerShell, check `uv --version`. If needed, install uv via WinGet.

```powershell
winget install --id astral-sh.uv -e
```

Reopen PowerShell before continuing. Use the quotes around the package name.

```powershell
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.0.0rc1"
biomathkit verify
(Get-Command biomathkit).Source
```

The final line prints the full path to `biomathkit.exe`. BioMathKit 3.0.0rc1 includes `tzdata` on Windows so [Python can resolve named time zones](https://docs.python.org/3/library/zoneinfo.html#data-sources) such as Europe/Tallinn. If your client runs inside WSL, install BioMathKit in that Linux environment and use its Linux executable path.

### Check the installation

Expect **114 calculation contracts** and **2/2 bundled datasets**. The other eleven files are optional. To try the same synthetic calculation outside an agent, run

```sh
biomathkit calculate bmi --age-years 35 --height-cm 175 --weight-kg 70
```

The BMI is about 22.86 kg/m². To run a local HTTP server separately, use `biomathkit serve` and visit [the local API documentation](http://127.0.0.1:8000/docs). Press Ctrl+C to stop it. See [local setup](../README.md#quick-start) for the Python library and notebook.

## Codex

If you use Node.js, install the [Codex CLI](https://developers.openai.com/codex/cli/) with npm.

```sh
npm install -g @openai/codex
```

Register the server in Terminal or PowerShell.

```sh
codex mcp add biomathkit -- biomathkit mcp
codex mcp get biomathkit
```

Start `codex`, sign in if prompted and enter `/mcp`. The app, CLI and IDE extension share [MCP settings](https://developers.openai.com/codex/mcp/). If you prefer the desktop interface, choose **Settings → MCP servers → Add server**, select **STDIO**, use `biomathkit` as both name and command and add the argument `mcp`. Save and restart.

For manual configuration, add the following to `~/.codex/config.toml`, or `%USERPROFILE%\.codex\config.toml` on Windows. Do not duplicate the entry if you used the CLI.

```toml
[mcp_servers.biomathkit]
command = "biomathkit"
args = ["mcp"]
```

If the app cannot resolve the command, use the full executable path. TOML single quotes preserve Windows backslashes, for example `command = 'C:\Users\you\.local\bin\biomathkit.exe'`. Start a new session and check the MCP tools. In the CLI, `/mcp` shows server status. Remove the entry with `codex mcp remove biomathkit`.

## Claude Code

[Install Claude Code](https://code.claude.com/docs/en/setup) if needed. Choose the command for your system and open a fresh terminal afterward.

macOS with Homebrew

```sh
brew install --cask claude-code
```

Windows PowerShell

```powershell
winget install Anthropic.ClaudeCode
```

[Claude Code](https://code.claude.com/docs/en/mcp) supports local stdio servers. This command makes BioMathKit available to your user across projects. Use `--scope local` instead for the current project only.

```sh
claude mcp add --scope user --transport stdio biomathkit -- biomathkit mcp
claude mcp get biomathkit
```

Run `claude` in a project you trust. If the status says the folder is untrusted, review the folder before granting access. Enter `/mcp` to check the server. Review any permission request. To remove the user entry, run `claude mcp remove --scope user biomathkit`.

### Claude Code plugin alternative

With uv installed, you can instead install the [project’s plugin](https://github.com/tar1na/biomathkit/tree/main/plugin) from its own [marketplace](https://code.claude.com/docs/en/plugin-marketplaces). Enter these commands inside Claude Code.

```text
/plugin marketplace add tar1na/biomathkit
/plugin install biomathkit@biomathkit
```

The plugin runs the pinned server through `uvx`. Reload plugins or start a new session. Use either the plugin or the direct server to avoid duplicate tools. This is a repository-hosted installation.

## Claude Desktop

Install [Claude Desktop](https://claude.ai/download) if needed. Open Settings → Developer → Edit Config in [Claude Desktop](https://modelcontextprotocol.io/docs/develop/connect-local-servers). The usual configuration locations are

- Mac — `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows — `%APPDATA%\Claude\claude_desktop_config.json`

Merge the `biomathkit` entry into the existing `mcpServers` object. Keep other servers. Replace the example path with the path printed during installation.

Mac example

```json
{
  "mcpServers": {
    "biomathkit": {
      "command": "/Users/you/.local/bin/biomathkit",
      "args": ["mcp"]
    }
  }
}
```

Windows example with escaped backslashes

```json
{
  "mcpServers": {
    "biomathkit": {
      "command": "C:\\Users\\you\\.local\\bin\\biomathkit.exe",
      "args": ["mcp"]
    }
  }
}
```

Fully quit and reopen the app, then start a new conversation and check the tools menu. Remove only this entry and restart the app to disconnect.

## Grok Build

[Install the Agents Window or terminal app](https://docs.grok.com/build/agents-window/help/getting-started/install) and sign in. The Agents Window (formerly Cursor) and terminal install separately. If you have configured the Agents Window, check `grok mcp list` before adding the same server in Terminal.

### Terminal

For macOS, Linux or WSL, the official installer is available with this command.

```sh
curl -fsSL https://x.ai/cli/unified/install.sh | bash
```

For Windows, use PowerShell.

```powershell
irm https://x.ai/cli/unified/install.ps1 | iex
```

Open a new terminal. The [Grok Build Terminal UI](https://docs.grok.com/build/features/mcp-servers) accepts a command and its arguments.

```sh
grok mcp add biomathkit -- biomathkit mcp
grok mcp doctor biomathkit
```

Look for a successful handshake and **21 tools discovered** by default or **114** in full mode. Use `grok mcp list` to check for duplicates or `grok mcp remove biomathkit` to remove the entry. Manual configuration in `~/.grok/config.toml` uses the same TOML block as Codex.

### Agents Window and Cursor

The [Grok Build Agents Window](https://docs.grok.com/build/agents-window/mcp) uses the Cursor-compatible `mcp.json` format. Use `.cursor/mcp.json` in the project or `~/.cursor/mcp.json` for your user. On Windows the user file is `%USERPROFILE%\.cursor\mcp.json`. Merge the following entry into your existing server configuration. If needed, use the full path from the [desktop JSON examples](#claude-desktop). Reload the window, enable BioMathKit and start a fresh conversation.

```json
{
  "mcpServers": {
    "biomathkit": {
      "command": "biomathkit",
      "args": ["mcp"]
    }
  }
}
```

The terminal can also read Cursor settings. Check for an existing entry before adding another one. A hosted agent cannot launch a process on your own computer.

## Test the connection

Try this in a fresh conversation. The values are synthetic.

> Use BioMathKit’s calculate_body_composition tool with method bmi for a 35-year-old adult, 175 cm tall and weighing 70 kg. Show the original JSON result, the method version and any warnings.

Look for a real tool invocation. Compare `result.bmi_kg_m2` with the terminal example. If the agent only gives prose, check the tool log before relying on the answer. A tool can run successfully and the model can still [report a different number](https://biomathkit.com/articles/when-claude-reported-6-9).

## Run with uvx

For an isolated launch without a persistent tool installation, use this command in an MCP client. It also works as a first-run test in a terminal. The process waits for input until the client disconnects or you press Ctrl+C.

```sh
uvx --python 3.13 --with "biomathkit[mcp],tzdata" biomathkit==3.0.0rc1 mcp
```

The base package leaves the MCP dependency optional. Keep the `--with` argument. The first launch downloads dependencies and may exceed the client timeout. To prepare the environment, run the same command with `verify` in place of `mcp` first.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Command not found | Run `uv tool update-shell` and open a new terminal. Check `uv tool dir --bin`. Use an absolute executable path in a desktop app. |
| macOS builds a dependency | On Intel Macs, a dependency such as [cryptography](https://cryptography.io/en/latest/installation/) may need a source build. Install Apple’s command line tools with `xcode-select --install` if missing. With Homebrew install `brew install rust openssl@3 pkgconf`. Set `export OPENSSL_DIR="$(brew --prefix openssl@3)"` and retry. |
| A blank terminal after starting MCP | Stdio is waiting for a client. Stop it with Ctrl+C and let the client start its own process. |
| Missing MCP or solver dependency | Reinstall with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp,optimization]==3.0.0rc1"`. Restart the client. |
| A method needs a reference file | Follow the [optional data guide](methods.md#optional-reference-files). Set `BIOMATHKIT_DATA_DIR` to the verified folder in the MCP client’s server environment. A desktop app may not inherit shell variables. |
| A client shows only some tools | Check its tool limits, permissions and server selection. Try the BMI tool first. |
| The Python import fails | uv tools live outside your notebook’s Python environment. Install BioMathKit in the interpreter that runs your code. |

To uninstall the persistent tool, remove the client entry and run `uv tool uninstall biomathkit`. This does not remove any separately installed Python library.

## Privacy and interpretation

The local calculator needs no remote service. A cloud model or AI client may still transmit prompts, arguments and results or retain a history. Check inference, logging, telemetry and cloud fallback settings. Keep personal measurements out of shared prompts, command histories and issue reports. BioMathKit is for research and education and has not undergone independent clinical validation.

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

## Tool requests

Use the standard `tools/list` operation to discover input schemas. With 2.5.0 or 2.6.x in **full mode**, individual tool names correspond to the [calculator IDs](calculators.md) with underscores replacing hyphens. Each takes a single object named `inputs`. See [the grouped example](#make-a-direct-call) for the new layout.

```json
{"name":"bmi","arguments":{"inputs":{"age_years":35,"weight_kg":70,"height_cm":175}}}
```

Read the structured result, method version and warnings. Treat protocol errors and tool errors separately. Never silently fill missing laboratory units or make up a sample’s fasting status.

## Remote HTTP

The built-in MCP server uses local stdio. The separate [HTTP API](api.md) exposes the calculator endpoints under `/v2/`. It does not serve a remote MCP endpoint at `/mcp/`. A hosted agent that cannot start local processes needs a separate integration. For shared HTTP deployments, use HTTPS, client authentication and the [operator guide](operations.md).
