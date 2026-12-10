#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe gate: Freigabe-Prüfung. Kandidat (taxi/kandidat) und champion auf demselben Prüfmonat vergleichen.
# champion ist das Modell aus dem neuesten Release; gibt es keins (oder kein gh), bleibt taxi/champion leer
# und der Kandidat wird der erste champion.
#   Aufruf:  bash ci/gate.sh <pruefmonat>     (just gate 2024-03), oder über PRUEFMONAT (so im Workflow)
#   Nicht bestanden: Exitcode 1, der Job wird rot.
# Mit GH_TOKEN (in GitHub: github.token) lädt gh den champion herunter.
source "$(dirname "$0")/lib.sh"
PRUEFMONAT="${1:-${PRUEFMONAT:-}}"
require_env PRUEFMONAT

if [[ ! -f taxi/kandidat/modell.pkl ]]; then
  echo "FEHLER: Kein Kandidat in taxi/kandidat/. Erst trainieren: just train <monat>"
  exit 2
fi

ensure_uv
uv sync --quiet --inexact --frozen --no-default-groups --only-group train --no-install-project

mkdir -p taxi/champion
if command -v gh >/dev/null 2>&1; then
  gh release download --pattern "modell.*" --dir taxi/champion --clobber ${GITHUB_REPOSITORY:+--repo "$GITHUB_REPOSITORY"} ||
    echo "Kein Modell im neuesten Release, also noch kein champion"
else
  echo "gh fehlt: ohne champion prüfen"
fi

cd taxi
uv run --no-sync python -m fahrtdauer.gate --kandidat kandidat --champion champion --monat "$PRUEFMONAT"
