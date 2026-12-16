# mlops-shango

**Vom Notebook zur Produktion: Modelle bauen, nachvollziehbar machen und
betreiben.** Das Arbeitsrepository des Teams Shango im KHMI-Kurs
*T2 KI-Infrastruktur & MLOps*.

[![checks][img-checks]][link-checks] [![Kurs][img-kurs]][link-kurs]
[![Sprache][img-sprache]][link-sprache] [![0rwx][img-0rwx]][link-0rwx]

[![Python][img-python]][link-python] [![uv][img-uv]][link-uv]
[![DVC][img-dvc]][link-dvc] [![MLflow][img-mlflow]][link-mlflow]
[![scikit-learn][img-scikit-learn]][link-scikit-learn]
[![Terraform][img-terraform]][link-terraform]
[![Docker | Podman][img-docker-podman]][link-docker-podman]
[![ruff][img-ruff]][link-ruff]

## Der Kurs

Der Kurs richtet sich an Berufstätige und läuft Tag für Tag: Jeder Tag hat ein
**Mitmachtutorium** am Vormittag, eine **Gruppenaufgabe** zur Mittagszeit und
eine **Selbstlernaufgabe** am Nachmittag. Kurssprache ist Deutsch, jeder Text
gibt es auch auf Englisch. Termine, Gebühren, Zertifikate und Prüfungsregeln
sind Sache des KHMI, dieses Repository sagt dazu nichts.

| Tag   | Thema                                                     |
| ----- | --------------------------------------------------------- |
| 01–03 | MLOps-Grundlagen, Daten und Leakage, ML-Workflow          |
| 04–05 | Container, Reproduzierbarkeit und Dokumentation           |
| 06–08 | Experiment Tracking, Hyperparameter-Suche, Model Registry |
| 09–10 | Data Versioning mit DVC (I und II)                        |
| 11    | Git, Branching und Pull Requests                          |
| 12    | Lockfile, Secrets und Infrastruktur als Code              |
| 13    | CI mit GitHub Actions                                     |

Die Aufgaben der Tage 9 bis 13 liegen in diesem Repository. Was heute dran
ist, steht in [`TASKS-DE.md`](TASKS-DE.md) ([English](TASKS-EN.md)).
Weiterführende Literatur zu jedem Tag: [`PAPERS.md`](PAPERS.md).

## Zwei Projekte, ein Repository

| Ordner  | Projekt                                                         | Wer         |
| ------- | --------------------------------------------------------------- | ----------- |
| `taxi/` | Wie lange dauert eine Taxifahrt in New York? Paket `fahrtdauer` | jede Person |
| `team/` | Strombedarf in Deutschland, Stunde für Stunde (`pipeline.py`)   | das Team    |

Das Taxi-Modell (Random Forest auf den Fahrten von Januar 2024) erreicht
einen RMSE von 5,07 Minuten. Beide Projekte laufen mit DVC (`dvc init
--subdir`), MLflow und einer Model Registry.

## Schnellstart

