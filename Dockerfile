FROM python:3.14-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e AS base
ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
WORKDIR /app
FROM base AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock README.md LICENSE THIRD_PARTY.md ./
COPY licenses ./licenses
RUN uv sync --locked --all-extras --no-dev --no-install-project
COPY biomathkit ./biomathkit
RUN uv sync --locked --all-extras --no-dev --no-editable
FROM base
ARG BIOMATHKIT_REVISION=development
ENV BIOMATHKIT_REVISION=$BIOMATHKIT_REVISION BIOMATHKIT_HOST=0.0.0.0
LABEL org.opencontainers.image.source="https://github.com/tar1na/biomathkit" org.opencontainers.image.licenses="AGPL-3.0-only" org.opencontainers.image.revision=$BIOMATHKIT_REVISION
COPY --from=build /app/.venv /app/.venv
USER 10001:10001
RUN biomathkit verify
EXPOSE 8000
HEALTHCHECK --interval=10s --start-period=15s --timeout=4s --retries=3 CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/ready',timeout=3)"]
CMD ["biomathkit","serve"]
