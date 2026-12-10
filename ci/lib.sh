# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Gemeinsame Hilfen für die Stufen in ci/*.sh. Nicht direkt aufrufen, sondern einbinden:
#   source "$(dirname "$0")/lib.sh"
#
# Schalter (Umgebungsvariablen, in GitHub als Repository-Variable):
#   KHMI_CHECKS=false          alle Prüfungen aus
#   KHMI_CHECK_<STUFE>=false   eine Stufe aus (FORMAT, MARKDOWN, LINT, PARITY, TESTS, COVERAGE, BUILD)
#   KHMI_COVERAGE_MIN=80       Mindest-Coverage in Prozent je Projekt (0 = nur anzeigen)
# Standard: alles an.
set -euo pipefail

RUFF_VERSION="${RUFF_VERSION:-0.17.6}"
# Projekte mit eigener Testsuite (Ordner/tests)
PROJEKTE=(taxi team)
# docker oder podman, wie im justfile
CONTAINER="${CONTAINER:-docker}"

# Alle Stufen laufen im Wurzelordner des Repos
cd "$(dirname "${BASH_SOURCE[0]}")/.."

enabled() { # enabled <SCHALTER>  -> 0, wenn an
  [[ "${KHMI_CHECKS:-true}" != "false" ]] && [[ "${!1:-true}" != "false" ]]
}

# skip_if_off <SCHALTER> <Name der Stufe>: beendet das Skript mit 0, wenn die Stufe aus ist
skip_if_off() {
  if ! enabled "$1"; then
    echo "$2 ist ausgeschaltet (KHMI_CHECKS/$1=false)."
    exit 0
  fi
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

# require_env <NAME>...: bricht ab, wenn eine Variable fehlt
require_env() {
  local n
  for n in "$@"; do
    if [[ -z "${!n:-}" ]]; then
      echo "FEHLER: Umgebungsvariable $n fehlt."
      exit 2
    fi
  done
}
