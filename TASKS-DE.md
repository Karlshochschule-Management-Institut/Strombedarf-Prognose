# Aufgaben Tag 12 · Lockfile, .env und Terraform

Dienstag, 08.12.2026 · Branch `lab12` · [English](TASKS-EN.md)

Die Aufgaben stehen als `# AUFGABE Ax.y` im Code, dort wo geändert wird. Die
Dateien der Tagesteile sind zugleich die Abgabe-Checklisten. Offene Stellen
früherer Tage heißen `# AUFGABE Tag N …`; ihre Texte liegen in den Branches
`lab09` bis `lab11`. Git im Terminal von VS Code, Python, DVC und Terraform in
Containern, alle Befehle im Wurzelordner.

## Selbstlernaufgabe (14:30–16:00)

[`taxi/DE/SELBSTLERNAUFGABE.md`](taxi/DE/SELBSTLERNAUFGABE.md), jede Person
einzeln, Abgabe 23:59.

| Aufgabe | Was                                                         | Wo                                                                         |
| ------- | ----------------------------------------------------------- | -------------------------------------------------------------------------- |
| A5.1    | gitleaks über die Geschichte des Übungsrepositorys          | [`taxi/vorlagen/geheim-uebung.bundle`](taxi/vorlagen/geheim-uebung.bundle) |
| A5.2    | `.env` mit `git filter-repo` aus allen Commits entfernen    | Übungsrepository, nur Befehle                                              |
| A5.3    | Dieses Repo mit `git` prüfen, `taxi/` mit `dir`             | nur Befehle                                                                |
| A5.4    | Fünf Sätze: echter Schlüssel, warum `kurs-minio-2026` fehlt | Abgabe                                                                     |

## Gruppenaufgabe (13:00–14:30)

[`team/DE/GRUPPENAUFGABE.md`](team/DE/GRUPPENAUFGABE.md), eine Abgabe pro
Team, 23:59.

| Aufgabe | Was                                                   | Wo                                                             |
| ------- | ----------------------------------------------------- | -------------------------------------------------------------- |
| A4.1    | Pull Request: Lockfile mit uv (210 Pakete)            | [`team/requirements.txt`](team/requirements.txt)               |
| A4.2    | Pull Request: `.env.example`, `.gitignore`, README    | [`.gitignore`](.gitignore), [`team/README.md`](team/README.md) |
| A4.3    | Pull Request: Bucket `team-strombedarf` mit Terraform | [`team/vorlage/main.tf`](team/vorlage/main.tf)                 |
| A4.4    | Reviews reihum, Squash and merge                      | GitHub                                                         |
| A4.5    | Zusatz: `team-dev:0.5`, Remote umstellen, nachrechnen | [`team/Dockerfile`](team/Dockerfile)                           |

Anleitung: [`team/vorlage/ANLEITUNG.md`](team/vorlage/ANLEITUNG.md).

## Mitmachtutorium (08:00–12:15)

[`taxi/DE/MITMACHTUTORIUM.md`](taxi/DE/MITMACHTUTORIUM.md), keine Abgabe.

| Aufgabe | Was                                                     | Wo                                                               |
| ------- | ------------------------------------------------------- | ---------------------------------------------------------------- |
| A1.1    | `requirements.in` und Lockfile mit uv (53 Pakete)       | [`taxi/requirements.txt`](taxi/requirements.txt)                 |
| A1.2    | Neues `Dockerfile-dvc`, Image `taxi-dvc:3`, `dvc repro` | [`taxi/Dockerfile-dvc`](taxi/Dockerfile-dvc)                     |
| A2      | Zugangsdaten in `taxi/.env`, `config.local` löschen     | [`taxi/vorlagen/env-vorlage.txt`](taxi/vorlagen/env-vorlage.txt) |
| A3      | Bucket `taxi-daten` mit Terraform, Zustand nicht in Git | [`taxi/vorlagen/infra/`](taxi/vorlagen/infra/)                   |
| A3.4    | Wer fertig ist: DVC-Remote auf `taxi-daten`             | [`taxi/.dvc/config`](taxi/.dvc/config)                           |

Alle Stellen im Code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
