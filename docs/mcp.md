# Connect BioMathKit to an AI agent

BioMathKit is a local [Model Context Protocol](https://modelcontextprotocol.io/) server. Your agent starts `biomathkit mcp`, sends structured requests over stdio and reads the returned values. It does not need a listening port, a BioMathKit account or an API key. The AI client may have its own account requirements.

[Check a recorded AI answer in the live demo](https://biomathkit.com/demo). Inspect the original tool output, then run the same check in Python.

[Tool layouts](#choose-a-tool-layout) · [Mac](#mac) · [Windows](#windows) · [Codex](#codex) · [Claude Code](#claude-code) · [Claude Desktop](#claude-desktop) · [Grok Build](#grok-build) · [Test the connection](#test-the-connection) · [Troubleshooting](#troubleshooting)

**Using Claude Desktop?** [Install the extension](#claude-desktop) without a terminal. For other clients, [install the stable CLI](#install-once) or use [one-command setup](#one-command-client-setup) from the preview checkout.

## What happens when you call a tool?

The local stdio server runs calculations in memory and can read installed reference files. It does not update records, send data to external services, require an API key or impose a request quota. An AI client may still forward or log your inputs. These statements apply to local MCP. Shared HTTP deployments have [separate access controls](operations.md).

- Check the tool error before using a result. The selected method validates its own fields, units and age range. Ask about missing inputs rather than guessing them.
- Inspect `quality` for missing or estimated data, `warnings` for problems affecting this result, `notes` for context and `evidence` for the sources and reference files. Complete inputs do not establish clinical validity.
- Show warnings when present. Include notes only when they help explain the result. Skip empty headings in prose. Preserve both arrays when returning JSON. Ask for the calculator’s `limitations` through discovery when checking method applicability.
- A successful call can still report an issue. For a lab conversion, check the comparator and `observation.issue`. For an optimization, use a plan only when `result.status` is `optimal`. The solver accepts one request at a time and requires the optimization extra.

## Selecting a calculation

`find_calculator` can accept `provided_fields` with measurement **names** only. Supply a specific method or question and inspect `status`, `missing_fields` and `stop`. Use the matched schema for units and conditional requirements. When the result is ambiguous, ask which method applies. If data are missing, ask for them. If the method is unavailable or disabled, explain that limitation and stop. Never retry by silently changing equations.

For a separate local server with ten additional methods, use `biomathkit mcp --include-specialist`. This yields 23 grouped or 127 full tools with these methods enabled. Compact and search still expose five and two. The server controls availability for discovery, calls and verification. See [eligibility and configuration](prevention.md).

## Choose a tool layout

BioMathKit 3.1.0 groups 117 calculators into **21 tools** by default. See the [three additional methods](legacy-methods.md). It requires FastMCP 4.2.9 or later in the 4.x series. The installation commands below include this dependency.

**Using a local model?** On 198 laboratory questions, Gemma 4 scored 16.7% alone and 74.2% with full mode. With the skill and verification available, it reached 78.3%. Compact mode scored highest on the separate health questions. [Compare all four layouts](benchmark.md#gemma-4-across-mcp-layouts).

**Upgrading from 2.5.0?** For clients that already call `bmi`, `lipid_panel` or other individual tools, keep the old names by setting the command to `biomathkit` and the arguments to `["mcp", "--mode", "full"]`. The default grouped layout uses different tool names and an explicit method. Restart the client and refresh its tool list after changing versions or modes.

| Mode | Visible tools | How the agent calls a calculator |
|---|---:|---|
| `grouped` | 21 | Choose a domain and a method. Use `find_calculator` only if needed. |
| `full` | 117 | Call the original typed tool directly with `inputs`. Useful when the client can handle a large catalog or already uses individual names. |
| `compact` | 5 | Use `find_calculator`, `describe_calculator` and `calculate`. Single lab conversions and answer verification also have dedicated tools. |
| `search` | 2 | Find a registered calculator, then use `calculate` with its ID and inputs. |

Use `biomathkit mcp --mode full` or the equivalent spelling `biomathkit mcp --model full` after installation. For a CLI registration, append the flag to the server command, for example `codex mcp add biomathkit -- biomathkit mcp --mode full`. A server started manually waits for messages on standard input. The layouts change discovery only. They are not access controls. Every layout can run the same calculators, subject to the same input requirements, reference files and optional dependencies.

For a limited comparison of tool selection, input accuracy, final numbers, latency and token use, see the [four-mode pilot](../benchmarks/mcp/README.md). Full mode gave the highest final-number accuracy in that single-model run. The two search-based layouts used the fewest prompt tokens.

### Compact MCP for local models

Start the server with `biomathkit mcp --mode compact`. Forward the server’s initialization instructions and the tool schemas to the model. The instructions include an index of enabled calculator IDs with short distinctions between related methods. The `calculate.calculator` schema also lists the IDs in `examples` for clients that omit server instructions. This adds context to the first turn and can save a second lookup.

1. Choose the output you need. A nutrient amount in food goes to `nutrient-conversion` for unit conversions or `daily-intake` for a sum across sources. A concentration measured in blood goes to `lab-conversion`.
2. Call `find_calculator` with the exact ID as `query` to get its fields. When the task is unclear, search by purpose and check `status` and `stop` first. Do not send measurements in the search text.
3. Pass the original quantities to the returned tool. In nutrient maps, keep the unit suffix, for example `fiber_g` or `magnesium_mg`. The lookup supplies the vocabulary. Each method still checks which forms and reference profiles apply.
4. Read the actual result, unit and warnings. If `convertible` is false, report the limitation. Never turn a missing value into zero.

For a client that expects one machine-readable object, put the format requirement last in the client instructions. For example, “Emit raw JSON only. No Markdown or code fences. Start with `{` and end with `}`.” Keep the full tool response available for verification. A valid JSON object can still contain the wrong number.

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

For stable 3.1.0 choose your operating system below. Install once for the CLI and your MCP clients. If updating a uv tool installation, add `--force` after `uv tool install` and keep any extras you need. The initial download requires internet access. Calculations run locally.

### Mac

With Homebrew on macOS, skip the first line if `uv --version` already works. On Linux or a Mac without Homebrew, [install uv](https://docs.astral.sh/uv/getting-started/installation/) first and start at the second line.

```sh
brew install uv
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.1.0"
uv tool update-shell
```

Open a **new terminal** so the shell picks up the tool directory.

```sh
biomathkit verify
command -v biomathkit
```

Save the path printed by the last command. Desktop apps sometimes have a different search path. On Intel Macs, see [build prerequisites](#troubleshooting) if the first install takes several minutes.

### Windows

In PowerShell, install [uv with WinGet](https://docs.astral.sh/uv/getting-started/installation/#winget) if needed.

```powershell
winget install --id astral-sh.uv -e
```

Reopen PowerShell before continuing.

```powershell
uv tool install --python 3.13 --with tzdata "biomathkit[api,mcp]==3.1.0"
uv tool update-shell
```

Open a **new PowerShell window** and check the installation.

```powershell
biomathkit verify
(Get-Command biomathkit).Source
```

The last line prints the path to `biomathkit.exe`. The extra `tzdata` supplies the time zones used in sleep calculations.

If your client runs inside WSL, install BioMathKit in that environment and use the Linux executable path.

### Check the installation

Stable 3.1.0 reports **117 calculation contracts** and **2/2 bundled datasets**. The other eleven files are optional. To try the same synthetic calculation outside an agent, run

```sh
biomathkit calculate bmi --age-years 35 --height-cm 175 --weight-kg 70
```

The BMI is about 22.86 kg/m². To run a local HTTP server separately, use `biomathkit serve` and visit [the local API documentation](http://127.0.0.1:8000/docs). Press Ctrl+C to stop it. See [local setup](../README.md#quick-start) for the Python library and notebook.

## One-command client setup

Run `biomathkit version` to confirm you have 3.1.0. Install the CLI with the MCP extra before registering a client.

Close your client first. To preview a change without writing anything, try `biomathkit install claude-desktop --dry-run`. Then run one command from this table for each client you need.

| Client | Command |
|---|---|
| Claude Desktop, manual configuration | `biomathkit install claude-desktop` |
| Claude Code | `biomathkit install claude-code` |
| Codex CLI and desktop | `biomathkit install codex` |
| Grok Build Terminal | `biomathkit install grok-build` |
| Grok Build Agents Window (formerly Cursor) | `biomathkit install grok-build-desktop` |

The installer registers the absolute path to the current BioMathKit executable with `mcp` as its argument. It writes one user-level entry, leaves project files alone and runs no client commands. It does not install the AI application or the separate Claude Desktop extension. Use only one registration per client. Grok Build Terminal can inherit Claude Code and Agents Window settings. Run `grok mcp list` before adding another entry.

To select the tool layout, append `--mode grouped`, `--mode full`, `--mode compact` or `--mode search` on first install. For example, `biomathkit install codex --mode full` gives direct tool access. Repeating an identical registration makes no changes. The installer refuses a different entry under the same name, a symbolic link or a configuration it cannot safely merge. Keep backups private because settings may contain credentials.

| Client | Default user file |
|---|---|
| Claude Desktop | See [platform paths](#manual-claude-desktop-setup) |
| Claude Code | `~/.claude.json` |
| Codex | `~/.codex/config.toml` |
| Grok Build Terminal | `~/.grok/config.toml` |
| Grok Build Agents Window | `~/.cursor/mcp.json` |

If set, `CLAUDE_CONFIG_DIR`, `CODEX_HOME` and `GROK_HOME` select their respective configuration directories. Restart the client and [test the connection](#test-the-connection). To undo, remove only the `biomathkit` entry or table. If there are no subsequent edits to preserve, you can restore the private `.bak` file printed during setup. Reopen the app afterward.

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

[Download BioMathKit for Claude Desktop](https://github.com/tar1na/biomathkit/releases/download/v3.1.0/biomathkit-3.1.0.mcpb) · [SHA-256 checksum](https://github.com/tar1na/biomathkit/releases/download/v3.1.0/biomathkit-3.1.0.mcpb.sha256)

This **unsigned custom extension** for macOS and Windows installs the meal optimizer automatically. Reinstall from the link above if you have an earlier build, then restart Claude Desktop.

Use a current [Claude Desktop](https://claude.ai/download). Claude manages Python and dependencies through uv, so you can skip the terminal installation. Allow network access for the initial download.

1. In **Settings → Desktop app**, select **Manage** beside **Extensions**. Older layouts use **Settings → Extensions**.
2. Open **Advanced settings**. Under **Extension Developer**, select **Install Extension…** and choose the downloaded `.mcpb` file.
3. Review the publisher and permissions, install and enable BioMathKit. Open a new chat and select **+ → Connectors** to check the available tools.

Use only one registration for Claude Desktop. If your organization disables custom extensions, check with your administrator. See [Anthropic’s local MCP guide](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop).

**Check a calculation.** Ask Claude to convert a synthetic creatinine value of 1.1 mg/dL to µmol/L using BioMathKit. Open the tool output and verify **97.24 µmol/L**. The calculation is local. Your AI provider can still receive prompts and tool calls.

**Check installation.** Under **Settings → Desktop app → Manage** beside **Extensions**, inspect **Local MCP servers**. Older layouts show server status in **Settings → Developer** under **This computer**. Restart the app if the tools are missing. Connection logs are under `~/Library/Logs/Claude` on macOS and `%LOCALAPPDATA%\Claude\logs` on Windows. Inspect `mcp.log` and `mcp-server-NAME.log` locally. Keep logs private.

**Inspect the extension.** The [MCPB format](https://github.com/modelcontextprotocol/mcpb/blob/main/MANIFEST.md#uv-runtime-v04) uses a small ZIP archive. The launcher requests Python 3.13 and the locked stable MCP dependencies. It includes BioMathKit from the 3.1.0 release wheel and exposes 21 grouped tools. The locked dependencies include SciPy for optimization. Optional datasets are separate. Compare the downloaded checksum with `shasum -a 256 biomathkit-3.1.0.mcpb` on macOS or `Get-FileHash .\biomathkit-3.1.0.mcpb -Algorithm SHA256` in PowerShell. To reproduce this build, check out `v3.1.0`, run `uv build --wheel --out-dir dist`, then run `python scripts/mcpb.py dist`.

### Manual Claude Desktop setup

For another tool layout or an installed CLI, use the [one-command installer](#one-command-client-setup) or edit [Claude’s local MCP configuration](https://modelcontextprotocol.io/docs/develop/connect-local-servers) directly. If you already installed the extension, remove it before registering the command. Quit the app before editing the file.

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

Fully quit and reopen the app, then start a new conversation and open **+ → Connectors**. Remove only this entry and restart the app to disconnect.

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

Look for a successful handshake and **21 tools discovered** by default or **117** in full mode with BioMathKit 3.1.0. Use `grok mcp list` to check for duplicates or `grok mcp remove biomathkit` to remove the entry. Manual configuration in `~/.grok/config.toml` uses the same TOML block as Codex.

### Agents Window and Cursor

The [Grok Build Agents Window](https://docs.grok.com/build/agents-window/mcp) uses the Cursor-compatible `mcp.json` format. Use `.cursor/mcp.json` in the project or `~/.cursor/mcp.json` for your user. On Windows the user file is `%USERPROFILE%\.cursor\mcp.json`. Merge the following entry into your existing server configuration. If needed, use the full path from the [desktop JSON examples](#manual-claude-desktop-setup). Reload the window, enable BioMathKit and start a fresh conversation.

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

Try this in a fresh conversation or [choose another example](#mcp-examples). The values are synthetic.

> Use BioMathKit to calculate BMI for a 35-year-old adult, 175 cm tall and weighing 70 kg. Show the original JSON result, the method version and any issues that affect this answer.

Look for a real tool invocation. Compare `result.bmi_kg_m2` with the terminal example. If the agent only gives prose, check the tool log before relying on the answer. A tool can run successfully and the model can still [report a different number](https://biomathkit.com/articles/when-claude-reported-6-9).

### MCP examples

Once connected, ask a question in your own words. These ten examples use synthetic data. Pick one to copy into a new chat, then open the tool call and compare its inputs, units and result with the answer.

**Convert a lab result**

```text
Use BioMathKit to convert a creatinine result of 1.1 mg/dL to µmol/L. Show the calculation and method version. Mention any issues only if they affect this result.
```

**97.24 µmol/L** The conversion is 1.1 × 88.4. A successful conversion does not establish whether the measurement is normal.

**Try another question**

<details>
<summary>Calories and fiber in a serving</summary>

```text
Use BioMathKit to check the required inputs first, then calculate the energy and fiber in a 65 g serving. The label lists 380 kcal and 10 g of fiber per 100 g.
```

**247 kcal and 6.5 g of fiber** Both amounts scale with the portion.

</details>

<details>
<summary>Sleep efficiency</summary>

```text
Use BioMathKit to calculate sleep efficiency. I spent 8 hours in bed and slept for 7 hours and 12 minutes.
```

**90%** 7 hours and 12 minutes is 432 minutes asleep out of 480 minutes in bed.

</details>

<details>
<summary>Caffeine over a day</summary>

```text
Use BioMathKit to calculate daily caffeine intake in mg and mg per kg for a 35-year-old adult weighing 75 kg. They had 90 mg at breakfast, 80 mg at lunch and 55 mg in the afternoon.
```

**225 mg, or 3 mg/kg** These are totals for one day.

</details>

<details>
<summary>Vitamin D units</summary>

```text
Use BioMathKit to convert 1,000 IU of vitamin D on a supplement label to micrograms.
```

**25 µg** This converts a label quantity. It does not recommend a dose.

</details>

<details>
<summary>Sweat rate during a run</summary>

```text
Use BioMathKit to estimate my sweat rate in liters per hour. I’m 35. I weighed 72.4 kg before a 90-minute run and 71.8 kg afterward. I drank 600 mL of water and passed no urine.
```

**0.8 L/hour** The estimate accounts for the drink as well as the change in weight.

</details>

<details>
<summary>Hematocrit over time</summary>

```text
Use BioMathKit to compare two hematocrit results measured the same way. On May 1, 2026 it was 40%, and on June 1, 2026 it was 42%. What changed in percentage points and in relative percent?
```

**+2 percentage points and +5% relative** The relative change uses 40% as the starting value.

</details>

<details>
<summary>Estimated LDL cholesterol</summary>

```text
Use BioMathKit to estimate LDL cholesterol with the Friedewald equation for a 45-year-old. The fasting results are total cholesterol 200, HDL 50 and triglycerides 150, all in mg/dL.
```

**120 mg/dL** This is an estimate based on a fasting sample.

</details>

<details>
<summary>Waist-to-height ratio</summary>

```text
Use BioMathKit to calculate the waist-to-height ratio for an adult aged 35 who is 180 cm tall, weighs 78 kg and has an 81 cm waist.
```

**0.45** The two measurements must use the same units.

</details>

<details>
<summary>When the AI should ask for more information</summary>

```text
Use BioMathKit to calculate BMI for a 35-year-old who weighs 70 kg. No height is available.
```

**The assistant should ask for height.** Age and weight alone are insufficient to calculate BMI.

</details>

For a longer example, [compare three LDL equations](../README.md#compare-the-equations) on the same fasting sample. If the assistant answers from memory, ask it to run BioMathKit and show the original response.

## Run with uvx

For an isolated launch without a persistent tool installation, use this command in an MCP client. It also works as a first-run test in a terminal. The process waits for input until the client disconnects or you press Ctrl+C.

```sh
uvx --python 3.13 --with "biomathkit[mcp],tzdata" biomathkit==3.1.0 mcp
```

The base package leaves the MCP dependency optional. Keep the `--with` argument. The first launch downloads dependencies and may exceed the client timeout. To prepare the environment, run the same command with `verify` in place of `mcp` first.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Command not found | Run `uv tool update-shell` and open a new terminal. Check `uv tool dir --bin`. Use an absolute executable path in a desktop app. |
| macOS builds a dependency | On Intel Macs, a dependency such as [cryptography](https://cryptography.io/en/latest/installation/) may need a source build. Install Apple’s command line tools with `xcode-select --install` if missing. With Homebrew install `brew install rust openssl@3 pkgconf`. Set `export OPENSSL_DIR="$(brew --prefix openssl@3)"` and retry. |
| A blank terminal after starting MCP | Stdio is waiting for a client. Stop it with Ctrl+C and let the client start its own process. |
| Missing MCP or solver dependency | Reinstall with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp,optimization]==3.1.0"`. Restart the client. |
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

Or try this prompt with the skill enabled.

> Use $biomathkit to calculate the energy and fiber in 150 g of food A (160 kcal and 4 g fiber per 100 g) and 50 g of food B (60 kcal for my portion, fiber unreported). Show the full result and explain what is missing.

The [worked example](https://github.com/tar1na/biomathkit/blob/main/skills/biomathkit/examples/nutrition.md) shows **300 kcal**, **6 g of known fiber** and a **null fiber total**. You can also try [a lipid divisor](https://github.com/tar1na/biomathkit/blob/main/skills/biomathkit/examples/lipid-panel.md) or [bedtimes across midnight](https://github.com/tar1na/biomathkit/blob/main/skills/biomathkit/examples/sleep.md).

If your client can render a structured response directly, show that object alongside the explanation. The agent can choose the right method and still misreport the answer. In [one benchmark case](https://github.com/tar1na/biomathkit/blob/v2.0.1/benchmarks/calculations/results.md#q48--laboratory), the tool returned a divisor of 7.0 and the model wrote 6.9. The benchmark predates this skill and did not measure its effect.

## Tool requests

Use the standard `tools/list` operation to discover input schemas. With 2.5.0 or 2.6.x in **full mode**, individual tool names correspond to the [calculator IDs](calculators.md) with underscores replacing hyphens. Each takes a single object named `inputs`. See [the grouped example](#make-a-direct-call) for the new layout.

```json
{"name":"bmi","arguments":{"inputs":{"age_years":35,"weight_kg":70,"height_cm":175}}}
```

Read the structured result, method version and warnings. Treat protocol errors and tool errors separately. Never silently fill missing laboratory units or make up a sample’s fasting status.

## Remote HTTP

The built-in MCP server uses local stdio. The separate [HTTP API](api.md) exposes the calculator endpoints under `/v2/`. It does not serve a remote MCP endpoint at `/mcp/`. A hosted agent that cannot start local processes needs a separate integration. For shared HTTP deployments, use HTTPS, client authentication and the [operator guide](operations.md).
