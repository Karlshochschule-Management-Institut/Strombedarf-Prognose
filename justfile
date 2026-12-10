# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04
# Befehle für das Repo / commands for this repo. Übersicht / list: just
# Voraussetzung / requires: just, uv; für Container docker oder podman (CONTAINER=podman just …)

set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

ruff := "ruff@0.17.6"
container := env("CONTAINER", "docker")
autor := env("AUTOR", "unbekannt")
mlflow_uri := "http://host.docker.internal:5050"

# Befehle anzeigen / list recipes
default:
    @just --list

# .venv mit Python 3.14, Projekt- und Testpakete / create .venv with project and test packages
setup:
    uv sync --all-groups

# Code formatieren, Markdown umbrechen / format code, wrap Markdown
fmt:
    uvx {{ruff}} format .
    uv run --no-project python tools/md_zeilen.py

# Linting, mit --fix wo möglich / lint, fixing what can be fixed
lint *args:
    uvx {{ruff}} check {{args}} .

# Tests mit Coverage wie in der CI / tests with coverage as in CI
test:
    bash ci/check.sh tests

# Alles prüfen wie in der CI / run all CI checks
check:
    bash ci/check.sh all

# MLflow starten, Oberfläche http://localhost:5050 / start MLflow
mlflow-up:
    {{container}} compose -f mlflow/compose.yaml up -d

# MLflow anhalten, Läufe bleiben / stop MLflow, runs are kept
mlflow-stop:
    {{container}} compose -f mlflow/compose.yaml stop

# Das eine Werkzeug-Image (dvc/Dockerfile) bauen, Kontext ist der Wurzelordner / build the one tool image
dvc-build tag="shango-dvc:1":
    {{container}} build -f dvc/Dockerfile -t {{tag}} .

# Trainings-Image der Taxi-Pipeline bauen (taxi/Dockerfile) / build the taxi training image
train-build tag="taxi-train:1":
    {{container}} build -f taxi/Dockerfile -t {{tag}} .

# Shell im Container, Repo unter /work, Arbeitsordner taxi / shell in the container for taxi
taxi-shell tag="shango-dvc:1":
    {{container}} run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI={{mlflow_uri}} --mount "type=bind,src=.,target=/work" -w /work/taxi {{tag}}

# Shell im selben Image, Arbeitsordner team / shell in the same image for team
team-shell tag="shango-dvc:1":
    {{container}} run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI={{mlflow_uri}} -e AUTOR={{autor}} --mount "type=bind,src=.,target=/work" -w /work/team {{tag}} bash

# Prüf-Image bauen (tools/Dockerfile) / build the check image
tools-build:
    {{container}} build -t shango-tools:1 -f tools/Dockerfile tools

# Alle Prüfungen im Prüf-Image / run all checks in the check image
tools-check:
    {{container}} run --rm -v .:/repo -v shango-cache:/cache shango-tools:1

# Alle lokalen Branches auf upstream/main rebasen / rebase all local branches
rebase-alle basis="upstream/main":
    bash tools/rebase_alle.sh {{basis}}
