# Tag 10 · Mitmachtutorium: Data Versioning mit DVC II

08:00–12:15 · Ordner `taxi/` · [Alle Aufgaben](../TASKS-DE.md) ·
[English](MITMACHTUTORIUM-EN.md)

Ein gemeinsamer Speicher (Remote) für DVC, ein Klon wie bei einer Kollegin und
der Stand von Git und DVC als Lauf in MLflow. MLflow läuft (`just mlflow-up`
oder `docker compose -f mlflow/compose.yaml up -d`).

## Die Shell im Container

Im Wurzelordner des Repos (`just taxi-build taxi-dvc:2`, dann
`just taxi-shell taxi-dvc:2`):

```bash
docker build -f taxi/Dockerfile-dvc -t taxi-dvc:2 taxi
docker run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:2
```

**Abweichungen vom Kurs** (gemeinsames Repo statt `lab9/taxi`):

- `taxi/Dockerfile-dvc` und `taxi/fahrtdauer/protokoll.py` liegen schon an
  ihrem Platz, MinIO liegt in `minio/`. Kopieren entfällt.
- Das Remote `minio` steht schon in `taxi/.dvc/config` (Commit auf `main`).
  `dvc remote add` meldet darum `remote 'minio' already exists`; es fehlen nur
  die zwei Befehle mit `--local`.
- Der Klon enthält das ganze Repo: nach `git clone` mit `cd /tmp/kollegin/taxi`
  weiter, zurück mit `cd /work/taxi`.
- `protokoll.py` prüft mit `git status` das ganze Repo. Offene Änderungen in
  `team/` blockieren es genauso: erst committen.

Ohne Stand von Tag 9 (keine `taxi/dvc.yaml`): in der Shell
`cp vorlagen/dvc-nachholen.yaml dvc.yaml`, `python -m fahrtdauer.holen 2024-02`,
`dvc add daten/roh/fahrten.parquet`, `dvc repro`, `git add .`,
`git commit -m "Taxi: Pipeline mit Daten 2024-02"`. Erwartung:
`30 Bäume, Tiefe 20: RMSE 5.0528 Minuten`.

## A1 · MinIO als Remote

- **A1.1** in [`../minio/compose.yaml`](../minio/compose.yaml): MinIO starten,
  Konsole http://localhost:9001 (`kurs` / `kurs-minio-2026`), Bucket `dvc`.
- **A1.2** in [`Dockerfile-dvc`](Dockerfile-dvc): Image `taxi-dvc:2` bauen,
  Shell starten (oben).
- **A1.3** in [`fahrtdauer/__init__.py`](fahrtdauer/__init__.py): Version
  `0.11.0`.
- **A1.4** nur Befehle, in der Shell:
  ```bash
  dvc remote modify --local minio access_key_id kurs
  dvc remote modify --local minio secret_access_key kurs-minio-2026
  git add .
  git commit -m "Taxi: Version 0.11.0"
  dvc push
  ```

- [ ] `3 files pushed`, in MinIO unter `dvc/taxi/files/md5`
- [ ] `.dvc/config` enthält nur Adresse und `endpointurl`; die Zugangsdaten
      stehen in `.dvc/config.local` (nicht in Git)

## A2 · Eine Kollegin klont

- **A2.1** nur Befehle:
  ```bash
  git clone /work /tmp/kollegin
  cd /tmp/kollegin/taxi
  dvc pull
  dvc remote modify --local minio access_key_id kurs
  dvc remote modify --local minio secret_access_key kurs-minio-2026
  dvc pull
  dvc status
  ```
- **A2.2** in [`params.yaml`](params.yaml): `max_depth: 15`. Dann in
  `/work/taxi` `dvc repro`, `git add .`, `git commit -m "Taxi: Tiefe 15"`,
  **ohne** `dvc push`. Bei der Kollegin `git pull` und `dvc pull`. Danach in
  `/work/taxi` `dvc push`, bei der Kollegin noch einmal `dvc pull`.

- [ ] Erstes `dvc pull` im Klon: `Unable to locate credentials`; zweites:
      `3 files fetched and 3 files added`, `Data and pipelines are up to date.`
- [ ] Commit ohne Push: `Missing cache files` und
      `failed to pull data from the cloud`
- [ ] Nach `dvc push`: `1 file fetched and 1 file added`

## A3 · Den Stand mit MLflow verknüpfen

- **A3.1** nur Befehle: in `/work/taxi` `python -m fahrtdauer.protokoll`.
- **A3.2** in [`params.yaml`](params.yaml): zurück auf `max_depth: 20`, dann
  `dvc repro`, `python -m fahrtdauer.protokoll`, `git add .`,
  `git commit -m "Taxi: Tiefe 20"`, `python -m fahrtdauer.protokoll`.

- [ ] `Lauf protokolliert: Commit …, Daten 8d7c4dbf, RMSE 5.0738`; in MLflow
      (Experiment `taxi-fahrtdauer`, Filter `tags.zweck = "dvc"`) die Tags
      `git_commit`, `daten_md5`, `daten_sha256`, `modell_md5`, Artefakt
      `dvc.lock`
- [ ] `dvc repro` mit Tiefe 20: `Stage 'trainieren' is cached`
- [ ] Vor dem Commit: `Es gibt Änderungen ohne Commit.`; danach `RMSE 5.0528`
- [ ] Nur Linux mit Docker: `exit`, dann im Wurzelordner
      `sudo chown -R $USER .`

Wer bei Tag 9 beim Januar geblieben ist: Tiefe 15 ergibt 5,0930, Tiefe 20
5,0735, Daten `33f3af00`. Keine Abgabe für das Mitmachtutorium.

## Wenn es hakt

| Meldung                                           | Lösung                                                              |
| ------------------------------------------------- | ------------------------------------------------------------------- |
| `Unable to locate credentials`                    | Die zwei Befehle mit `--local` fehlen, etwa nach dem Klonen         |
| `Forbidden` oder `403`                            | Zugangsdaten vertippt, die zwei Befehle noch einmal                 |
| `Could not connect to the endpoint URL`           | MinIO läuft nicht: `docker compose -f minio/compose.yaml up -d`     |
| `Failed to resolve 'host.docker.internal'`        | Shell ohne `--add-host=host.docker.internal:host-gateway` gestartet |
| `remote 'minio' already exists`                   | Steht schon in `.dvc/config`, nur die `--local`-Befehle             |
| `s3 is supported, but requires 'dvc-s3'`          | Shell läuft mit `taxi-dvc:1`, mit `taxi-dvc:2` neu starten          |
| `Missing cache files`                             | Jemand hat `dvc push` vergessen                                     |
| `Max retries exceeded`                            | MLflow läuft nicht: `just mlflow-up`                                |
| `unsupported URI 'sqlite:////work/mlflow.db'`     | Shell ohne `-e MLFLOW_TRACKING_URI` gestartet                       |
| `Es gibt Änderungen ohne Commit.`,                | `git status` im Wurzelordner:                                       |
| obwohl `taxi/` committet ist                      | Änderungen in `team/` oder `.DS_Store`                              |
| `destination path '/tmp/kollegin' already exists` | `rm -rf /tmp/kollegin`, dann noch einmal                            |
| `vorlagen/dvc.yaml` in `dvc status`               | Die Vorlage als `dvc.yaml` in `vorlagen/` liegen gelassen: löschen  |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
