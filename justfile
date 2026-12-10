# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04
# Befehle für das Repo / commands for this repo. Übersicht / list: just
# Voraussetzung / requires: just, uv; für Container docker oder podman (CONTAINER=podman just …)

set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

ruff := "ruff@0.17.6"
export CONTAINER := env("CONTAINER", "docker")
container := CONTAINER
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

# --- CI-Stufen: jede ruft genau ein Skript in ci/ auf, wie GitHub Actions / CI stages, one script each ---

# Formatprüfung ohne Änderung (beheben: just fmt) / check formatting
format:
    bash ci/format.sh

# Markdown-Zeilen höchstens 120 Zeichen / check Markdown line length
markdown:
    bash ci/markdown.sh

# DE/EN-Paare vollständig / check DE/EN pairs
parity:
    bash ci/parity.sh

# Linting, mit --fix wo möglich / lint, fixing what can be fixed
lint *args:
    bash ci/lint.sh {{args}}

# Tests mit Coverage, alle Projekte oder z. B. just test team / tests with coverage
test *projekte:
    bash ci/test.sh {{projekte}}

# Image bauen: taxi, dvc, team, tools oder all / build an image
build image="all" tag="":
    bash ci/build.sh {{image}} {{tag}}

# Kandidat trainieren (Internet nötig), z. B. just train 2024-01 30 20 / train a candidate
train monat="2024-01" baeume="" tiefe="":
    bash ci/train.sh {{monat}} {{baeume}} {{tiefe}}

# Freigabe-Prüfung des Kandidaten gegen den champion / gate the candidate
gate pruefmonat="2024-03":
    bash ci/gate.sh {{pruefmonat}}

# Alles prüfen wie in der CI (ohne Build) / run all CI checks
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
    bash ci/build.sh dvc {{tag}}

# Trainings-Image der Taxi-Pipeline bauen (taxi/Dockerfile) / build the taxi training image
train-build tag="taxi-train:1":
    bash ci/build.sh taxi {{tag}}

# Shell im Container, Repo unter /work, Arbeitsordner taxi / shell in the container for taxi
taxi-shell tag="shango-dvc:1":
    {{container}} run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI={{mlflow_uri}} --mount "type=bind,src=.,target=/work" -w /work/taxi {{tag}}

# Shell im selben Image, Arbeitsordner team / shell in the same image for team
team-shell tag="shango-dvc:1":
    {{container}} run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI={{mlflow_uri}} -e AUTOR={{autor}} --mount "type=bind,src=.,target=/work" -w /work/team {{tag}} bash

# Prüf-Image bauen (tools/Dockerfile) / build the check image
tools-build:
    bash ci/build.sh tools

# Alle Prüfungen im Prüf-Image / run all checks in the check image
tools-check:
    {{container}} run --rm -v .:/repo -v shango-cache:/cache shango-tools:1

# Alle lokalen Branches auf upstream/main rebasen / rebase all local branches
rebase-alle basis="upstream/main":
    bash tools/rebase_alle.sh {{basis}}
