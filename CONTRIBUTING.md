# Contributing to BioMathKit

Use synthetic examples only. Keep the scientific core independent of network code. Each new method needs a primary reference, a documented domain, explicit units, a version, a typed contract and a numerical fixture from an independent source. Test boundary behavior and the four public transports. Record removed or superseded methods in the migration register. Report scientific problems with the applicable publication and anonymized reproduction.

```sh
uv sync --locked --all-extras
export BIOMATHKIT_DATA_DIR="$HOME/.local/share/biomathkit/references"
# Once, with permission for the local data, using a fresh destination
uv run --locked --all-extras --with pyreadr --with pandas python -m scripts.prepare_data "$BIOMATHKIT_DATA_DIR" --source /path/to/inputs
uv run --no-sync python -m scripts.docs
uv run --no-sync ruff format .
uv run --no-sync ruff check .
uv run --no-sync mypy --cache-dir=/dev/null biomathkit
uv run --no-sync pytest --cov=biomathkit --cov-report=term-missing
uv run --no-sync coverage report --include='biomathkit/core.py,biomathkit/registry.py,biomathkit/quantities.py,biomathkit/statistics.py,biomathkit/calculators/*' --fail-under=100
uv build
```

Generate the local checkout profile with `uv run --no-sync python scripts/deployment.py --out .`. For a disposable Docker host, build with `docker build -t biomathkit:ci .`, run `uv run --no-sync python scripts/deployment.py --out dist/kit --image biomathkit:ci` and then `bash scripts/rehearse.sh dist/kit`. The rehearsal uses host ports 80, 443 and 8000, a temporary local CA and synthetic inputs. Benchmark a fresh anonymous localhost server using `python scripts/benchmark.py`.

## Release procedure

1. Confirm the repository identity and distribution rights for the code, every source dataset, instrument and dependency. Resolve any pending scientific review. Review history, secrets and deployment documentation before changing repository visibility.
2. Update the package version and changelog, run `uv lock`, regenerate the reference and verify a clean diff. Build and verify the wheel and source distribution in isolated environments.
3. Configure GitHub Packages permissions, the PyPI trusted publisher for `pypi.yml` and the protected `pypi` environment. Do not use permanent publishing credentials.
4. Push a release tag matching the package version. CI tests both architectures, stages a commit-addressed GHCR image, exercises its immutable digest on each architecture and promotes that verified digest. Review the draft, attached kits, notices, provenance and checksums. Mark release candidates as prereleases.
5. Verify package visibility and anonymous pulls before publishing. The published release event sends only the checksummed BioMathKit wheel and sdist to PyPI. Serve the static contents of docs at the chosen domain after DNS and TLS are configured. Site publication is separate from the private calculation service.
6. Rehearse upgrades and rollback with the last supported release. Version 1.0.0 has no earlier stable image. Never replace the content of a released version.

## Local candidate and public repository

Render a Pages preview with `uv run --no-sync python -m scripts.site dist/site-preview` using an empty destination. Open its index locally or serve the folder under the project prefix. The static site checks internal files and anchors. Test the generated TypeScript client with `npm ci --ignore-scripts`, `npm run generate` and `npm run check` inside scripts/sdk-smoke. Start a local server and run `npm test` in the same directory.

Create a fresh local tree using `python scripts/snapshot.py dist/review-tree`. It copies allowlisted release sources, including untracked project files, and excludes private history, caches, experiments and local data. Run Gitleaks with redaction on the exported directory, inspect THIRD_PARTY.md and rerun checks from that directory. Do not expose a review snapshot or its history publicly.

Before publication resolve each entry in release-review.json. Record the version, a reviewer and verifiable evidence of clearance. If a method or dataset cannot be distributed, remove it and all dependent operations, examples and generated references in the release tree, regenerate the registry artifacts and record the exclusion with evidence. Never leave unavailable methods advertised. The review report must contain no personal or private correspondence. Record code ownership and independent scientific review. The project owner expressly waived independent scientific review for version 1.0.0 alone. The waiver cannot be reused for later versions or for third-party rights. At that point prepare the stable package version and run `python scripts/release_gate.py v2.0.0`. Use the clean tree as the initial source for the public repository. Keep the existing private repository, histories and RC archives separate.

## Publisher settings

- Target tar1na/biomathkit. Suggested description: Reproducible health calculations for Python, HTTP and MCP, with published methods, age-specific references and self-hosted deployment.
- Suggested topics include health, nutrition, biomarkers, longevity, growth, pediatrics, python, fastapi, mcp and self-hosted.
- Set required checks for the protected default branch. Configure private security advisories, secret scanning and dependency alerts. Use docs/brand/social.png as the GitHub social preview. Enable GitHub Pages from Actions with the github-pages environment. The expected site root is https://tar1na.github.io/biomathkit/.
- Protect the release and pypi environments with reviewers. Configure a [PyPI pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) for biomathkit, owner tar1na, repository biomathkit, workflow pypi.yml, environment pypi. Check name availability before release. The default release channel requires a reviewed stable tag.
- Inspect the tested registry index, per-platform inventories and deployment proof before approving a draft. Confirm anonymous GHCR pulls on both architectures. Publish the draft from a maintainer account to trigger release workflows. The PyPI and Pages workflows accept an approved stable release tag for a manual retry. Reuse its exact artifacts. Exercise the PyPI install and Pages links after release.

## Local checks and container isolation

Run Python builds, tests and documentation checks directly on macOS. Leave Docker to the native Linux CI jobs or use a disposable Linux VM for a local rehearsal. Disable shared folders, SSH agent forwarding and forwarding of guest application ports. Transfer only the clean review snapshot. Run Docker, Compose and the smoke tests inside the guest, using throwaway keys. Stop the VM after testing. The CI jobs repeat the rehearsal on AMD64 and ARM64 and check the merged image by digest.

The v2.0.0rc2 research prerelease has a dedicated review path. The stable policy stays in force for all stable versions. The preview tag must match the prerelease record, all distribution decisions must be complete, and the documentation must disclose the pending scientific review. GitHub must mark the release as a prerelease. Pages serves it under `/v2/` while retaining the latest stable site at the root.

Both Pages and PyPI check the review record at the selected tag against the default branch release policy before publication, including manual retries.

## Version 2 verification

Use Python 3.12–3.14 and `uv sync --locked --all-extras` for the full suite. Set `BIOMATHKIT_DATA_DIR` to a verified directory as described above. Rebuild the catalog with `uv run --no-sync python -m scripts.docs`. Follow [the external checks](docs/verification.md) and review any difference in coverage, source identity or accuracy before accepting a new edition. Store raw validation records outside the package. The default installation requires no solver or food catalog.
