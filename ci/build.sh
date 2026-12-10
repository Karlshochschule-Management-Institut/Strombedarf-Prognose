#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe build: ein Image bauen, ohne es hochzuladen.
#   Aufruf:  bash ci/build.sh <image> [tag]      (just build <image> [tag])
#   Images:  taxi   taxi/Dockerfile,  Kontext .      Standard-Tag taxi-train:1   (Trainings-Image)
#            dvc    dvc/Dockerfile,   Kontext .      Standard-Tag shango-dvc:1   (Werkzeug-Image, auch für team)
#            team   wie dvc: das Team-Projekt hat kein eigenes Dockerfile
#            tools  tools/Dockerfile, Kontext tools  Standard-Tag shango-tools:1 (Prüf-Image)
#            all    taxi, dvc und tools nacheinander, mit Standard-Tags
#   Container: CONTAINER=podman bash ci/build.sh taxi
#   Schalter: KHMI_CHECK_BUILD=false
# In GitHub Actions baut checks.yaml mit docker/build-push-action, weil nur eine Action den
# Schichten-Cache von GitHub (type=gha) nutzen kann. Dockerfile und Kontext sind dieselben wie hier.
source "$(dirname "$0")/lib.sh"
skip_if_off KHMI_CHECK_BUILD "Docker-Build"

bauen() { # bauen <image> [tag]
  local datei kontext tag
  case "$1" in
    taxi) datei=taxi/Dockerfile kontext=. tag=taxi-train:1 ;;
    dvc | team) datei=dvc/Dockerfile kontext=. tag=shango-dvc:1 ;;
    tools) datei=tools/Dockerfile kontext=tools tag=shango-tools:1 ;;
    *)
      echo "Unbekanntes Image: $1 (verfügbar: taxi, dvc, team, tools, all)"
      return 2
      ;;
  esac
  tag="${2:-$tag}"
  echo "== Build $1: $datei -> $tag (mit $CONTAINER)"
  if "$CONTAINER" build -f "$datei" -t "$tag" "$kontext"; then
    echo "OK: $tag gebaut."
  else
    echo "FEHLER: Build von $datei schlägt fehl."
    return 1
  fi
}

case "${1:-}" in
  "")
    echo "Aufruf: bash ci/build.sh <taxi|dvc|team|tools|all> [tag]"
    exit 2
    ;;
  all)
    rc=0
    for i in taxi dvc tools; do bauen "$i" || rc=1; done
    exit "$rc"
    ;;
  *) bauen "$@" ;;
esac
