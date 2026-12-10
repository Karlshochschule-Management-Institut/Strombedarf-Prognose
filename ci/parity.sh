#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe parity: zu jedem deutschen Text gibt es den englischen und umgekehrt.
#   Paare:   name-DE.md <-> name-EN.md   und   ordner/DE/x.md <-> ordner/EN/x.md
#   Aufruf:  bash ci/parity.sh          (just parity)
#   Schalter: KHMI_CHECK_PARITY=false
source "$(dirname "$0")/lib.sh"
skip_if_off KHMI_CHECK_PARITY "DE/EN-Prüfung"

# Andere Markdown-Dateien bleiben einsprachig.
rc=0
n=0
while IFS= read -r f; do
  case "$f" in
    *-DE.md) twin="${f%-DE.md}-EN.md" ;;
    *-EN.md) twin="${f%-EN.md}-DE.md" ;;
    DE/* | */DE/*) twin="${f/DE\//EN/}" ;;
    EN/* | */EN/*) twin="${f/EN\//DE/}" ;;
    *) continue ;;
  esac
  if [[ ! -f "$twin" ]]; then
    echo "FEHLER: $f hat kein Gegenstück $twin"
    rc=1
  else
    n=$((n + 1))
  fi
done < <(git ls-files -- '*.md')
[[ $rc -eq 0 ]] && echo "OK: $n Texte, jeder hat sein Gegenstück in der anderen Sprache."
exit "$rc"
