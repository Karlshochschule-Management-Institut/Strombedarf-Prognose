#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe train: einen Kandidaten der Taxi-Pipeline trainieren (fahrtdauer.ci_training).
# Lädt den Monat von der Taxibehörde (Internet nötig) und schreibt taxi/kandidat/modell.pkl und modell.json.
#   Aufruf:  bash ci/train.sh <monat> [baeume] [tiefe]      (just train 2024-01 30 20)
#            oder über MONAT, BAEUME, TIEFE (so im Workflow)
# Ohne BAEUME/TIEFE gelten die Werte aus taxi/params.yaml.
# Die Eingaben kommen über Umgebungsvariablen, nicht über ${{ }} im Workflow: so kann niemand Befehle einschleusen.
source "$(dirname "$0")/lib.sh"
MONAT="${1:-${MONAT:-}}"
BAEUME="${2:-${BAEUME:-}}"
TIEFE="${3:-${TIEFE:-}}"
require_env MONAT

ensure_uv
# Dieselben Pakete wie im Trainings-Image (taxi/Dockerfile): Gruppe train
uv sync --quiet --inexact --frozen --no-default-groups --only-group train --no-install-project

args=(--monat "$MONAT")
[[ -n "${BAEUME:-}" ]] && args+=(--baeume "$BAEUME")
[[ -n "${TIEFE:-}" ]] && args+=(--tiefe "$TIEFE")

cd taxi
echo "Training des Kandidaten: ${args[*]}"
uv run --no-sync python -m fahrtdauer.ci_training "${args[@]}"
echo "OK: Kandidat in taxi/kandidat/."
