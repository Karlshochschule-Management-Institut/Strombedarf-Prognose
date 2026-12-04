# Day 10 · Hands-on tutorial: data versioning with DVC II

08:00–12:15 · folder `taxi/` · [All tasks](../TASKS-EN.md) ·
[Deutsch](MITMACHTUTORIUM-DE.md)

A shared storage (remote) for DVC, a clone like a colleague's, and the state of
Git and DVC as a run in MLflow. MLflow is running (`just mlflow-up` or
`docker compose -f mlflow/compose.yaml up -d`).

## The shell in the container

In the repo root (`just taxi-build taxi-dvc:2`, then
`just taxi-shell taxi-dvc:2`):

```bash
docker build -f taxi/Dockerfile-dvc -t taxi-dvc:2 taxi
docker run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:2
```

**Differences from the course** (shared repo instead of `lab9/taxi`):

- `taxi/Dockerfile-dvc` and `taxi/fahrtdauer/protokoll.py` are already in
  place, MinIO lives in `minio/`. No copying.
- The remote `minio` is already in `taxi/.dvc/config` (commit on `main`).
  `dvc remote add` therefore reports `remote 'minio' already exists`; only the
  two commands with `--local` are missing.
- The clone contains the whole repo: after `git clone` continue with
  `cd /tmp/kollegin/taxi`, go back with `cd /work/taxi`.
- `protokoll.py` checks the whole repo with `git status`. Uncommitted changes
  in `team/` block it as well: commit first.

Without the state of day 9 (no `taxi/dvc.yaml`): in the shell
`cp vorlagen/dvc-nachholen.yaml dvc.yaml`, `python -m fahrtdauer.holen 2024-02`,
`dvc add daten/roh/fahrten.parquet`, `dvc repro`, `git add .`,
`git commit -m "Taxi: Pipeline mit Daten 2024-02"`. Expected:
`30 Bäume, Tiefe 20: RMSE 5.0528 Minuten`.

## A1 · MinIO as remote

- **A1.1** in [`../minio/compose.yaml`](../minio/compose.yaml): start MinIO,
  console http://localhost:9001 (`kurs` / `kurs-minio-2026`), bucket `dvc`.
- **A1.2** in [`Dockerfile-dvc`](Dockerfile-dvc): build image `taxi-dvc:2`,
  start the shell (above).
- **A1.3** in [`fahrtdauer/__init__.py`](fahrtdauer/__init__.py): version
  `0.11.0`.
- **A1.4** commands only, in the shell:
  ```bash
  dvc remote modify --local minio access_key_id kurs
  dvc remote modify --local minio secret_access_key kurs-minio-2026
  git add .
  git commit -m "Taxi: Version 0.11.0"
  dvc push
  ```

- [ ] `3 files pushed`, in MinIO under `dvc/taxi/files/md5`
- [ ] `.dvc/config` holds only the address and `endpointurl`; the credentials
      are in `.dvc/config.local` (not in Git)

## A2 · A colleague clones

- **A2.1** commands only:
  ```bash
  git clone /work /tmp/kollegin
  cd /tmp/kollegin/taxi
  dvc pull
  dvc remote modify --local minio access_key_id kurs
  dvc remote modify --local minio secret_access_key kurs-minio-2026
  dvc pull
  dvc status
  ```
- **A2.2** in [`params.yaml`](params.yaml): `max_depth: 15`. Then in
  `/work/taxi` `dvc repro`, `git add .`, `git commit -m "Taxi: Tiefe 15"`,
  **without** `dvc push`. At the colleague's: `git pull` and `dvc pull`. Then
  in `/work/taxi` `dvc push`, at the colleague's `dvc pull` once more.

- [ ] First `dvc pull` in the clone: `Unable to locate credentials`; second:
      `3 files fetched and 3 files added`, `Data and pipelines are up to date.`
- [ ] Commit without push: `Missing cache files` and
      `failed to pull data from the cloud`
- [ ] After `dvc push`: `1 file fetched and 1 file added`

## A3 · Linking the state with MLflow

- **A3.1** commands only: in `/work/taxi` `python -m fahrtdauer.protokoll`.
- **A3.2** in [`params.yaml`](params.yaml): back to `max_depth: 20`, then
  `dvc repro`, `python -m fahrtdauer.protokoll`, `git add .`,
  `git commit -m "Taxi: Tiefe 20"`, `python -m fahrtdauer.protokoll`.

- [ ] `Lauf protokolliert: Commit …, Daten 8d7c4dbf, RMSE 5.0738`; in MLflow
      (experiment `taxi-fahrtdauer`, filter `tags.zweck = "dvc"`) the tags
      `git_commit`, `daten_md5`, `daten_sha256`, `modell_md5`, artifact
      `dvc.lock`
- [ ] `dvc repro` with depth 20: `Stage 'trainieren' is cached`
- [ ] Before the commit: `Es gibt Änderungen ohne Commit.`; after it
      `RMSE 5.0528`
- [ ] Linux with Docker only: `exit`, then in the repo root
      `sudo chown -R $USER .`

Still on January from day 9: depth 15 gives 5.0930, depth 20 gives 5.0735,
data `33f3af00`. No submission for the hands-on tutorial.

## Troubleshooting

| Message                                           | Fix                                                                  |
| ------------------------------------------------- | -------------------------------------------------------------------- |
| `Unable to locate credentials`                    | The two `--local` commands are missing, e.g. after cloning           |
| `Forbidden` or `403`                              | Credentials mistyped, run the two commands again                     |
| `Could not connect to the endpoint URL`           | MinIO is not running: `docker compose -f minio/compose.yaml up -d`   |
| `Failed to resolve 'host.docker.internal'`        | Shell started without `--add-host=host.docker.internal:host-gateway` |
| `remote 'minio' already exists`                   | Already in `.dvc/config`, only the `--local` commands                |
| `s3 is supported, but requires 'dvc-s3'`          | Shell runs `taxi-dvc:1`, restart with `taxi-dvc:2`                   |
| `Missing cache files`                             | Someone forgot `dvc push`                                            |
| `Max retries exceeded`                            | MLflow is not running: `just mlflow-up`                              |
| `unsupported URI 'sqlite:////work/mlflow.db'`     | Shell started without `-e MLFLOW_TRACKING_URI`                       |
| `Es gibt Änderungen ohne Commit.`                 | `git status` in the repo root:                                       |
| although `taxi/` is committed                     | changes in `team/` or `.DS_Store`                                    |
| `destination path '/tmp/kollegin' already exists` | `rm -rf /tmp/kollegin`, then again                                   |
| `vorlagen/dvc.yaml` in `dvc status`               | The template was left in `vorlagen/` as `dvc.yaml`: delete it        |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
