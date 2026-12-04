# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04
# Prüf-Image für das Repo: Python 3.14, Git, uv und just, damit ci/check.sh und die just-Befehle
# auch ohne lokale Installation laufen. Bauen und benutzen: siehe tools/README.md
FROM python:3.14-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir uv==0.11.3 rust-just==1.43.0 \
 && git config --system --add safe.directory "*"

# Die .venv liegt im Container, nicht im eingehängten Repo; der uv-Cache in einem Volume
ENV UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_CACHE_DIR=/cache/uv \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /repo
CMD ["bash", "ci/check.sh", "all"]
