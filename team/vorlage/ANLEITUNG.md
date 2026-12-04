> **Hinweis zum gemeinsamen Repo:** `lab4/team` ist hier der Ordner `team/`,
> `lab10/team` ist `team/vorlage/`, `lab10/minio` ist `minio/`, `lab6/mlflow`
> ist `mlflow/`. Die Pakete des Team-Images stehen in `dvc/Dockerfile`.
> `docker`-Befehle im Wurzelordner des Repos starten (`-w /work/team`), Klone
> mit `cd /tmp/kollegin/team`. Details:
> [`team/GRUPPENAUFGABE-DE.md`](../GRUPPENAUFGABE-DE.md).

# Team-Pipeline: Remote, Klonen und MLflow (Gruppenarbeit Tag 10)

Sie arbeiten im Ordner `lab4/team`, mit dem DVC-Projekt von gestern (Version
0.5.0, `dvc.yaml` mit vorbereiten und trainieren). Eine Person teilt den
Bildschirm. Bei ihr laufen MinIO (Ordner `lab10/minio`) und MLflow (Ordner
`lab6/mlflow`).

Zeitplan: 13:00 Image und Code, 13:20 Remote und `dvc push`, 13:40 Kollegin
klont, 13:55 Lauf in MLflow und `DATENREGELN.md`. Was bis 14:30 nicht fertig
ist, bis 23:59. Ein Plenum gibt es nicht.

Allein im Team: Sie übernehmen alle Schritte und spielen in Schritt 4 die
Kollegin selbst.

## 1. Image mit S3-Zugang (10 Minuten)

Kopieren Sie im Finder, Explorer oder Dateimanager `requirements.txt` aus
`lab10/team` nach `lab4/team` und ersetzen Sie die alte. Neu ist `dvc[s3]`,
damit DVC mit MinIO sprechen kann. Kopieren Sie auch `DATENREGELN.md`. Dann im
Terminal von VS Code im Ordner `lab4/team`:

```
docker build -t team-dev:0.4 .
```

## 2. Den Stand in MLflow festhalten (10 Minuten)

`__version__` auf `"0.6.0"` setzen. Vor `def main():` einfügen:

```python
def protokoll(autor):
    """NEU an Tag 10: den committeten und gepushten Stand als Lauf in MLflow festhalten."""
    import subprocess
    if subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip():
        print("Es gibt Änderungen ohne Commit. Erst git add und git commit, dann protokollieren.")
        return
    if subprocess.run(["dvc", "status", "--cloud", "--quiet"]).returncode != 0:
        print("Im Remote fehlen Daten. Erst dvc push, dann protokollieren.")
        return
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    with open(ROH + ".dvc", encoding="utf-8") as f:
        daten_md5 = yaml.safe_load(f)["outs"][0]["md5"]
    with open("params.yaml", encoding="utf-8") as f:
        parameter = yaml.safe_load(f)["trainieren"] or {}
    with open("metriken.json", encoding="utf-8") as f:
        kennzahlen = json.load(f)
    mlflow.set_experiment(EXPERIMENT)
    with mlflow.start_run(run_name=f"{datetime.now():%Y-%m-%d} dvc {commit[:7]}"):
        mlflow.set_tags({"team": TEAM, "autor": autor, "zweck": "dvc", "code": __version__, "git_commit": commit, "daten_md5": daten_md5})
        mlflow.log_params(parameter)
        mlflow.log_metrics(kennzahlen)
        mlflow.log_artifact("dvc.lock")
    print(f"Lauf protokolliert: Commit {commit[:7]}, Daten {daten_md5[:8]}")
```

In `main` nach der Zeile mit `--stufe`:

```python
    parser.add_argument("--protokoll", action="store_true", help="NEU an Tag 10: den committeten Stand in MLflow festhalten")
```

und direkt nach `args = parser.parse_args()`:

```python
    if args.protokoll:
        protokoll(args.autor)
        return
```

Speichern.

## 3. Remote eintragen und hochladen (20 Minuten)

Prüfen, dass MinIO läuft: im Ordner `lab10/minio` `docker compose ps`, sonst
`docker compose up -d`. Dann die Shell im Container starten, statt `kuerzel` Ihr
Kürzel:

```
docker run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 -e AUTOR=kuerzel --mount "type=bind,src=.,target=/work" team-dev:0.4 bash
```

Dort:

```
dvc remote add -d minio s3://dvc/team
dvc remote modify minio endpointurl http://host.docker.internal:9000
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
dvc repro
git add .
git commit -m "Remote MinIO und protokoll"
dvc push
```

`dvc repro` vor dem Commit, weil sich `pipeline.py` geändert hat: Die Datei
steht in `dvc.yaml` bei beiden Stufen unter deps, darum laufen beide Stufen neu.
Die Kennzahlen bleiben gleich, aber `dvc.lock` passt danach wieder zum Code.
Ohne diesen Schritt meldet `dvc status` bei der Kollegin `changed deps`.

