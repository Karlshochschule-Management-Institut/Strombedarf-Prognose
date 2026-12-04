# Day 9 · Hands-on tutorial: Data versioning with DVC I

08:00–12:15 · folder `taxi/` · [All tasks](../TASKS-EN.md) ·
[Deutsch](MITMACHTUTORIUM-DE.md)

We do not need MLflow today. Docker (or Podman) is running.

## The shell in the container

In the repo's root folder, not in `taxi/`:

```bash
docker build -f taxi/Dockerfile-dvc -t taxi-dvc:1 taxi
docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:1
```

With just: `just taxi-build`, then `just taxi-shell`.

**Abweichung vom Kurs (deviation from the course):** `taxi/` is not a
repository of its own. The shell starts in the root folder with
`-w /work/taxi`, so Git finds the shared repo. Instead of `git init` and
`dvc init`, only `dvc init --subdir`.

## A1 · Version the data

Commands only, no code:

```bash
dvc init --subdir
git add .
git commit -m "Taxi: Start mit DVC"
python -m fahrtdauer.holen 2024-01
dvc add daten/roh/fahrten.parquet
git add daten/roh/fahrten.parquet.dvc daten/roh/.gitignore
git commit -m "Taxi: Rohdaten 2024-01"
rm daten/roh/fahrten.parquet
dvc status
dvc checkout
```

- [ ] `Rohdaten 2024-01: 56551 Fahrten, 1.4 MB`
- [ ] `daten/roh/fahrten.parquet.dvc` contains
      `md5: 33f3af0093a4bea95512fbd0df7f1b84` and `size: 1362284`; the raw data
      itself is not in Git
- [ ] Deleted raw data restored with `dvc checkout`

## A2 · The pipeline

- **A2.1** in [`vorlagen/1-vorbereiten.yaml`](vorlagen/1-vorbereiten.yaml):
  content into a new file `taxi/dvc.yaml`, then `dvc repro`.
- **A2.2** in [`vorlagen/2-trainieren.yaml`](vorlagen/2-trainieren.yaml):
  append at the bottom of `dvc.yaml`, then `dvc repro`, `dvc repro`,
  `dvc dag`, `git add .`,
  `git commit -m "Taxi: Pipeline vorbereiten und trainieren"`.

- [ ] `Vorbereitet: 51062 von 56551 Fahrten`
- [ ] `30 Bäume, Tiefe 20: RMSE 5.0735 Minuten`; second `dvc repro`:
      `Data and pipelines are up to date.`
- [ ] `dvc dag` shows `vorbereiten` before `trainieren`

## A3 · Change a setting

- **A3** in [`params.yaml`](params.yaml): `max_depth` 20 → 15, then
  `dvc status`, `dvc params diff`, `dvc repro`, `dvc metrics diff`. Back with
  `git checkout params.yaml` and `dvc repro`.

- [ ] Only `trainieren` ran: `30 Bäume, Tiefe 15: RMSE 5.0930 Minuten`
- [ ] After `git checkout params.yaml`: `Stage 'trainieren' is cached`
- [ ] Linux with Docker only: `exit`, then in the root folder
      `sudo chown -R $USER .`

No submission for the hands-on tutorial.

## Troubleshooting

| Message | Fix |
| --- | --- |
| `you are not inside of a DVC repository` | `dvc init --subdir` is missing, or |
| | the shell does not run in |
| | `/work/taxi` |
| `not a git repository` | `docker run` was started in `taxi` instead of the |
| | root folder |
| `'./dvc.yaml' validation failed` | Check the indentation: each level two |
| | more spaces, no tabs |
| `missing data 'source'` | Raw data missing: |
| | `python -m fahrtdauer.holen 2024-01` or |
| | `dvc checkout` |
| `Unable to acquire lock` | `dvc config --local core.hardlink_lock true`, |
| | then again |
| `dvc: command not found` | Not in the container: run the `docker run` |
| | command above |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
