#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04
#
# Gemeinsame Prüfungen für GitHub Actions und lokal (just check).
#   Aufruf:  ci/check.sh format     Python und Notebooks formatiert (ruff), dazu markdown
#            ci/check.sh markdown   Markdown-Zeilen höchstens 120 Zeichen (Codeblöcke ausgenommen)
#            ci/check.sh lint       ruff check
#            ci/check.sh tests      pytest mit Coverage in taxi/ und team/
#            ci/check.sh parity     zu jeder *-DE.md gibt es die *-EN.md
#
# Schalter (Umgebungsvariablen, in GitHub als Repository-Variable):
#   KHMI_CHECKS=false          alle Prüfungen aus
#   KHMI_CHECK_FORMAT=false    nur die Formatprüfung aus
#   KHMI_CHECK_MARKDOWN=false  nur die Zeilenlänge in Markdown aus
#   KHMI_CHECK_LINT=false      nur das Linting aus
#   KHMI_CHECK_TESTS=false     nur die Tests aus
#   KHMI_CHECK_COVERAGE=false  Tests ohne Coverage-Messung
#   KHMI_CHECK_PARITY=false    nur die DE/EN-Prüfung aus
#   KHMI_COVERAGE_MIN=80       Mindest-Coverage in Prozent je Projekt (0 = nur anzeigen)
# Standard: alles an.
set -euo pipefail

RUFF_VERSION="${RUFF_VERSION:-0.17.6}"
PROJEKTE=(taxi team)
cd "$(dirname "$0")/.."

enabled() { # enabled <SCHALTER>  -> 0, wenn an
  [[ "${KHMI_CHECKS:-true}" != "false" ]] && [[ "${!1:-true}" != "false" ]]
}

ensure_uv() {
  command -v uv >/dev/null 2>&1 || python3 -m pip install --quiet --disable-pip-version-check uv
}

ruff_cmd() {
  if command -v ruff >/dev/null 2>&1 && [[ "$(ruff --version | cut -d' ' -f2)" == "$RUFF_VERSION" ]]; then
    ruff "$@"
  else
    ensure_uv
    uvx --quiet "ruff@${RUFF_VERSION}" "$@"
  fi
}

check_format() {
  if ! enabled KHMI_CHECK_FORMAT; then
    echo "Formatprüfung ist ausgeschaltet (KHMI_CHECKS/KHMI_CHECK_FORMAT=false)."
    return 0
  fi
  echo "Formatprüfung mit ruff ${RUFF_VERSION} (Python-Dateien und Notebooks) ..."
  if ruff_cmd format --check --diff .; then
    echo "OK: Alles ist formatiert."
  else
    echo
    echo "FEHLER: Einige Dateien sind nicht formatiert. Lokal beheben:  just fmt"
    return 1
  fi
}

check_markdown() {
  if ! enabled KHMI_CHECK_MARKDOWN; then
    echo "Zeilenlänge in Markdown ist ausgeschaltet (KHMI_CHECKS/KHMI_CHECK_MARKDOWN=false)."
    return 0
  fi
  echo "Zeilenlänge in Markdown: Text höchstens 120 Zeichen, Codeblöcke ausgenommen, Tabellen nur Empfehlung ..."
  if python3 tools/md_zeilen.py --pruefen; then
    echo "OK: Keine Zeile zu lang."
  else
    echo
    echo "FEHLER: Zeilen über 120 Zeichen (siehe oben). Lokal umbrechen:  just fmt"
    return 1
  fi
}

check_lint() {
  if ! enabled KHMI_CHECK_LINT; then
    echo "Linting ist ausgeschaltet (KHMI_CHECKS/KHMI_CHECK_LINT=false)."
    return 0
  fi
  echo "Linting mit ruff ${RUFF_VERSION} (Regeln in ruff.toml) ..."
  if ruff_cmd check --output-format=full .; then
    echo "OK: Keine Befunde."
  else
    echo
    echo "FEHLER: ruff hat Befunde (siehe oben). Lokal:  just lint   (mit --fix: just lint --fix)"
    return 1
  fi
}

check_tests() {
  if ! enabled KHMI_CHECK_TESTS; then
    echo "Tests sind ausgeschaltet (KHMI_CHECKS/KHMI_CHECK_TESTS=false)."
    return 0
  fi
  # Jedes Projekt (taxi, team) ist eine eigene Testsuite, gestartet im Projektordner,
  # damit der Code daneben importiert werden kann. Pakete: Gruppe test in pyproject.toml.
  local d rc=0 cov=() min="${KHMI_COVERAGE_MIN:-80}"
  ensure_uv
  uv sync --quiet --only-group test
  if enabled KHMI_CHECK_COVERAGE; then
    cov=(--cov=. --cov-config="$PWD/ci/coveragerc" --cov-report=term-missing --cov-fail-under="$min")
  fi
  for d in "${PROJEKTE[@]}"; do
    [[ -d "$d/tests" ]] || continue
    echo
    echo "== Tests in $d"
    if ! (cd "$d" && uv run --no-sync python -m pytest -q -p no:cacheprovider "${cov[@]}" tests); then
      echo "FEHLER: Tests in $d schlagen fehl${cov:+ oder die Coverage liegt unter ${min} %}."
      rc=1
    fi
  done
  [[ $rc -eq 0 ]] && echo && echo "OK: Alle Tests bestanden."
  return $rc
}

check_parity() {
  if ! enabled KHMI_CHECK_PARITY; then
    echo "DE/EN-Prüfung ist ausgeschaltet (KHMI_CHECKS/KHMI_CHECK_PARITY=false)."
    return 0
  fi
  # Nur Dateien mit -DE.md/-EN.md im Namen sind Paare; andere Markdown-Dateien bleiben einsprachig.
  local rc=0 f twin n=0
  while IFS= read -r f; do
    case "$f" in
      *-DE.md) twin="${f%-DE.md}-EN.md" ;;
      *-EN.md) twin="${f%-EN.md}-DE.md" ;;
      *) continue ;;
    esac
    if [[ ! -f "$twin" ]]; then
      echo "FEHLER: $f hat kein Gegenstück $twin"
      rc=1
    else
      n=$((n + 1))
    fi
  done < <(git ls-files -- '*.md')
  [[ $rc -eq 0 ]] && echo "OK: $n Texte, jede DE-Datei hat ihr EN-Gegenstück."
  return $rc
}

case "${1:-format}" in
  format)
    rc=0
    check_format || rc=1
    check_markdown || rc=1
    exit "$rc"
    ;;
  markdown) check_markdown ;;
  lint) check_lint ;;
  tests) check_tests ;;
  parity) check_parity ;;
  all)
    rc=0
    for c in check_format check_markdown check_lint check_parity check_tests; do $c || rc=1; done
    exit "$rc"
    ;;
  *) echo "Unbekannte Prüfung: $1 (verfügbar: format, markdown, lint, tests, parity, all)"; exit 2 ;;
esac
