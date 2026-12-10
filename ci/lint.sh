#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe lint: ruff check mit den Regeln aus ruff.toml, im ganzen Repo (taxi, team, tools, notebooks).
#   Aufruf:  bash ci/lint.sh [ruff-Optionen]    (just lint, just lint --fix)
#   Schalter: KHMI_CHECK_LINT=false
source "$(dirname "$0")/lib.sh"
skip_if_off KHMI_CHECK_LINT "Linting"

echo "Linting mit ruff ${RUFF_VERSION} (Regeln in ruff.toml) ..."
if ruff_cmd check --output-format=full "$@" .; then
  echo "OK: Keine Befunde."
else
  echo
  echo "FEHLER: ruff hat Befunde (siehe oben). Lokal:  just lint   (mit --fix: just lint --fix)"
  exit 1
fi