Voraussetzung: [just](https://just.systems/), [uv](https://docs.astral.sh/uv/)
und Docker oder Podman (`CONTAINER=podman just …`).

```bash
just setup        # .venv mit Python 3.14, Projekt- und Testpakete
just check        # alle Prüfungen wie in der CI
just mlflow-up    # MLflow auf http://localhost:5050
just dvc-build    # das eine Werkzeug-Image (dvc/Dockerfile)
just taxi-shell   # Shell im Image, Arbeitsordner taxi/
just team-shell   # dasselbe für team/
just train-build  # schlankes Trainings-Image der Taxi-Pipeline
```

Ohne etwas lokal zu installieren, läuft alles im Prüf-Image, siehe
[`tools/README.md`](tools/README.md). `just` ohne Befehl zeigt alle Rezepte.

## Aufbau

```
taxi/            Einzelprojekt: fahrtdauer/, tests/, DE/ und EN/ mit den Tagesaufgaben
team/            Gruppenprojekt: pipeline.py, docs/, vorlage/, tests/
dvc/             das eine Image für DVC und das Team (Dockerfile)
infra/           Terraform für den Speicher (MinIO)
mlflow/, minio/  lokale Dienste (docker compose)
notebooks/       Startnotebooks aus dem Kurs
ci/, .github/    Prüfungen, gemeinsam für GitHub Actions und lokal
tools/           Prüf-Image, Markdown-Werkzeug
```

## So arbeiten wir

- **Aufgaben stehen im Code** als `# AUFGABE Ax.y`, dort wo geändert wird. Die
  Dateien der Tagesteile (`taxi/DE/`, `team/DE/`, englisch in `EN/`) sind
  zugleich die Abgabe-Checklisten.
- **Pull Requests, lineare Historie**: Änderungen kommen über Pull Requests
  nach `main`, gemergt wird mit *Rebase and merge*.
- **Code einmal auf Deutsch, Texte zweisprachig**: Variablen, Kommentare und
  Meldungen sind deutsch, jeder Markdown-Text hat ein englisches Gegenstück.
- **Pakete nur aus `uv.lock`**: Images und CI installieren mit
  `uv sync --frozen`, jede Person bekommt dieselben Versionen.
- **Prüfungen** (`ci/check.sh`): Format und Lint mit ruff, Markdown-Zeilen,
  DE/EN-Paare, Tests mit Coverage ab 80 %.

Alle Regeln für Menschen und Agenten: [`AGENTS.md`](AGENTS.md). Offene Arbeit
am Repository selbst: [`TODO.md`](TODO.md).

## KI-Nutzung (0rwx)

<a href="https://0rwx.com/">
  <picture>
    <source media="(prefers-color-scheme: dark)"
    srcset="docs/img/AI-W-dark.svg">
    <img alt="0rwx: WRITE" src="docs/img/AI-W-light.svg" width="96" align="left">
  </picture>
</a>

Dieses Repository nutzt das [0rwx-Modell](https://0rwx.com/) („A simple model
of AI usage, inspired by unix permissions“) und steht auf Stufe **WRITE**: KI
hat Lese- und Schreibrechte. Ein großer Teil der Dateien, vor allem
Aufgabentexte, Übersetzungen, Tests und Werkzeuge, wurde mit KI-Agenten
geschrieben und von
Menschen geprüft. Jede KI-Datei trägt eine Zeile `Authored by <Modell> …`.
Von Menschen geschriebene Kurs-Originale tragen diese Zeile nicht.

| Stufe   | Bedeutung nach 0rwx                            |
| ------- | ---------------------------------------------- |
| ZER0    | KI kann deine Arbeit weder lesen noch ändern   |
| READ    | KI darf nur lesen                              |
| WRITE   | KI darf lesen und schreiben (**hier**)         |
| EXECUTE | Du kannst deine Arbeit nicht mehr selbst lesen |

0rwx ist gemeinfrei (CC0), die Logos stammen von
[0rwx.com](https://0rwx.com/). Für eigene Abgaben gelten die KI-Regeln des
Kurses, bitte angeben, wofür KI genutzt wurde.

## Datenschutz

Keine personenbezogenen, Kunden- oder Arbeitgeberdaten in dieses Repository:
Beispiele, Namen und Kürzel sind Platzhalter, Zugangsdaten stehen in der
`.env` und nie in Git. Bei Fragen zu Datenschutz, KI-Regeln und
Prüfungsleistungen wenden Sie sich an das KHMI.

## English summary

**mlops-shango** is team Shango's working repository for the KHMI course *T2
AI Infrastructure & MLOps* (taught in German, every text also in English).
It holds two projects side by side: `taxi/` (trip-duration model, one per
participant) and `team/` (hourly power demand in Germany, one per team), with
DVC, MLflow, Terraform, containers built from `uv.lock`, and CI on GitHub
Actions. Tasks of the current day: [`TASKS-EN.md`](TASKS-EN.md). Quick start:
`just setup`, then `just check`. Dates, fees, certificates and exam rules are
KHMI's, not this repository's.

AI use is labelled with [0rwx](https://0rwx.com/): this repository is at level
**WRITE** (AI has read and write access, humans review). Every AI-written file
carries an `Authored by …` line.


<!-- Badges -->
[img-checks]:
https://github.com/Karlshochschule-Management-Institut/mlops-shango/actions/workflows/checks.yaml/badge.svg
[link-checks]:
https://github.com/Karlshochschule-Management-Institut/mlops-shango/actions/workflows/checks.yaml
[img-kurs]: https://img.shields.io/badge/Kurs-KHMI%20T2-0a7ea4
[link-kurs]: #der-kurs
[img-sprache]: https://img.shields.io/badge/Sprache-DE%20%7C%20EN-informational
[link-sprache]: #english-summary
[img-0rwx]: https://img.shields.io/badge/0rwx-WRITE-orange
[link-0rwx]: #ki-nutzung-0rwx
[img-python]:
https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white
[link-python]: pyproject.toml
[img-uv]: https://img.shields.io/badge/uv-0.13.9-DE5FE9?logo=uv&logoColor=white
[link-uv]: https://docs.astral.sh/uv/
[img-dvc]:
https://img.shields.io/badge/DVC-3.67.1-13ADC7?logo=dvc&logoColor=white
[link-dvc]: https://dvc.org/
[img-mlflow]:
https://img.shields.io/badge/MLflow-3.18.0-0194E2?logo=mlflow&logoColor=white
[link-mlflow]: https://mlflow.org/
[img-scikit-learn]:
https://img.shields.io/badge/scikit--learn-1.7.2-F7931E?logo=scikitlearn&logoColor=white
[link-scikit-learn]: https://scikit-learn.org/
[img-terraform]:
https://img.shields.io/badge/Terraform-MinIO-844FBA?logo=terraform&logoColor=white
[link-terraform]: infra/
[img-docker-podman]:
https://img.shields.io/badge/Docker%20%7C%20Podman-Container-2496ED?logo=docker&logoColor=white
[link-docker-podman]: dvc/Dockerfile
[img-ruff]:
https://img.shields.io/badge/ruff-0.17.6-D7FF64?logo=ruff&logoColor=black
[link-ruff]: ruff.toml

---

<sub>✦ Authored by Claude Sonnet 5.5 (claude-sonnet-5-5) · Anthropic · 2026-12-09</sub>
