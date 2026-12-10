#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe markdown: Textzeilen in Markdown höchstens 120 Zeichen (Codeblöcke ausgenommen, Tabellen nur Empfehlung).
#   Aufruf:  bash ci/markdown.sh        (just markdown)
#   Beheben: just fmt
#   Schalter: KHMI_CHECK_MARKDOWN=false
source "$(dirname "$0")/lib.sh"
skip_if_off KHMI_CHECK_MARKDOWN "Zeilenlänge in Markdown"

echo "Zeilenlänge in Markdown: Text höchstens 120 Zeichen, Codeblöcke ausgenommen, Tabellen nur Empfehlung ..."
if python3 tools/md_zeilen.py --pruefen; then
  echo "OK: Keine Zeile zu lang."
else
  echo
  echo "FEHLER: Zeilen über 120 Zeichen (siehe oben). Lokal umbrechen:  just fmt"
  exit 1
fi
