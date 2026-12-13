# Releases and migration

This 2.5.0 development checkout adds 21 tools across five [implementation stages](../CHANGELOG.md). See the [laboratory guide](laboratory.md) and [source checks](verification.md). No new reference database is needed. The v2 API preserves existing calculation IDs and adds a laboratory catalog to `GET /v2/units`.

[BioMathKit 2.0.2](https://github.com/tar1na/biomathkit/releases/tag/v2.0.2) is the stable software release. Install with `python -m pip install "biomathkit==2.0.2"`. It has not undergone independent scientific review or clinical validation. See [the input guide](audit.md), [verification results](verification.md) and [maintainer checklist](../CONTRIBUTING.md).

Version 2.0.2 adds Windows time-zone data, a [local installation guide](mcp.md), the Claude Code plugin and metadata for MCP directories. The calculator explorer has searchable, keyboard-accessible controls. The 74 calculations and reference files are unchanged.

Version 2.0.1 supports FastMCP 4 alongside FastMCP 3. The MCP adapter now supplies typed results to the serializer. The calculator formulas, reference data and HTTP API are unchanged from 2.0.0.

For the HTTP API, update clients to `/v2`. Read source IDs in `evidence.references` and input completeness in `quality`. [Version 1 documentation](https://tar1na.github.io/biomathkit/v1/) remains available for earlier installations.

## Upgrade and rollback

Keep the previous Compose file, its configuration, the Caddy volume and the mounted secrets. Verify checksums and test the new digest in isolation. Keep keys stable during the upgrade and verify authenticated access with synthetic inputs. Restore the previous Compose file and image digest to roll back. The calculation service stores no patient database.

## Files to check

A stable release includes the versioned wheel, source distribution, exact source archive, deployment kit, OpenAPI and documentation, platform inventories, checksums and build attestations. Match the pulled digest with image.txt and verify SHA256SUMS before installing.
