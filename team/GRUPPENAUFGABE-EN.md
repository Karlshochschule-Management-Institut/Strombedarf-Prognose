# Day 9 · Group task: DVC in the team project

13:00–14:30 · folder `team/` · [All tasks](../TASKS-EN.md) ·
[Deutsch](GRUPPENAUFGABE-DE.md)

One person shares the screen; after each step, someone else types. No plenary.
The code for A4.2 is in [`vorlage/ANLEITUNG.md`](vorlage/ANLEITUNG.md),
section 2 (German).

**Abweichung vom Kurs (deviation from the course):** `lab4/team` is `team/`
here. The shell starts in the root folder with `-w /work/team`; instead of
`git init` and `dvc init`, only `dvc init --subdir`.

## A4 · DVC in the team project

| Time | Task | Where |
| --- | --- | --- |
| 13:00 | A4.1: image with Git and DVC, | [`../dvc/Dockerfile`](../dvc/Dockerfile) |
| | `docker build -t team-dev:0.3 team` | |
| | A4.2: `import yaml`, version `0.5.0`, | [`pipeline.py`](pipeline.py) |
| | `ROH`, `TEILE`, `holen()`, | |
| | `stufe_vorbereiten()`, | |
| | `stufe_trainieren()`, options `--holen` | |
| | and `--stufe`, `trainieren` reads | |
| | `EINSTELLUNGEN` | |
| 13:30 | A4.3: set up DVC, version the raw | [`../.gitignore`](../.gitignore) |
| | data (commands below) | |
| 13:50 | A4.4: adapt `dvc.yaml` and | [`dvc.yaml`](dvc.yaml), |
| | `params.yaml`, `dvc repro`, | [`vorlage/params.yaml`](vorlage/params.yaml) |
| | commit; then enter the setting | |
| | of your version 2 from day 8, | |
| | `dvc params diff`, `dvc repro`, | |
| | `dvc metrics diff` | |
| 14:30 | The person who shared posts `dvc.yaml` and `params.yaml` in the | |
| | team chat (for A6) | |

Shell in the container (`just team-shell`):

```bash
docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.3 bash
```

A4.3 in the shell. **First `dvc add`, then `git add`**, otherwise the raw data
ends up in Git:

```bash
dvc init --subdir
python pipeline.py --holen
dvc add daten/roh.parquet
git add .
git commit -m "Team: Start mit DVC"
```

Rootless Podman: the image works as user `kurs`; without `--userns=keep-id` it
may not write into the folder.

## Submission

One person per team by 23:59, in their self-study assignment (own field).

- [ ] `team/dvc.yaml`, `team/params.yaml`, `team/dvc.lock`
- [ ] `team/pipeline.py`
- [ ] Screenshot with `dvc dag` and `dvc metrics diff`, taken **before**
      deciding whether the setting stays
- [ ] AI use (whether and what for), one sentence

Check before:

- [ ] The raw data is not in Git, only its `.dvc` file
- [ ] `__version__` is `0.5.0`
- [ ] `trainieren` reads the settings from `EINSTELLUNGEN`, no fixed numbers
- [ ] After the change in `params.yaml`, only `trainieren` ran
- [ ] `dvc.yaml` and `params.yaml` are in the team chat

## Troubleshooting

| Message | Fix |
| --- | --- |
| `you are not inside of a DVC repository` | `dvc init --subdir` is missing, or |
| | the shell does not run in |
| | `/work/team` |
| `name 'yaml' is not defined` | `import yaml` is missing at the top |
| `dvc: command not found` | Old image or not in the container: |
| | `docker build -t team-dev:0.3 team` |
| `output 'daten/roh.parquet' is already tracked by SCM` | `git rm -r --cached daten/roh.parquet`, |
| | commit, then `dvc add` |
| Both stages rerun although only | `pipeline.py` changed too and is |
| `params.yaml` changed | under `deps` in both stages. As |
| | intended |
| `Unable to acquire lock` | `dvc config --local core.hardlink_lock true` |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
