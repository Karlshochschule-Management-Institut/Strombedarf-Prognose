#!/usr/bin/env bash
# Authored by Claude Sonnet 5.5 (claude-sonnet-5-5) · Anthropic · 2026-12-10
#
# Alle lokalen Branches auf eine Basis rebasen (Standard: upstream/main).
# Branches mit Konflikt werden übersprungen und bleiben unverändert.
# Bereits gemergte Branches werden nur gemeldet.
# Aufruf: bash tools/rebase_alle.sh [basis]
set -euo pipefail

basis="${1:-upstream/main}"
git fetch --all --prune --quiet

if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "Arbeitsbaum nicht sauber, Abbruch." >&2
  exit 1
fi

start="$(git symbolic-ref --short HEAD)"
trap 'git switch --quiet "${start}"' EXIT

for b in $(git for-each-ref --format='%(refname:short)' refs/heads/); do
  case "${b}" in main | bak/*) continue ;; esac

  if git merge-base --is-ancestor "${basis}" "${b}"; then
    echo "aktuell      ${b}"
  elif ! git cherry "${basis}" "${b}" | grep -q '^+'; then
    echo "gemergt      ${b}   (löschen: git branch -D ${b})"
  elif git rebase --quiet "${basis}" "${b}" >/dev/null 2>&1; then
    echo "rebased      ${b}"
  else
    git rebase --abort
    echo "KONFLIKT     ${b}   (übersprungen, unverändert)"
  fi
done