Erwartet: `3 files pushed`. In der Konsole von MinIO (http://localhost:9001)
liegen die Dateien unter `dvc/team/files/md5`.

## 4. Eine Kollegin klont (15 Minuten)

In derselben Shell:

```
git clone /work /tmp/kollegin
cd /tmp/kollegin
dvc pull
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
dvc pull
dvc status
cd /work
```

Erwartet: Das erste `dvc pull` scheitert mit `Unable to locate credentials`, das
zweite holt drei Dateien, `dvc status` meldet
`Data and pipelines are up to date.` Wer mag, probiert den Fehler mit
vergessenem `dvc push` aus, wie am Vormittag.

## 5. Lauf in MLflow und Datenregeln (20 Minuten)

```
python pipeline.py --protokoll
```

Erwartet: `Lauf protokolliert: Commit …, Daten …`. In MLflow im Experiment Ihres
Teams steht ein Lauf `… dvc …` mit den Tags `git_commit` und `daten_md5`. Meldet
die Pipeline, dass es Änderungen ohne Commit gibt oder Daten im Remote fehlen:
erst committen oder `dvc push`, dann noch einmal.

Füllen Sie gemeinsam `DATENREGELN.md` aus: wo was liegt, Ihr Ablauf nach jeder
Änderung, mindestens drei typische Fehler mit Folge und Gegenmittel, und wie Sie
einen alten Lauf wiederherstellen. Zugangsdaten gehören nicht in diese Datei:
Statt des Passworts schreiben Sie `<passwort>`.

## Zusatz, wenn Zeit bleibt: Die Kollegin ändert etwas

Die Kollegin ändert eine Einstellung, rechnet neu und lädt hoch. Sie holen sich
den Stand danach. In der Shell im Container, statt `<alt>` und `<neu>` eine
Zeile aus Ihrer `params.yaml`, etwa `max_iter: 100` und `max_iter: 300`:

```
cd /tmp/kollegin
sed -i 's/<alt>/<neu>/' params.yaml
dvc repro
git commit -am "Kollegin: neue Einstellung"
dvc push
cd /work
git pull /tmp/kollegin main
dvc pull
dvc metrics show
```

`git pull` mit dem Pfad, weil Ihr Repository kein Remote auf GitHub hat (das
kommt an Tag 11). `sed` ändert die Zeile ohne Editor, im Image gibt es keinen.

## 6. Abgabe

Eine Person pro Team lädt unter Aufgaben hoch: `DATENREGELN.md`, `.dvc/config`,
`pipeline.py` und einen Screenshot des Laufs in MLflow mit den Tags.
`.dvc/config.local` gehört nicht dazu, darin stehen die Zugangsdaten.

## Wenn es hakt

| Meldung                                                  | Lösung                                                                                                  |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `Unable to locate credentials`                           | Die zwei Befehle mit `--local` fehlen, etwa nach dem Klonen                                             |
| `Could not connect to the endpoint URL`                  | MinIO läuft nicht. In `lab10/minio`: `docker compose up -d`                                             |
| `Failed to resolve 'host.docker.internal'`               | Die Shell lief ohne                                                                                     |
| oder                                                     | `--add-host=host.docker.internal:host-gateway`,                                                         |
| `Could not connect to the endpoint URL`,                 | unter Linux kennt der Container den                                                                     |
| obwohl MinIO und MLflow laufen                           | Namen dann nicht. `exit`, dann mit dem Befehl aus Schritt 3 neu starten                                 |
| `The specified bucket does not exist`                    | In `lab10/minio` noch einmal `docker compose up -d`, das legt den Bucket `dvc` an                       |
| `s3 is supported, but requires 'dvc-s3' to be installed` | Altes Image ohne S3-Zugang. `docker build -t team-dev:0.4 .` und die Shell mit `team-dev:0.4` starten   |
| `name 'subprocess' is not defined`                       | Die Zeile `import subprocess` am Anfang der Funktion fehlt                                              |
| `Max retries exceeded` beim                              | MLflow läuft nicht. Die Meldung                                                                         |
| Protokollieren                                           | kommt erst nach ein paar Minuten, vorher mit Strg+C abbrechen. In `lab6/mlflow`: `docker compose up -d` |
| `unsupported URI 'sqlite:////work/mlflow.db'`            | Die Shell lief ohne                                                                                     |
| beim Protokollieren                                      | `-e MLFLOW_TRACKING_URI=…`. `exit`, dann mit dem Befehl aus Schritt 3 neu starten                       |
| `Missing cache files` bei `dvc pull`                     | `dvc push` im Ordner mit den Daten vergessen                                                            |
| `Unable to acquire lock`                                 | Vor allem unter Windows möglich: `dvc config --local core.hardlink_lock true`                           |
| `Es gibt Änderungen ohne Commit`,                        | Auf dem Mac legt der Finder                                                                             |
| obwohl alles committet ist                               | `.DS_Store` an. `echo .DS_Store >> .gitignore`, dann `git add .gitignore` und `git commit`              |
| `dvc status` meldet                                      | Nach der Änderung an `pipeline.py`                                                                      |
| `changed deps: modified: pipeline.py`                    | fehlt `dvc repro`. Nachholen, dann `git add .`, `git commit`, `dvc push`                                |
