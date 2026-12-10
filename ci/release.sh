#!/usr/bin/env bash
# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-10
# Stufe release: einen geprüften Kandidaten als Release (champion) freigeben. Läuft in .github/workflows/freigabe.yml,
# zwischen den beiden Schritten holt der Workflow die Artefakte kandidat und pruefung nach taxi/kandidat.
#   bash ci/release.sh herkunft   prüft, dass der Lauf LAUF von main kam; merkt den Commit (COMMIT in GITHUB_ENV)
#   bash ci/release.sh anlegen    Release modell-<lauf_nummer> mit Modell, Metadaten und Prüfung, --latest
# Braucht gh mit GH_TOKEN und GITHUB_REPOSITORY; anlegen braucht COMMIT und GITHUB_ACTOR.
source "$(dirname "$0")/lib.sh"
require_env GITHUB_REPOSITORY

case "${1:-}" in
  herkunft)
    require_env LAUF
    # Nur Läufe von main: Dann passt das Modell zum Code auf main
    zweig=$(gh run view "$LAUF" --json headBranch --jq .headBranch --repo "$GITHUB_REPOSITORY")
    if [[ "$zweig" != "main" ]]; then
      echo "Der Lauf kam vom Branch $zweig. Freigegeben werden nur Läufe von main."
      exit 1
    fi
    # Den Commit des Trainings merken: Darauf zeigt nachher der Tag des Releases
    commit=$(gh run view "$LAUF" --json headSha --jq .headSha --repo "$GITHUB_REPOSITORY")
    echo "COMMIT=$commit" >>"${GITHUB_ENV:-/dev/stdout}"
    ;;
  anlegen)
    require_env COMMIT GITHUB_ACTOR
    cd taxi
    # Gibt es kein pruefung.json, war die Prüfung nicht bestanden: keine Freigabe
    for f in kandidat/modell.pkl kandidat/modell.json kandidat/pruefung.json; do
      [[ -f "$f" ]] || { echo "FEHLER: taxi/$f fehlt."; exit 1; }
    done
    nummer=$(python3 -c "import json; print(json.load(open('kandidat/modell.json'))['lauf_nummer'])")
    # --latest macht es zum champion, --target setzt den Tag auf den Commit des Trainings
    gh release create "modell-$nummer" kandidat/modell.pkl kandidat/modell.json kandidat/pruefung.json \
      --title "Modell $nummer" --notes "Freigegeben von $GITHUB_ACTOR nach bestandener Prüfung" --latest \
      --target "$COMMIT" --repo "$GITHUB_REPOSITORY"
    ;;
  *)
    echo "Aufruf: bash ci/release.sh <herkunft|anlegen>"
    exit 2
    ;;
esac
