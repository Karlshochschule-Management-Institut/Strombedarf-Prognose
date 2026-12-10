#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe test: pytest mit Coverage, je Projekt eine eigene Testsuite, gestartet im Projektordner,
# damit der Code daneben importiert werden kann. Pakete: Gruppe test in pyproject.toml.
#   Aufruf:  bash ci/test.sh              alle Projekte (taxi, team)   (just test)
#            bash ci/test.sh team         nur ein Projekt              (just test team)
#   Schalter: KHMI_CHECK_TESTS=false, KHMI_CHECK_COVERAGE=false, KHMI_COVERAGE_MIN=80
source "$(dirname "$0")/lib.sh"
skip_if_off KHMI_CHECK_TESTS "Tests"

projekte=("$@")
[[ ${#projekte[@]} -gt 0 ]] || projekte=("${PROJEKTE[@]}")
min="${KHMI_COVERAGE_MIN:-80}"
cov=()
if enabled KHMI_CHECK_COVERAGE; then
  cov=(--cov=. --cov-config="$PWD/ci/coveragerc" --cov-report=term-missing --cov-fail-under="$min")
fi

ensure_uv
uv sync --quiet --inexact --only-group test

rc=0
for d in "${projekte[@]}"; do
  if [[ ! -d "$d/tests" ]]; then
    echo "FEHLER: $d/tests gibt es nicht (Projekte: ${PROJEKTE[*]})."
    rc=1
    continue
  fi
  echo
  echo "== Tests in $d"
  if ! (cd "$d" && uv run --no-sync python -m pytest -q -p no:cacheprovider "${cov[@]}" tests); then
    echo "FEHLER: Tests in $d schlagen fehl${cov:+ oder die Coverage liegt unter ${min} %}."
    rc=1
  fi
done
[[ $rc -eq 0 ]] && echo && echo "OK: Alle Tests bestanden."
exit "$rc"
