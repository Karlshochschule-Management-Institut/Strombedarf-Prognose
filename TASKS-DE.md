# Aufgaben Tag 10 · Data Versioning mit DVC II

Freitag, 04.12.2026 · Branch `lab10` · [English](TASKS-EN.md)

Die Aufgaben stehen als `# AUFGABE Ax.y` im Code, dort wo geändert wird. Die
Dateien der Tagesteile sind zugleich die Abgabe-Checklisten. Offene Stellen von
Tag 9 heißen `# AUFGABE Tag 9 …`; ihre Texte liegen im Branch `lab09`.

## Selbstlernaufgabe (14:30–16:00)

[`taxi/SELBSTLERNAUFGABE-DE.md`](taxi/SELBSTLERNAUFGABE-DE.md), jede Person
einzeln, Abgabe 23:59.

| Aufgabe | Was | Wo |
| --- | --- | --- |
| A5      | Den Lauf mit Tiefe 15 über seinen Commit zurückholen,   | nur Befehle                                                      |
|         | `dvc repro --force`                                     |                                                                  |
| A6 | Derselbe Lauf in einem frischen Klon ohne Cache, `md5sum` | nur Befehle |
|         | gegen `modell_md5`                                      |                                                                  |

## Gruppenaufgabe (13:00–14:30)

[`team/GRUPPENAUFGABE-DE.md`](team/GRUPPENAUFGABE-DE.md), eine Abgabe pro
Team, 23:59.

| Aufgabe | Was                                                     | Wo                                                               |
| --- | --- | --- |
| A4.1    | Team-Image mit S3-Zugang                                | [`dvc/Dockerfile`](dvc/Dockerfile),                              |
|         | (`team-dev:0.4`)                                        | [`team/vorlage/requirements.txt`](team/vorlage/requirements.txt) |
| A4.2 | `protokoll()` und `--protokoll`, | [`team/pipeline.py`](team/pipeline.py) |
|         | Version 0.6.0                                           |                                                                  |
| A4.3    | Remote `s3://dvc/team`, `dvc repro`, Commit, `dvc push` | nur Befehle                                                      |
| A4.4 | Eine Kollegin klont | nur Befehle |
| A4.5    | Lauf in MLflow, Datenregeln des                         | [`team/vorlage/DATENREGELN.md`](team/vorlage/DATENREGELN.md)     |
|         | Teams                                                   |                                                                  |

## Mitmachtutorium (08:00–12:15)

[`taxi/MITMACHTUTORIUM-DE.md`](taxi/MITMACHTUTORIUM-DE.md), keine Abgabe.

| Aufgabe | Was                                                     | Wo                                                               |
| ---     | ---                                                     | ---                                                              |
| A1.1    | MinIO starten                                           | [`minio/compose.yaml`](minio/compose.yaml)                       |
| A1.2    | Image `taxi-dvc:2` mit S3-Zugang                        | [`taxi/Dockerfile-dvc`](taxi/Dockerfile-dvc)                     |
| A1.3    | Version 0.11.0                                          | [`taxi/fahrtdauer/__init__.py`](taxi/fahrtdauer/__init__.py)     |
| A1.4    | Zugangsdaten mit `--local`, `dvc push`                  | nur Befehle                                                      |
| A2.1    | Eine Kollegin klont, `dvc pull`                         | nur Befehle                                                      |
| A2.2    | Tiefe 15 ohne `dvc push`:                               | [`taxi/params.yaml`](taxi/params.yaml)                           |
|         | `Missing cache files`                                   |                                                                  |
| A3.1    | Stand als Lauf in MLflow                                | [`taxi/fahrtdauer/protokoll.py`](taxi/fahrtdauer/protokoll.py)   |
|         |                                                         | (nur ausführen)                                                  |
| A3.2    | Zurück auf Tiefe 20,                                    | [`taxi/params.yaml`](taxi/params.yaml)                           |
|         | protokollieren vor und nach dem                         |                                                                  |
|         | Commit                                                  |                                                                  |

Ohne Stand von Tag 9:
[`taxi/vorlagen/dvc-nachholen.yaml`](taxi/vorlagen/dvc-nachholen.yaml).

Alle Stellen im Code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
