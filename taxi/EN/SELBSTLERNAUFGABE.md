# Day 11 · Self-study task: pre-commit and two reviews

14:30–16:00 · folders `taxi/` and `team/` · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/SELBSTLERNAUFGABE.md)

Each person individually, in the VS Code terminal, not in the container.

**Deviations from the course:**

- pre-commit only reads `.pre-commit-config.yaml` in the root folder of the Git
  repo. So the file goes into `mlops-shango/`, not into `taxi/`, and applies to
  `taxi/` and `team/` together.
- `taxi/` is already clean: ruff finds nothing there; instead of
  `Found 6 errors (4 fixed, 2 remaining)` you see `Passed`. Over all files,
  ruff reports one finding in `team/pipeline.py`
  (`F841 Local variable EINSTELLUNGEN is assigned to but never used`). Topic 2
  in A6 fixes it, not A5.
- The raw data only exists for whoever ran `dvc pull`. Without
  `taxi/daten/roh/fahrten.parquet`: test with `gross.bin` (below).

## A5 · pre-commit with ruff

In [`../vorlagen/pre-commit-config.yaml`](../vorlagen/pre-commit-config.yaml).
Activate the environment (`source .venv/bin/activate`, Windows
`.venv\Scripts\Activate.ps1`, or the one from day 1), then in the root folder:

```bash
python -m pip install pre-commit==4.7.0
git status
cp taxi/vorlagen/pre-commit-config.yaml .pre-commit-config.yaml
pre-commit install
pre-commit run --files $(git ls-files taxi)
pre-commit run --all-files
git add .pre-commit-config.yaml
git commit -m "pre-commit mit ruff"
python -c "open('gross.bin', 'wb').write(b'0' * 600000)"
git add gross.bin
git commit -m "Große Datei"
git restore --staged gross.bin
rm gross.bin
```

Expected: three times `Passed` for `taxi`. `--all-files` reports
`ruff check ... Failed` with the finding in `team/pipeline.py` (see above);
commit anyway: on commit ruff only checks the changed files. The second commit
is blocked: `gross.bin (586 KB) exceeds 500 KB.` With the raw data:
`git add -f taxi/daten/roh/fahrten.parquet`,
`git commit -m "Rohdaten in Git"`, message
`taxi/daten/roh/fahrten.parquet (1254 KB) exceeds 500 KB.`, then
`git restore --staged taxi/daten/roh/fahrten.parquet`.

## A6 · One pull request and two reviews in the team repository

Agree in the team who takes which topic. `git switch main`, `git pull`,
`git switch -c ab/thema`. Pull request by 15:30.

| Topic                             | What                                                                                                                                               | Where                                                                                            |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| 1. pre-commit for the team        | Already in the root folder after A5. In `team/README.md` a section "pre-commit einrichten" with the commands from A5                               | [`../../team/vorlage/pre-commit-config.yaml`](../../team/vorlage/pre-commit-config.yaml)         |
| 2. ruff findings in `pipeline.py` | `ruff check team/pipeline.py`, `--fix`, the rest by hand until `All checks passed!`, `__version__` to `0.6.1`. Then `dvc repro`, commit `dvc.lock` | [`../../team/pipeline.py`](../../team/pipeline.py)                                               |
| 3. Git rules in `DATENREGELN.md`  | Section "Git und Pull Requests": five rules, three typical mistakes with consequence and remedy                                                    | `team/DATENREGELN.md`                                                                            |
| 4. ADR-0003 or CODEOWNERS         | ADR-0003 if not finished. Otherwise `.github/CODEOWNERS` with `* @Karlshochschule-Management-Institut/<team>`                                      | [`../../team/vorlage/adr-0003-ein-repository.md`](../../team/vorlage/adr-0003-ein-repository.md) |

Topic 2: `pipeline.py` is a dependency in `team/dvc.yaml`. The person with the
data fetches your branch, runs `dvc repro` and `dvc push` in the container
(same metrics; in `dvc.lock` only the checksum of `pipeline.py` changes) and
commits `dvc.lock`. If that's not possible today, tomorrow morning before the
merge.

Then review two pull requests of team members, each with at least one comment
on a line, submitted with Approve or Request changes. With two people in the
team, or without a second pull request by 18:00: one more from another team.

## Submission

Each person by 23:59, under *Assignments*.

- [ ] A5: output of `pre-commit run` with all `Passed`
- [ ] A5: output of the blocked commit
- [ ] A6: link to your pull request
- [ ] A6: links to the two pull requests you reviewed
- [ ] AI use (what for, if any), one sentence at the end

Check first:

- [ ] `.pre-commit-config.yaml` is in the root folder and committed
- [ ] The commit with the large file was blocked with `exceeds 500 KB`; the
      file is out again
- [ ] Topic 2: `ruff check team/pipeline.py` reports `All checks passed!`,
      `__version__` is `0.6.1`
- [ ] Your two reviews each have a comment on a line

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
