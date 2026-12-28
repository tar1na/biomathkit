# Releases and migration

## BioMathKit 3.1.0

Three new calculators bring the standard catalog to **117**. The 21 grouped MCP tools and all previous HTTP routes remain available. No additional reference files are needed for the new methods.

- `resting-energy-ffm` estimates adult resting energy expenditure with the Cunningham 1991 equation. Supply fat-free mass or paired weight and body fat percentage.
- `efsa-water` looks up population adequate intake from food and beverages from age two under moderate conditions.
- `framingham-heart-age` presents general ten-year cardiovascular risk alongside the equivalent age or a reporting bound for adults aged 30–74 without prior cardiovascular disease.

The [evidence review](legacy-methods.md) covers 31 legacy requests and wrist-based frame size. It documents the independent numerical checks, a published rounding discrepancy and reasons for excluding unsupported scores. Heart age is a risk communication tool. These methods cannot determine individual treatment or hydration needs.

Upgrade with `python -m pip install --upgrade "biomathkit==3.1.0"` or `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp,optimization]==3.1.0"`. Run `biomathkit verify` and refresh the tool list in your AI client.

[Claude Desktop extension](https://github.com/tar1na/biomathkit/releases/download/v3.1.0/biomathkit-3.1.0.mcpb) · [Checksum](https://github.com/tar1na/biomathkit/releases/download/v3.1.0/biomathkit-3.1.0.mcpb.sha256)

## BioMathKit 3.0.2

BioMathKit 3.0.2 improves how AI assistants choose calculators and report results. It keeps the 114 standard calculators, 10 opt-in specialist methods and existing `/v2` routes.

- Compact MCP now distinguishes choosing the cheapest portions that meet nutrition targets from totaling a meal with known quantities. For the [lunch benchmark](https://biomathkit.com/#nutrition-benchmark), use the optimization extra.
- The [Claude Desktop extension](https://biomathkit.com/downloads/biomathkit-3.0.2.mcpb) installs the optimizer automatically and exposes 21 grouped tools.
- Results reserve `warnings` for issues specific to the calculation. Explanatory context appears in `notes`. General method limitations remain available through the catalog and MCP discovery.
- Answer verification reports mismatches and preserves the original notes, warnings and estimated inputs.

**Client compatibility.** Clients that reject unknown response fields should refresh their schemas for `notes` and the verification result’s `original_notes`. Both `notes` and `warnings` can be empty lists. Hide empty headings when displaying results.

Upgrade with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp,optimization]==3.0.2"`, run `biomathkit verify` and restart your AI client.

## BioMathKit 3.0.1

BioMathKit now offers **114 standard calculators** and **10 opt-in specialist methods**. The HTTP API keeps its `/v2` paths.

- Compact MCP lists the available calculator IDs before the first search. Agents get clearer routing between lab concentrations, supplement amounts, food diaries and dated measurements. The default grouped layout exposes 21 tools.
- Connect a client with `biomathkit install` and the client name. Use `--dry-run` to inspect the proposed change. The release includes an unsigned Claude Desktop extension.
- The 19 new standard methods cover dietary comparisons, supplement schedules, exercise, sleep, body measurements, home pressure and pregnancy dates. Specialist methods require explicit opt-in.
- The preventive health benchmark records the 3.0.0rc1 development runs. Its results describe those model deployments and do not establish clinical validity.

Upgrade with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp]==3.0.1"`, then run `biomathkit verify` and restart your AI client.

## BioMathKit 2.6.2

The MCP tools now explain how to choose a supplement calculation and when to check a reported answer.

- `calculate_supplements` distinguishes EU label salt from pure sodium chloride and explains how missing amounts and upper limits affect a result.
- `verify_answer` points to the right tool for a fresh lipid calculation in grouped, full and compact modes. It also explains when a numeric match leaves the unit unchecked.
- The laboratory benchmark explorer includes the saved full MCP results and keyboard-accessible filters. The study used 2.6.1.
- The 95 calculation methods and reference files are unchanged from 2.6.1.

Update with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp]==2.6.2"` and restart your MCP client.

