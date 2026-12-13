.PHONY: setup test check docs build serve
setup:
	uv sync --locked --all-extras
test:
	uv run --no-sync pytest -q --cov=biomathkit --cov-report=term-missing
	uv run --no-sync coverage report --include='biomathkit/core.py,biomathkit/registry.py,biomathkit/lab_units.py,biomathkit/calculators/*' --fail-under=100
check:
	uv run --no-sync ruff check .
	uv run --no-sync ruff format --check .
	uv run --no-sync mypy --cache-dir=/dev/null biomathkit
docs:
	uv run --no-sync python -m scripts.docs
build:
	uv build
serve:
	uv run --no-sync biomathkit serve
.PHONY: site
site: docs
	uv run --no-sync python -m scripts.site dist/site
