# Day 9 · Self-study task: A new month

14:30–16:00 · folder `taxi/` · [All tasks](../TASKS-EN.md) ·
[Deutsch](SELBSTLERNAUFGABE-DE.md)

Each person alone, in the shell in the container as in the
[hands-on tutorial](MITMACHTUTORIUM-EN.md).

## A5 · A new month

Commands only, no code:

```bash
python -m fahrtdauer.holen 2024-02
dvc status
dvc add daten/roh/fahrten.parquet
dvc repro
dvc metrics diff
git add .
git commit -m "Taxi: Daten 2024-02"
git log --oneline
```

Three sentences: what changed in the `.dvc` file and in `dvc.lock`, which
stages ran, and why?

Self-check: in February 48646 of 53577 trips remain, the RMSE drops from 5.0735
to 5.0528.

## A6 · What reruns when, in the team project?

Basis: [`../team/dvc.yaml`](../team/dvc.yaml) from A4. Table with five changes
from the Strombedarf project, such as new raw data, a setting in
`params.yaml`, the cleaning, the README, a comment in the code:

| Change | vorbereiten | trainieren | Why |
| --- | --- | --- | --- |
| Example: `max_iter` in | no | yes | `params: trainieren` is only |
| `params.yaml` | | | listed for `trainieren` |

## Submission

Each person by 23:59 under *Assignments*.

- [ ] A5: output of `dvc metrics diff` and `git log --oneline`
- [ ] A5: three sentences on the `.dvc` file, `dvc.lock` and the stages
- [ ] A6: table with five changes
- [ ] AI use (what for, if any), one sentence at the end

Check before:

- [ ] `dvc metrics diff` shows 5.0735 against 5.0528, with 48646 trips
- [ ] The last commit is `Taxi: Daten 2024-02`
- [ ] Every table row is justified with `deps` or `params` from
      `team/dvc.yaml`
- [ ] Linux with Docker only: `exit`, then in the root folder
      `sudo chown -R $USER .`

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