[MCP guide](mcp.md) · [Benchmark](benchmark.md) · [Software verification](verification.md)

For research and education. This release has not undergone independent scientific review or clinical validation.

## BioMathKit 2.6.1

Agents can now see how to choose a calculation, which units to supply and how to interpret warnings before making a call.

- All four MCP modes identify read-only, non-destructive, idempotent tools that run locally without network requests.
- The 18 grouped tools include descriptions for all 439 named input fields, including fields inside panels and other nested inputs.
- The guide explains when to use a related tool, how invalid inputs are handled and what an MCP client may log or forward.

The 95 calculation methods and reference data are unchanged from 2.6.0.

Update with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp]==2.6.1"` and restart your MCP client.

[MCP guide](mcp.md) · [Software verification](verification.md)

For research and education. This release has not undergone independent scientific review or clinical validation.

## BioMathKit 2.6.0

BioMathKit 2.6.0 groups 95 calculators into 18 MCP tools. Each domain advertises its methods and input fields before the first call.

**Existing MCP clients** can keep all 95 individual names by launching `biomathkit mcp --mode full` or using `["mcp", "--mode", "full"]` as the server arguments. The alias `--model full` also works. Compact and search modes expose five and two tools.

- Find calculators by purpose, acronym, age or population. Inspect exact schemas and eligibility before supplying measurements.
- Use FastMCP 4.2.9 or newer in the 4.x series with validation error redaction.
- The calculation methods, reference files and Python and HTTP interfaces are unchanged from 2.5.0.

Install or update with `uv tool install --force --python 3.13 --with tzdata "biomathkit[api,mcp]==2.6.0"`. Restart the client after updating.

[Migration guide](mcp.md) · [Local model comparison](https://github.com/tar1na/biomathkit/tree/v2.6.0/benchmarks/mcp) · [Software verification](verification.md)

For research and education. This release has not undergone independent scientific review or clinical validation.

## BioMathKit 2.5.0

[BioMathKit 2.5.0](https://github.com/tar1na/biomathkit/releases/tag/v2.5.0) adds 21 tools. Install with `python -m pip install "biomathkit==2.5.0"`. Existing v2 calculation IDs remain available. No new reference database is needed. Use `GET /v2/units` to discover analyte-specific conversions and read the [laboratory guide](laboratory.md).

[Compare three AI models](benchmark.md) on 198 shared laboratory questions. [Software verification](verification.md) includes numerical comparisons with public reference data. This release has not undergone independent scientific review or clinical validation.

Version 2.0.2 adds Windows time-zone data, a [local installation guide](mcp.md), the Claude Code plugin and metadata for MCP directories. The calculator explorer has searchable, keyboard-accessible controls. The 74 calculations and reference files are unchanged.

Version 2.0.1 supports FastMCP 4 alongside FastMCP 3. The MCP adapter now supplies typed results to the serializer. The calculator formulas, reference data and HTTP API are unchanged from 2.0.0.

For the HTTP API, update clients to `/v2`. Read source IDs in `evidence.references` and input completeness in `quality`. [Version 1 documentation](https://tar1na.github.io/biomathkit/v1/) remains available for earlier installations.

## Upgrade and rollback

Keep the previous Compose file, its configuration, the Caddy volume and the mounted secrets. Verify checksums and test the new digest in isolation. Keep keys stable during the upgrade and verify authenticated access with synthetic inputs. Restore the previous Compose file and image digest to roll back. The calculation service stores no patient database.

## Files to check

A stable release includes the versioned wheel, source distribution, exact source archive, deployment kit, OpenAPI and documentation, platform inventories, checksums and build attestations. Match the pulled digest with image.txt and verify SHA256SUMS before installing.
