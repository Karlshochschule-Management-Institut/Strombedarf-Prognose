#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe format: Python-Dateien und Notebooks formatiert (ruff format --check).
#   Aufruf:  bash ci/format.sh          (just format)
#   Beheben: just fmt
#   Schalter: KHMI_CHECK_FORMAT=false
source "$(dirname "$0")/lib.sh"
skip_if_off KHMI_CHECK_FORMAT "Formatprüfung"

echo "Formatprüfung mit ruff ${RUFF_VERSION} (Python-Dateien und Notebooks) ..."
if ruff_cmd format --check --diff .; then
  echo "OK: Alles ist formatiert."
else
  echo
  echo "FEHLER: Einige Dateien sind nicht formatiert. Lokal beheben:  just fmt"
  exit 1
fi
