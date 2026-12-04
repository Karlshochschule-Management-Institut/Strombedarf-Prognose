# Tasks day 10 · Data versioning with DVC II

Friday, 2026-12-04 · branch `lab10` · [Deutsch](TASKS-DE.md)

The tasks are comments `# AUFGABE Ax.y` in the code, where you change it. The
day-part files double as submission checklists. Open spots from day 9 are
marked `# AUFGABE Tag 9 …`; their texts are on branch `lab09`.

## Self-study task (14:30–16:00)

[`taxi/SELBSTLERNAUFGABE-EN.md`](taxi/SELBSTLERNAUFGABE-EN.md), everyone on
their own, submission 23:59.

| Task | What                                                  | Where                                                            |
| ---  | ---                                                   | ---                                                              |
| A5   | Bring back the depth-15 run via its commit,           | commands only                                                    |
|      | `dvc repro --force`                                   |                                                                  |
| A6   | The same run in a fresh clone without cache, `md5sum` | commands only                                                    |
|      | against `modell_md5`                                  |                                                                  |

## Group task (13:00–14:30)

[`team/GRUPPENAUFGABE-EN.md`](team/GRUPPENAUFGABE-EN.md), one submission per
team, 23:59.

| Task | What                                                  | Where                                                            |
| ---  | ---                                                   | ---                                                              |
| A4.1 | Team image with S3 access                             | [`dvc/Dockerfile`](dvc/Dockerfile),                              |
|      | (`team-dev:0.4`)                                      | [`team/vorlage/requirements.txt`](team/vorlage/requirements.txt) |
| A4.2 | `protokoll()` and `--protokoll`,                      | [`team/pipeline.py`](team/pipeline.py)                           |
|      | version 0.6.0                                         |                                                                  |
| A4.3 | Remote `s3://dvc/team`, `dvc repro`, commit,          | commands only                                                    |
|      | `dvc push`                                            |                                                                  |
| A4.4 | A colleague clones                                    | commands only                                                    |
| A4.5 | Run in MLflow, the team's data                        | [`team/vorlage/DATENREGELN.md`](team/vorlage/DATENREGELN.md)     |
|      | rules                                                 |                                                                  |

## Hands-on tutorial (08:00–12:15)

[`taxi/MITMACHTUTORIUM-EN.md`](taxi/MITMACHTUTORIUM-EN.md), no submission.

| Task | What                                                  | Where                                                            |
| ---  | ---                                                   | ---                                                              |
| A1.1 | Start MinIO                                           | [`minio/compose.yaml`](minio/compose.yaml)                       |
| A1.2 | Image `taxi-dvc:2` with S3 access                     | [`taxi/Dockerfile-dvc`](taxi/Dockerfile-dvc)                     |
| A1.3 | Version 0.11.0                                        | [`taxi/fahrtdauer/__init__.py`](taxi/fahrtdauer/__init__.py)     |
| A1.4 | Credentials with `--local`, `dvc push`                | commands only                                                    |
| A2.1 | A colleague clones, `dvc pull`                        | commands only                                                    |
| A2.2 | Depth 15 without `dvc push`:                          | [`taxi/params.yaml`](taxi/params.yaml)                           |
|      | `Missing cache files`                                 |                                                                  |
| A3.1 | State as a run in MLflow                              | [`taxi/fahrtdauer/protokoll.py`](taxi/fahrtdauer/protokoll.py)   |
|      |                                                       | (run only)                                                       |
| A3.2 | Back to depth 20, log before and                      | [`taxi/params.yaml`](taxi/params.yaml)                           |
|      | after the commit                                      |                                                                  |

Without the state of day 9:
[`taxi/vorlagen/dvc-nachholen.yaml`](taxi/vorlagen/dvc-nachholen.yaml).

All spots in the code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
