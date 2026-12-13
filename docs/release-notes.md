# Releases and migration

BioMathKit 2.0.0rc2 is a [research preview](https://github.com/tar1na/biomathkit/releases/tag/v2.0.0rc2). Install it with `python -m pip install "biomathkit==2.0.0rc2"`. The [stable documentation](https://tar1na.github.io/biomathkit/) covers 1.0.0. Use the [changelog](../CHANGELOG.md), [input guide](audit.md), [verification results](verification.md) and [maintainer checklist](../CONTRIBUTING.md). The reference examples are synthetic.

## Upgrade and rollback

Keep the previous Compose file, its configuration, the Caddy volume and the mounted secrets. Verify checksums and test the new digest in isolation. Keep keys stable during the upgrade and verify authenticated access with synthetic inputs. Restore the previous Compose file and image digest to roll back. The calculation service stores no patient database.

## Files to check

A stable release includes the versioned wheel, source distribution, exact source archive, deployment kit, OpenAPI and documentation, platform inventories, checksums and build attestations. Match the pulled digest with image.txt and verify SHA256SUMS before installing.
