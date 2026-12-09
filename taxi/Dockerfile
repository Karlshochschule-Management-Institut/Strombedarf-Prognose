# Trainings-Image für die Taxi-Pipeline: nur die Pakete, die fahrtdauer/ zur Laufzeit braucht (Gruppe train in pyproject.toml).
# Bauen, im Wurzelordner:  docker build -f taxi/Dockerfile -t taxi-train:1 .   (oder: just train-build)
FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /usr/local/bin/uv

# Wie in dvc/Dockerfile: Python des Images, Umgebung in /opt/venv. Leise Git-Warnungen von MLflow,
# keine Nutzungsdaten an MLflow, Ausgaben sofort zeigen
ENV UV_PROJECT_ENVIRONMENT=/opt/venv UV_PYTHON_PREFERENCE=only-system UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 \
    PATH=/opt/venv/bin:$PATH \
    GIT_PYTHON_REFRESH=quiet MLFLOW_DISABLE_TELEMETRY=true PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml uv.lock ./
# Cache-Volume für uv: bei neuer uv.lock werden nur geänderte Pakete neu geladen
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-default-groups --only-group train --no-install-project
COPY taxi/fahrtdauer/ fahrtdauer/
# params.yaml liest die Pipeline aus dem Arbeitsordner, ohne sie bricht python -m fahrtdauer.pipeline ab
COPY taxi/params.yaml .
CMD ["python", "-m", "fahrtdauer.pipeline"]
