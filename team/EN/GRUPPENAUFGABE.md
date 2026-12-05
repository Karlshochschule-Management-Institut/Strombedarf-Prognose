# Day 10 · Group task: one remote for the team

13:00–14:30 · folder `team/` · [All tasks](../TASKS-EN.md) ·
[Deutsch](GRUPPENAUFGABE-DE.md)

One person shares the screen; MinIO and MLflow run on their machine. No
plenary. The code for A4.2 is in [`vorlage/ANLEITUNG.md`](vorlage/ANLEITUNG.md),
section 2 (German).

**Prerequisite:** the group task of day 9 is done (version 0.5.0, `dvc.yaml`
with `vorbereiten` and `trainieren`). Open spots from day 9 are marked
`# AUFGABE Tag 9 …` in the code; their guide is on branch `lab09`.

**Differences from the course:** `lab4/team` is `team/`, the packages of the
team image are in [`../dvc/Dockerfile`](../dvc/Dockerfile) (the list from
[`vorlage/requirements.txt`](vorlage/requirements.txt) is already there, except
`dvc[s3]`). The shell starts in the repo root with `-w /work/team`, the clone
needs `cd /tmp/kollegin/team`. `--protokoll` checks the whole repo with
`git status`, including `taxi/`.

## A4 · One remote for the team

| Time  | Task                                                                                             | Where                                              |
| ----- | ------------------------------------------------------------------------------------------------ | -------------------------------------------------- |
| 13:00 | A4.1: `dvc[s3]` into the team image, `docker build -t team-dev:0.4 -f dvc/Dockerfile team`       | [`../dvc/Dockerfile`](../dvc/Dockerfile)           |
| 13:00 | A4.2: function `protokoll`, option `--protokoll`, version `0.6.0`                                | [`pipeline.py`](pipeline.py)                       |
| 13:20 | A4.3: add remote `s3://dvc/team`, `dvc repro`, commit, `dvc push` (commands below)               | commands only                                      |
| 13:40 | A4.4: clone into `/tmp/kollegin`, first `dvc pull` fails, credentials with `--local`, `dvc pull` | commands only                                      |
| 13:55 | A4.5: `python pipeline.py --protokoll`, then fill in `DATENREGELN.md` together                   | [`vorlage/DATENREGELN.md`](vorlage/DATENREGELN.md) |

Shell in the container, your initials instead of `kuerzel` (`AUTOR=kuerzel just
team-shell team-dev:0.4`):

```bash
docker run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 -e AUTOR=kuerzel --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.4
```

Rootless Podman: `--userns=keep-id` after `podman run`, the image runs as user
`kurs`.

A4.3 and A4.4 in the shell:

```bash
dvc remote add -d minio s3://dvc/team
dvc remote modify minio endpointurl http://host.docker.internal:9000
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
dvc repro
git add .
git commit -m "Team: Remote MinIO und protokoll"
dvc push
git clone /work /tmp/kollegin
cd /tmp/kollegin/team
dvc pull
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
dvc pull
dvc status
cd /work/team
```

## Submission

One person per team by 23:59, under *Aufgaben*.

- [ ] `team/DATENREGELN.md` (from `vorlage/DATENREGELN.md`)
- [ ] `team/.dvc/config`
- [ ] `team/pipeline.py`
- [ ] Screenshot of the run in MLflow with the tags
- [ ] AI use (whether and what for)

Check first:

- [ ] `__version__` is `0.6.0`
- [ ] `.dvc/config.local` is **not** included, `DATENREGELN.md` contains no
      password, only `<passwort>`
- [ ] `dvc push` reported `3 files pushed`, the clone fetched three files
- [ ] The run carries `git_commit`, `daten_md5`, `zweck` = `dvc` and `autor`
- [ ] `DATENREGELN.md` names at least three typical mistakes with consequence
      and remedy, and says how you restore an old run

More messages and fixes: [`vorlage/ANLEITUNG.md`](vorlage/ANLEITUNG.md),
section *Wenn es hakt*.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
