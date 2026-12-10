#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04, Stufen in eigene Skripte: 2026-12-10
#
# Sammelaufruf für die Prüf-Stufen. Jede Stufe ist ein eigenes Skript in ci/ und läuft auch allein:
#
#   Stufe      Skript            just             GitHub Actions
#   format     ci/format.sh      just format      checks.yaml / format
#   markdown   ci/markdown.sh    just markdown    checks.yaml / format
#   parity     ci/parity.sh      just parity      checks.yaml / format
#   lint       ci/lint.sh        just lint        checks.yaml / lint
#   test       ci/test.sh        just test        checks.yaml / tests
#   build      ci/build.sh       just build       checks.yaml / build (docker/build-push-action, Cache)
#   train      ci/train.sh       just train       training.yml / trainieren
#   gate       ci/gate.sh        just gate        training.yml / pruefen
#   release    ci/release.sh     -                freigabe.yml / freigeben
#
#   Aufruf:  ci/check.sh <stufe> [argumente]   eine Stufe, z. B. ci/check.sh test team
#            ci/check.sh all                   format, markdown, lint, parity, test   (just check)
# Schalter: siehe ci/lib.sh
set -euo pipefail
ci="$(dirname "$0")"

stufe() { bash "$ci/$1.sh" "${@:2}"; }

case "${1:-all}" in
  # Früher prüfte "format" auch Markdown: bleibt so, damit alte Aufrufe gleich laufen
  format)
    rc=0
    stufe format || rc=1
    stufe markdown || rc=1
    exit "$rc"
    ;;
  tests) stufe test "${@:2}" ;;
  markdown | lint | parity | test | build | train | gate | release) stufe "$@" ;;
  all)
    rc=0
    for s in format markdown lint parity test; do
      echo
      echo "======== $s"
      stufe "$s" || rc=1
    done
    exit "$rc"
    ;;
  *)
    echo "Unbekannte Stufe: $1 (verfügbar: format, markdown, lint, parity, test, build, train, gate, release, all)"
    exit 2
    ;;
esac
