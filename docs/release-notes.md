# Releases and migration

Get [BioMathKit 1.0.0](https://github.com/tar1na/biomathkit/releases/tag/v1.0.0) or install it from [PyPI](https://pypi.org/project/biomathkit/). This research software has not undergone independent scientific review or clinical validation. See the [changelog](../CHANGELOG.md) for versioned changes, [migration register](audit.md) for old routes and [maintainer checklist](../CONTRIBUTING.md) for release gates.

## Upgrade and rollback

Keep the previous Compose file, its configuration, the Caddy volume and the mounted secrets. Verify checksums and test the new digest in isolation. Keep keys stable during the upgrade and verify authenticated access with synthetic inputs. Restore the previous Compose file and image digest to roll back. The calculation service stores no patient database.

## Files to check

A stable release includes the versioned wheel, source distribution, exact source archive, deployment kit, OpenAPI and documentation, platform inventories, checksums and build attestations. Match the pulled digest with image.txt and verify SHA256SUMS before installing.
