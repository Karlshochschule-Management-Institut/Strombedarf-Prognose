# Aufgaben Tag 11 · Git, Branching und Pull Requests

Montag, 07.12.2026 · Branch `lab11` · [English](TASKS-EN.md)

Die Aufgaben stehen als `# AUFGABE Ax.y` im Code, dort wo geändert wird. Die
Dateien der Tagesteile sind zugleich die Abgabe-Checklisten. Offene Stellen von
Tag 9 und 10 heißen `# AUFGABE Tag 9 …` und `# AUFGABE Tag 10 …`; ihre Texte
liegen in den Branches `lab09` und `lab10`. Git läuft ab heute im Terminal von
VS Code, nicht im Container.

## Selbstlernaufgabe (14:30–16:00)

[`taxi/DE/SELBSTLERNAUFGABE.md`](taxi/DE/SELBSTLERNAUFGABE.md), jede Person
einzeln, Abgabe 23:59.

| Aufgabe | Was                                                           | Wo                                                                                 |
| ------- | ------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| A5      | pre-commit mit ruff im Wurzelordner, Sperre für große Dateien | [`taxi/vorlagen/pre-commit-config.yaml`](taxi/vorlagen/pre-commit-config.yaml)     |
| A6      | Ein Pull Request zu einem von vier Themen, zwei Reviews       | [`team/pipeline.py`](team/pipeline.py) (Thema 2), [`team/vorlage/`](team/vorlage/) |

## Gruppenaufgabe (13:00–14:30)

[`team/DE/GRUPPENAUFGABE.md`](team/DE/GRUPPENAUFGABE.md), eine Abgabe pro
Team, 23:59.

| Aufgabe | Was                                                              | Wo                                                                                                   |
| ------- | ---------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| A4.1    | Stand prüfen: kein Passwort, keine `config.local`                | nur Befehle                                                                                          |
| A4.2    | Ruleset „main schützen“, nur Squash and merge                    | GitHub, Settings                                                                                     |
| A4.3    | Sechs Fragen zur Branching-Strategie                             | [`team/vorlage/adr-0002-branching-strategie.md`](team/vorlage/adr-0002-branching-strategie.md)       |
| A4.4    | Pull Requests: PR-Vorlage, ADR-0002, README-Abschnitte, ADR-0003 | [`team/vorlage/`](team/vorlage/), Anleitung [`team/vorlage/ANLEITUNG.md`](team/vorlage/ANLEITUNG.md) |

## Mitmachtutorium (08:00–12:15)

[`taxi/DE/MITMACHTUTORIUM.md`](taxi/DE/MITMACHTUTORIUM.md), keine Abgabe.

| Aufgabe | Was                                                           | Wo                                   |
| ------- | ------------------------------------------------------------- | ------------------------------------ |
| A1      | Übungsrepository klonen, Branch, Push auf `main` scheitert    | `git-uebung` auf GitHub, nur Befehle |
| A2      | Review zu zweit: Vorschlag, Request changes, Approve, Squash  | GitHub                               |
| A3      | Merge-Konflikt in `params.yaml` lösen, Pull Request schließen | `git-uebung`, nur Befehle            |

Alle Stellen im Code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
