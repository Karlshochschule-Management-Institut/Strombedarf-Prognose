# Tasks day 9 · Data versioning with DVC I

Thursday, 2026-12-03 · branch `lab09` · [Deutsch](TASKS-DE.md)

The tasks are marked as `# AUFGABE Ax.y` in the code, where the change happens.
The day-part files are also the submission checklists.

## Self-study task (14:30–16:00)

[`taxi/SELBSTLERNAUFGABE-EN.md`](taxi/SELBSTLERNAUFGABE-EN.md), each person
alone, submission 23:59.

| Task | What | Where |
| --- | --- | --- |
| A5 | Add the February raw data with DVC, `dvc repro`, | commands only |
| | `dvc metrics diff` | |
| A6 | Table: which change in the team | [`team/dvc.yaml`](team/dvc.yaml) |
| | project reruns which stage | |

## Group task (13:00–14:30)

[`team/GRUPPENAUFGABE-EN.md`](team/GRUPPENAUFGABE-EN.md), one submission per
team, 23:59.

| Task | What | Where |
| --- | --- | --- |
| A4.1 | Image with Git and DVC | [`dvc/Dockerfile`](dvc/Dockerfile) |
| A4.2 | Two stages in the code, version | [`team/pipeline.py`](team/pipeline.py) |
| | 0.5.0 | |
| A4.3 | Set up DVC, version the raw data | [`.gitignore`](.gitignore) |
| A4.4 | Adapt the pipeline, change a | [`team/dvc.yaml`](team/dvc.yaml), |
| | setting, compare | [`team/vorlage/params.yaml`](team/vorlage/params.yaml) |

## Hands-on tutorial (08:00–12:15)

[`taxi/MITMACHTUTORIUM-EN.md`](taxi/MITMACHTUTORIUM-EN.md), no submission.

| Task | What | Where |
| --- | --- | --- |
| A1 | Version the raw data with DVC | commands only |
| A2.1 | Stage `vorbereiten` in | [`taxi/vorlagen/1-vorbereiten.yaml`](taxi/vorlagen/1-vorbereiten.yaml) |
| | `taxi/dvc.yaml` | |
| A2.2 | Append stage `trainieren` | [`taxi/vorlagen/2-trainieren.yaml`](taxi/vorlagen/2-trainieren.yaml) |
| A3 | Change `max_depth`, only | [`taxi/params.yaml`](taxi/params.yaml) |
| | `trainieren` reruns | |

All places in the code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
