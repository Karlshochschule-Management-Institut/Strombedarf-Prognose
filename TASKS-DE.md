# Aufgaben Tag 13 · CI mit GitHub Actions

Mittwoch, 09.12.2026 · Branch `lab13` · [English](TASKS-EN.md)

Die Aufgaben stehen als `# AUFGABE Ax.y` im Code, dort wo geändert wird. Die
Dateien der Tagesteile sind zugleich die Abgabe-Checklisten. Offene Stellen
früherer Tage heißen `# AUFGABE Tag N …`; ihre Texte liegen in den Branches
`lab09` bis `lab12`. Git im Terminal von VS Code, Tests und Builds in
Containern und auf GitHub, alle Befehle im Wurzelordner.

## Selbstlernaufgabe (14:30–16:00)

[`taxi/DE/SELBSTLERNAUFGABE.md`](taxi/DE/SELBSTLERNAUFGABE.md), jede Person
einzeln, Abgabe 23:59.

| Aufgabe | Was                                                  | Wo                                                             |
| ------- | ---------------------------------------------------- | -------------------------------------------------------------- |
| A5.1    | Docker-Build mit Cache, drei Zeiten von `taxi-build` | [`taxi/vorlagen/ci-schnell.yml`](taxi/vorlagen/ci-schnell.yml) |
| A5.2    | Status-Badge in `taxi/README.md`                     | neue Datei                                                     |
| A5.3    | Selbst messen: Kommentar, dann `requirements.txt`    | [`taxi/requirements.txt`](taxi/requirements.txt)               |
| A5.4    | Zwei Sätze: warum der Cache dann nicht mehr hilft    | Abgabe                                                         |

## Gruppenaufgabe (13:00–14:30)

[`team/DE/GRUPPENAUFGABE.md`](team/DE/GRUPPENAUFGABE.md), eine Abgabe pro
Team, 23:59.

| Aufgabe | Was                                                         | Wo                                                                                                       |
| ------- | ----------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| A4.1    | Workflow `.github/workflows/team.yml` per Pull Request      | [`team/vorlage/ci.yml`](team/vorlage/ci.yml)                                                             |
| A4.2    | Mindestens zwei Tests für `vorbereiten`                     | [`team/vorlage/test_pipeline.py`](team/vorlage/test_pipeline.py), [`team/pipeline.py`](team/pipeline.py) |
| A4.3    | Ruleset: `team-lint`, `team-test`, `team-build` als Pflicht | GitHub                                                                                                   |
| A4.4    | Zusatz: `vorbereiten` kaputt, wird `team-test` rot?         | [`team/pipeline.py`](team/pipeline.py)                                                                   |

Anleitung: [`team/vorlage/ANLEITUNG.md`](team/vorlage/ANLEITUNG.md).

## Mitmachtutorium (08:00–12:15)

[`taxi/DE/MITMACHTUTORIUM.md`](taxi/DE/MITMACHTUTORIUM.md), keine Abgabe.

| Aufgabe | Was                                                    | Wo                                                           |
| ------- | ------------------------------------------------------ | ------------------------------------------------------------ |
| A1.1    | Keine Zugangsdaten in der Geschichte                   | nur Befehle                                                  |
| A1.2    | Workflow Stufe 1: Linter (`taxi-lint`)                 | [`taxi/vorlagen/ci-1.yml`](taxi/vorlagen/ci-1.yml)           |
| A2.1    | Sieben Tests nach `taxi/tests/`, lokal `7 passed`      | [`taxi/vorlagen/tests/`](taxi/vorlagen/tests/)               |
| A2.2    | Workflow Stufe 2: Tests (`taxi-test`)                  | [`taxi/vorlagen/ci-2.yml`](taxi/vorlagen/ci-2.yml)           |
| A2.3    | Tom: Orte als Zahl, Test rot, `git revert`             | [`taxi/fahrtdauer/merkmale.py`](taxi/fahrtdauer/merkmale.py) |
| A3.1    | Workflow Stufe 3: Docker-Build (`taxi-build`, `needs`) | [`taxi/vorlagen/ci-3.yml`](taxi/vorlagen/ci-3.yml)           |
| A3.2    | Ruleset: drei Pflicht-Prüfungen                        | GitHub                                                       |
| A3.3    | Gegenprobe: direkter Push auf `main` endet mit `GH013` | nur Befehle                                                  |
| A3.4    | Übung: sechs Fehler im Workflow finden                 | [`taxi/vorlagen/uebung/`](taxi/vorlagen/uebung/)             |

Alle Stellen im Code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
