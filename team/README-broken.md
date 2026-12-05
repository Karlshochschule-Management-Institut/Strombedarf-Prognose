# MLOps-Kurs: gemeinsamer Arbeitsbereich (Stand Tag 9, DVC I)

Ein Repository statt vieler `labN`-Ordner. Es enthält den aktuellen Stand aller
Labs bis einschließlich lab9:

## Daten

- Quelle: https://www.smard.de/
- Lizenz oder Nutzungsbedingungen: MIT
- Zeitraum: 2025-01-01 - 2025-12-31
- Umfang: Stunden
- Prüfsumme:
  `{'sha256': '236f5c769660a806668c547819edcd845cf57602cd62a8f7f1704342db624036'}`
## Voraussetzungen

- Docker (Docker Desktop, unter Linux auch die Docker Engine)
- Internet für den Download der Daten? Wie lange dauert ein Lauf?
- Genug Speicherplatz für die Daten, model, Docker image

## Reproduzieren

Im Ordner mit diesem README. Jeden Befehl so hinschreiben, dass man ihn kopieren
kann.

```
docker build -t shango:0.1 .
docker run --rm --mount "type=bind,src=.,target=/work" shango:0.1 python pipeline.py
```

Nur Linux: Kommt beim Schreiben in models `Permission denied`, läuft der
Container als Benutzer mit der Nummer 1000 und eurer Benutzer hat eine andere
(`id -u`). Dann vor dem Image-Namen `--user "$(id -u)" -e HOME=/tmp` ergänzen.

## Erwartetes Ergebnis

| Kennzahl    | Wert      | Erlaubte Abweichung                |
| ----------- | --------- | ---------------------------------- |
| modell_mape | 0.0614    | <zum Beispiel ± 0,2 Prozentpunkte> |
| modell_rmse | 4344.4847 | ± 0,2 Prozent                      |
| naiv_mape   | 0.0519    | ± 0,2 Prozent                      |
| naiv_rmse   | 4030.0086 | ± 0,2 Prozent                      |

Warum kann die Zahl abweichen? Zum Beispiel: Die Quelle ergänzt alte Daten,
anderer Prozessor.
- Wegen unterschiedlicher Bibliotheksversionen


Wo liegen Modell und Metadaten nach dem Lauf?
- Modell : `models/model1.json`
- Metadaten: `metadata file`
- Vorhersagen: `output file`

## Aufbau

project/

➜  mlops-shango git:(main) ✗ tree
.
```
├── README.md
├──
├── docker
│   ├── shango-notebook.dockerfile
│   └── shango-notebook.yaml
├── docs
│   ├── adr
│   │   └── 0000.md
│   ├── architektur
│   │   ├── data.md
│   │   ├── monitoring.md
│   │   ├── serving.md
│   │   └── training.md
│   ├── architektur.md
│   ├── team-steckbrief.md
│   └── templates
│       └── adr-0001-vorlage.md
├── lab04
│   └── team
│       ├── Dockerfile
│       ├── models
│       │   ├── modell.json
│       │   └── modell.pkl
│       ├── notebooks
│       │   └── strombedarf_start.ipynb
│       ├── pipeline.py
│       ├── requirements.txt
│       ├── run.txt
│       └── timing-build.txt
├── main.py
|
├── src
│   └── requirements.txt
└── uv.lock
```


