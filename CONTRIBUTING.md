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

1. Confirm the repository identity and distribution rights for the code, every source dataset, instrument and dependency. Review history, secrets and deployment documentation before changing repository visibility.
2. Update the package version and changelog, run `uv lock`, regenerate the reference and verify a clean diff. Build and verify the wheel and source distribution in isolated environments.
3. Configure GitHub Packages permissions, the PyPI trusted publisher for `pypi.yml` and the protected `pypi` environment. Do not use permanent publishing credentials.
4. Push a release tag matching the package version. CI tests both architectures, stages a commit-addressed GHCR image, exercises its immutable digest on each architecture and promotes that verified digest. Review the draft, attached kits, notices, provenance and checksums. Mark release candidates as prereleases. `retry.yml` reruns failed check jobs twice, 20 minutes apart, so a run can pass on a later attempt.
5. Verify package visibility and anonymous pulls before publishing. The published release event sends only the checksummed BioMathKit wheel and sdist to PyPI. Serve the static contents of docs at the chosen domain after DNS and TLS are configured. Site publication is separate from the private calculation service.
6. Rehearse upgrades and rollback with the last supported release. Version 1.0.0 has no earlier stable image. Never replace the content of a released version.

## Local candidate and public repository

Render a Pages preview with `uv run --no-sync python -m scripts.site dist/site-preview` using an empty destination. Open its index locally or serve the folder under the project prefix. The static site checks internal files and anchors. Test the generated TypeScript client with `npm ci --ignore-scripts`, `npm run generate` and `npm run check` inside scripts/sdk-smoke. The generator uses TypeScript 5.9.3. The check runs both 5.9.3 and 7.0.2. Start a local server and run `npm test` in the same directory.

The SDK smoke test uses TypeScript 5 as the peer required by `openapi-typescript` and runs TypeScript 7 through the `typescript7` alias. Dependabot skips major version bumps of the generator's `typescript` dependency in this directory. When the generator supports a newer peer, update both together, remove the exception in `.github/dependabot.yml` and check that the compiler commands still test distinct supported versions.

## Release the Node.js SDK

The MIT-licensed client in `packages/client` uses the checked-in standard `docs/openapi.json`. Its version is independent of the engine. Regenerate the API document first when changing the contract. In the client directory, use Node 24 and run `npm ci --ignore-scripts`, `npm test`, `npm run test:api` and `npm run test:pack`. The API check requires `BIOMATHKIT_DATA_DIR` with the optional reference files. It starts an authenticated loopback server and compares synthetic examples against Python. The pack check installs only the release archive outside the checkout and tests the exports, examples and declarations. Keep generated files out of Git.

Run `npm version <version> --no-git-tag-version` in `packages/client` and commit the manifest and lockfile. Push the reviewed commit to main, then push a matching `client-v<version>` Git tag. A stable tag publishes the tested archive to npm with provenance using the `npm` environment and the trusted `npm.yml` workflow. Prerelease tags only build and verify. The first public candidate bootstraps the npm package and its trusted publisher. Never put a long-lived npm token in GitHub. Reserve GitHub release events and `v*` tags for the Python engine.

Create a fresh local tree using `python scripts/snapshot.py dist/review-tree`. It copies allowlisted release sources, including untracked project files, and excludes private history, caches, experiments and local data. Run Gitleaks with redaction on the exported directory, inspect THIRD_PARTY.md and rerun checks from that directory. Do not expose a review snapshot or its history publicly.

Record the package version and distribution decisions in `release-review.json`. Document ownership of the original code and the evidence for each third-party clearance. Remove excluded material and dependent methods, examples and generated references. Keep private correspondence out of the report. Run `python scripts/release_gate.py v3.0.0` with the tag for the version being prepared.

Independent scientific review is optional. Releases do not require a separate scientific approval or waiver. Each method still needs published references, a documented scope, explicit units and numerical tests. Describe the actual review and validation status accurately. Keep the private repository, histories and RC archives separate from the public tree.

## Publisher settings

- Target tar1na/biomathkit. Suggested description: Reproducible health calculations for Python, HTTP and MCP, with published methods, age-specific references and self-hosted deployment.
- Suggested topics include health, nutrition, biomarkers, longevity, growth, pediatrics, python, fastapi, mcp and self-hosted.
- Set required checks for the protected default branch. Configure private security advisories, secret scanning and dependency alerts. Use docs/brand/social.png as the GitHub social preview. Enable GitHub Pages from Actions with the github-pages environment. The expected site root is https://tar1na.github.io/biomathkit/.
- Protect the release and pypi environments with reviewers. Configure a [PyPI pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) for biomathkit, owner tar1na, repository biomathkit, workflow pypi.yml, environment pypi. Check name availability before release. The default release channel requires a reviewed stable tag.
- Inspect the tested registry index, per-platform inventories and deployment proof before approving a draft. Confirm anonymous GHCR pulls on both architectures. Publish the draft from a maintainer account to trigger release workflows. The PyPI and Pages workflows accept an approved stable release tag for a manual retry. Reuse its exact artifacts. Exercise the PyPI install and Pages links after release.

