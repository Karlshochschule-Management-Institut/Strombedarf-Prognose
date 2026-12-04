# Aufgaben Tag 9 · Data Versioning mit DVC I

Donnerstag, 03.12.2026 · Branch `lab09` · [English](TASKS-EN.md)

Die Aufgaben stehen als `# AUFGABE Ax.y` im Code, dort wo geändert wird. Die
Dateien der Tagesteile sind zugleich die Abgabe-Checklisten.

## Selbstlernaufgabe (14:30–16:00)

[`taxi/SELBSTLERNAUFGABE-DE.md`](taxi/SELBSTLERNAUFGABE-DE.md), jede Person
einzeln, Abgabe 23:59.

| Aufgabe | Was | Wo |
| --- | --- | --- |
| A5 | Rohdaten vom Februar mit DVC aufnehmen, `dvc repro`, | nur Befehle |
| | `dvc metrics diff` | |
| A6 | Tabelle: welche Änderung im | [`team/dvc.yaml`](team/dvc.yaml) |
| | Team-Projekt welche Stufe neu | |
| | startet | |

## Gruppenaufgabe (13:00–14:30)

[`team/GRUPPENAUFGABE-DE.md`](team/GRUPPENAUFGABE-DE.md), eine Abgabe pro
Team, 23:59.

| Aufgabe | Was | Wo |
| --- | --- | --- |
| A4.1 | Image mit Git und DVC | [`dvc/Dockerfile`](dvc/Dockerfile) |
| A4.2 | Zwei Stufen im Code, Version | [`team/pipeline.py`](team/pipeline.py) |
| | 0.5.0 | |
| A4.3 | DVC einrichten, Rohdaten versionieren | [`.gitignore`](.gitignore) |
| A4.4 | Pipeline anpassen, Einstellung | [`team/dvc.yaml`](team/dvc.yaml), |
| | ändern, vergleichen | [`team/vorlage/params.yaml`](team/vorlage/params.yaml) |

## Mitmachtutorium (08:00–12:15)

[`taxi/MITMACHTUTORIUM-DE.md`](taxi/MITMACHTUTORIUM-DE.md), keine Abgabe.

| Aufgabe | Was | Wo |
| --- | --- | --- |
| A1 | Rohdaten mit DVC versionieren | nur Befehle |
| A2.1 | Stufe `vorbereiten` in | [`taxi/vorlagen/1-vorbereiten.yaml`](taxi/vorlagen/1-vorbereiten.yaml) |
| | `taxi/dvc.yaml` | |
| A2.2 | Stufe `trainieren` anfügen | [`taxi/vorlagen/2-trainieren.yaml`](taxi/vorlagen/2-trainieren.yaml) |
| A3 | `max_depth` ändern, nur | [`taxi/params.yaml`](taxi/params.yaml) |
| | `trainieren` läuft neu | |

Alle Stellen im Code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