| Datei              | Aufgabe                      |
| ------------------ | ---------------------------- |
| `pipeline.py`      | Vohersage pipeline ausführen |
| `requirements.txt` | Python Abhängigkeiten        |
| `Dockerfile`       | Definiere die Docker image   |
| `models/`          | gespeichertes Modell         |
=======
| Ordner      | Inhalt                                                                                                                                                                                                                                                                                                         | Ersetzt                                     |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- |
| `taxi/`     | Taxi-Paket `fahrtdauer` (Version 0.10.0) mit MLflow-Tracking, Suche, Registry, Freigabe und den DVC-Stufen `vorbereiten`/`trainieren`, dazu `params.yaml`, `vorlagen/` für `dvc.yaml`, `Dockerfile` und `Dockerfile-dvc`                                                                                       | `lab4/taxi` … `lab9/taxi`                   |
| `team/`     | Team-Projekt **Strombedarf** im Stand nach Tag 8: `pipeline.py` (Version 0.4.0 mit Registry), Image `team-dev:0.2`, `KONVENTION.md`, `FREIGABE.md`, Startnotebook und Team-Dokumente. In `team/vorlage/` das Material für Tag 9 (Anleitung, Image mit Git und DVC, `dvc.yaml`, `params.yaml`, `gitignore.txt`) | `lab4/team` + Anleitungen aus lab5 bis lab9 |
| `mlflow/`   | MLflow-Server für den Kurs (`docker compose up -d`, Oberfläche http://localhost:5050)                                                                                                                                                                                                                          | `lab6/mlflow`                               |
| `aufgaben/` | Aufgaben je Kurstag, aufgeteilt in Mitmachen, Gruppenarbeit und Selbstlernzeit                                                                                                                                                                                                                                 | –                                           |

## Ein Git-Repo, zwei DVC-Projekte

Im Kurs legt jedes Lab sein eigenes Git-Repo an (`git init` in `lab9/taxi` und
in `lab4/team`). Hier gibt es **ein** Git-Repo im Wurzelordner. `taxi/` und
`team/` sind darin je ein eigenes DVC-Projekt, angelegt mit `dvc init --subdir`.

Daraus folgen zwei Unterschiede zu den Befehlen in den Kursunterlagen:

1. **Mount:** Alle `docker`-Befehle laufen im **Wurzelordner** `mlops-kurs`. Der
   Container bekommt so den ganzen Ordner (mit `.git`), `-w /work/taxi` bzw.
   `-w /work/team` setzt den Arbeitsordner.
2. **DVC einrichten:** Statt `git init` und `dvc init` nur `dvc init --subdir`
   (einmal pro Ordner). Git ist schon da.

Alle anderen Befehle (`dvc add`, `dvc repro`, `dvc dag`, `dvc params diff`,
`dvc metrics diff`, `git add .`, `git commit`) bleiben gleich.
`git log --oneline` zeigt die Commits beider Ordner zusammen.

- Das Modell kann nicht in Echt-Zeit Vohersage arbeiten

### Taxi (Mitmachen und Selbstlernzeit)

Im Terminal von VS Code im Wurzelordner `mlops-kurs`:

```
docker build -f taxi/Dockerfile-dvc -t taxi-dvc:1 taxi
docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:1
```

### Team (Gruppenarbeit)

Im Terminal von VS Code im Wurzelordner `mlops-kurs`:

```
docker build -t team-dev:0.3 team
docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.3 bash
```

Unter Git Bash auf Windows vor `docker run` `MSYS_NO_PATHCONV=1` setzen, sonst
wird `/work/taxi` in einen Windows-Pfad umgeschrieben. In PowerShell und unter
macOS/Linux ist das nicht nötig.

## Erste Schritte

1. Den Ordner `mlops-kurs` in VS Code öffnen (File, Open Folder).
2. Aufgaben des Tages in `aufgaben/` öffnen und der Reihe nach abarbeiten.
3. Nur Linux: nach der Arbeit im Container `sudo chown -R $USER .` im
   Wurzelordner, weil Git und DVC im Container als root schreiben.

## Herkunft

Code und Vorlagen stammen aus den Kursmaterialien (lab4.zip bis lab9.zip,
Musterlösung Tag 8 für die Team-Pipeline Strombedarf). Die Aufgaben von heute
sind **nicht** gelöst: Wo etwas zu tun ist, steht ein Kommentar
`# AUFGABE Tag 9` in der Datei (`taxi/vorlagen/`, `taxi/params.yaml`,
`team/pipeline.py`, `team/vorlage/`). Die Schritte stehen in `aufgaben/`.

Bitte Wichtiges immer mit den Seminarunterlagen abgleichen. Fragen zu Terminen,
Abgaben und Prüfungsregeln beantwortet das KHMI.