## Local checks and container isolation

Run Python builds, tests and documentation checks directly on macOS. Leave Docker to the native Linux CI jobs or use a disposable Linux VM for a local rehearsal. Disable shared folders, SSH agent forwarding and forwarding of guest application ports. Transfer only the clean review snapshot. Run Docker, Compose and the smoke tests inside the guest, using throwaway keys. Stop the VM after testing. The CI jobs repeat the rehearsal on AMD64 and ARM64 and check the merged image by digest.

Version 2 publishes its site at the project root and under `/v2/` to preserve shared calculator links. The original 1.0.0 guide remains under `/v1/`. The 2.0.0rc2 preview has a dedicated review path. The stable policy stays in force for all stable versions.

Both Pages and PyPI check the review record at the selected tag against the default branch release policy before publication, including manual retries.

## Version 2 verification

Use Python 3.12–3.14 and `uv sync --locked --all-extras` for the full suite. Set `BIOMATHKIT_DATA_DIR` to a verified directory as described above. Rebuild the catalog with `uv run --no-sync python -m scripts.docs`. Follow [the external checks](docs/verification.md) and review any difference in coverage, source identity or accuracy before accepting a new edition. Store raw validation records outside the package. The default installation requires no solver or food catalog.

## Calculator explorer

The search field and dropdowns use [shadcn/ui](https://ui.shadcn.com/) with Radix Select. Their source and lockfile live in `scripts/explorer`. Use Node 24 and run `npm ci`, `npm run build`, `npx playwright install chromium` and `npm test` there. Commit the generated `docs/controls.js`, `docs/controls.css` and `docs/controls-licenses.txt` so the offline explorer works without Node or a network. Set `EXPLORER_URL` to test the hosted explorer.

A normal Pages release or retry uses the checksummed release archive. For a presentation-only refresh of the latest stable v2 release, run the Pages workflow from main with its exact tag and `refresh_ui=true`. The current release gate must pass and the catalog, OpenAPI and evidence must match the released files byte for byte. This updates the explorer, guide navigation and the Quick start, Usage and MCP pages at the root and under `/v2/`. Run the same workflow with the option off to restore the archived interface.

## MCP releases

The [official MCP Registry](https://modelcontextprotocol.io/registry/quickstart) identity is `io.github.tar1na/biomathkit`. The external listing is a separate publication. A successful local validation or GitHub push does not publish a listing.

1. For a new release, synchronize the project version, both version fields in `server.json`, the versions in `plugin/plugin.json` and `plugin/.claude-plugin/plugin.json`, and the uvx package pin in `plugin/mcp.json`. Refresh the versioned examples. Keep the README ownership marker on its own line. Never replace an already published package.
2. Run `python3 scripts/mcp_registry.py` and `mcp-publisher validate server.json`. Run `claude plugin validate .claude-plugin/marketplace.json` and `claude plugin validate plugin`. The [Agent Plugins](https://agent-plugins.org/) package uses the same stdio command as the Claude adapter. Check the CI desktop jobs and inspect the wheel and source metadata. The uvx command uses the optional MCP dependencies and time-zone data. Do not remove the runtime arguments.
3. Complete the regular software release, including the version and redistribution checks. Wait for the new package to be visible on PyPI. The original 2.0.1 upload predates the [PyPI ownership marker](https://modelcontextprotocol.io/registry/package-types) and cannot be registered by editing GitHub alone.
4. From main, run the **MCP Registry** workflow with the released tag and `publish` off. It checks the latest stable release, tagged manifest, version, PyPI description and package extra. Only after these pass, run it again with `publish` on to authenticate via [GitHub OIDC](https://modelcontextprotocol.io/registry/github-actions) and publish. The workflow verifies the versioned registry record. If the read-back fails, check `python3 scripts/mcp_registry.py --registry` before retrying publication.
5. For [Glama](https://glama.ai/mcp/faq), use the GitHub repository and root `glama.json` maintainer metadata for a local-server submission. Confirm listing and ownership through the directory. For the [Grok Build marketplace](https://docs.grok.com/build/agents-window/plugins) or [Claude Code directory](https://code.claude.com/docs/en/plugin-marketplaces), submit the plugin using the appropriate review process. Keep a separate record of each acceptance. No remote endpoint is offered by the marketing site.

A registry or plugin listing describes software distribution. It does not imply medical endorsement or clinical validation.
