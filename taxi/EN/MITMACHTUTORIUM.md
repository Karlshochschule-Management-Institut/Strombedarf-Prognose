# Day 13 · Hands-on tutorial: CI with GitHub Actions

08:00–12:15 · folder `taxi/` · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/MITMACHTUTORIUM.md)

On every pull request GitHub Actions checks the code: first the linter, then
the tests, then the Docker build. Git runs in the VS Code terminal, Docker must
be running. You do not need MLflow or MinIO today.

**Deviations from the course:**

- Instead of `lab9/taxi` the folder `taxi/` in this repo, instead of
  `lab13/taxi-neu` the folder [`../vorlagen/`](../vorlagen/). All commands run
  in the **root folder** `mlops-shango/`.
- No separate repository `taxi-<kürzel>`: `mlops-shango` is already on GitHub.
  A workflow must live in the root folder under `.github/workflows/`, so it is
  called `.github/workflows/taxi.yml` and uses `working-directory: taxi`. The
  jobs are called `taxi-lint`, `taxi-test` and `taxi-build`, because the
  workflow `checks` already has a job `lint`.
- Everyone works on their own branches (replace `ab` with your initials) and
  opens pull requests to see the checks. Each stage goes into `main` only
  once, through one person's pull request (agree in the team). The others close
  their pull request afterwards, without merging.
- `taxi-test` runs only the seven tests from day 13. The older tests in
  `taxi/tests/` run in the workflow `checks` (job `tests`) and are red on
  `main`, see [`TODO.md`](../../TODO.md).
- ruff checks here with `ruff.toml` from the root folder. The two findings in
  `freigabe.py` and `protokoll.py` from the course do not occur, `taxi-lint`
  is green right away.
- The fallback repository `taxi-start.bundle` is not needed: `git switch
  main`, `git pull` gets the current state.
- Podman: under SELinux add `,relabel=private` to every `--mount`. Rootless,
  the `sudo chown` at the end is not needed.

## A1 · The first workflow

A1.1: Are there credentials in the history? The practice password
`kurs-minio-2026` appears on purpose in the day-12 texts here, so check the
files:

```bash
git switch main
git pull
git status
git log --all --oneline -- taxi/.env team/.env .env taxi/.dvc/config.local
```

Expected: `nothing to commit, working tree clean`, the second command prints
nothing. If it shows a commit, do not push and call the trainer.

A1.2: The workflow, stage 1, on a branch of your own. Template:
[`../vorlagen/ci-1.yml`](../vorlagen/ci-1.yml).

```bash
git switch -c ab/ci-linter
cp taxi/vorlagen/ci-1.yml .github/workflows/taxi.yml
git add .github/workflows/taxi.yml
git commit -m "CI: Linter"
git push -u origin ab/ci-linter
```

The terminal shows a link with `pull/new/ab/ci-linter`: open it, Create pull
request. At the bottom of the pull request `taxi / taxi-lint (pull_request)`
appears, yellow first, green after about half a minute. Details shows the log,
the last step says `All checks passed!`. When green: merge (one person), then
everyone:

```bash
git switch main
git pull
```

- [ ] `taxi-lint` green, the log says `All checks passed!`

## A2 · Tests in the workflow

A2.1: Copy the tests from [`../vorlagen/tests/`](../vorlagen/tests/) and run
them locally:

```bash
git switch -c ab/erste-tests
cp taxi/vorlagen/tests/test_merkmale.py taxi/vorlagen/tests/test_daten.py taxi/tests/
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:3 sh -c "pip install --root-user-action=ignore -q pytest==9.2.0 && python -m pytest -v tests/test_merkmale.py tests/test_daten.py"
```

Expected: `7 passed`. The tests build made-up trips, they need no data from
the internet. Delete the first line (`# AUFGABE A2.1 …`) in the copied files.

A2.2: Workflow stage 2 ([`../vorlagen/ci-2.yml`](../vorlagen/ci-2.yml)):

```bash
cp taxi/vorlagen/ci-2.yml .github/workflows/taxi.yml
git add taxi/tests .github/workflows/taxi.yml
git commit -m "Tests für Merkmale und Bereinigen"
git push -u origin ab/erste-tests
```

Open a pull request. Now `taxi-lint` and `taxi-test` run, the log of
`taxi-test` says `7 passed`.

A2.3: Play Tom. He thinks the locations are cleaner as numbers. In
[`../fahrtdauer/merkmale.py`](../fahrtdauer/merkmale.py) delete the two lines
with `astype(str)`, save:

```bash
git commit -am "Orte als Zahl"
git push
```

Expected: `taxi-test` red, the log says
`FAILED tests/test_merkmale.py::test_orte_sind_text` and `assert 74 == '74'`.
Undo Tom's change:

```bash
git revert --no-edit HEAD
git push
```

Green again: merge (one person), then everyone `git switch main`, `git pull`.

- [ ] locally `7 passed`
- [ ] after "Orte als Zahl" `taxi-test` red with `assert 74 == '74'`, green
      again after `git revert`

## A3 · Docker build and required checks

A3.1: Workflow stage 3 ([`../vorlagen/ci-3.yml`](../vorlagen/ci-3.yml)):

```bash
git switch -c ab/ci-build
cp taxi/vorlagen/ci-3.yml .github/workflows/taxi.yml
git commit -am "CI: Docker-Build"
git push -u origin ab/ci-build
```

Open a pull request. `taxi-lint` and `taxi-test` run at the same time,
`taxi-build` starts only when both are green (`needs`). The build takes one
to two minutes.

A3.2: Ruleset. Only admins of the repository see Settings, the others watch.
Settings, Rules, Rulesets, open the ruleset for `main` from day 11 (otherwise
New branch ruleset, name `main schützen`, Active, Include default branch,
Restrict deletions and Block force pushes ticked, Require a pull request
before merging):

- Tick Require status checks to pass, Add checks, type and select
  `taxi-lint`, `taxi-test` and `taxi-build` one after the other
- Save changes (or Create)

The pull request now shows Required at the three checks. When all are green:
merge (one person).

A3.3: The counter-check, directly on `main`:

```bash
git switch main
git pull
git commit --allow-empty -m "Direkt auf main"
git push
git reset --hard origin/main
```

Expected on push: `GH013: Repository rule violations found` and
`Changes must be made through a pull request`. `git reset` removes the empty
commit again.

A3.4: Exercise (11:57):
[`../vorlagen/uebung/ci-mit-fehlern.yml`](../vorlagen/uebung/ci-mit-fehlern.yml)
contains six mistakes. Find them without running the workflow.

- [ ] `taxi-build` starts only after `taxi-lint` and `taxi-test`
- [ ] the three checks show Required
- [ ] a direct push to `main` ends with `GH013`

## Troubleshooting

| Message                                     | What helps                                                                                     |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| No check appears in the pull request        | The file is not under `.github/workflows/` in the root folder. Check path and extension `.yml` |
| `refusing to allow an OAuth App to create`  | The stored login may not change workflows. Delete the entry                                    |
| `or update workflow`                        | for github.com as on day 11, push again                                                        |
| `Invalid workflow file`                     | Broken indentation, copy the template again with `cp`                                          |
| `ModuleNotFoundError: No module named`      | The workflow says `pytest` instead of `python -m pytest`,                                      |
| `'fahrtdauer'`                              | or `working-directory: taxi` is missing. Copy it again                                         |
| `Unable to find image 'taxi-dvc:3'`         | The day-12 image is missing: `docker build -f taxi/Dockerfile-dvc -t taxi-dvc:3 taxi`          |
| `taxi-lint` etc. missing under Add checks   | They appear only after they have run once                                                      |
| Merge button grey, `Required statuses must` | Intended, as long as a check is red or still running                                           |
| `pass`                                      |                                                                                                |
| Linux with Docker: `Permission denied` for  | Containers wrote as root:                                                                      |
| `.pytest_cache` or `.ruff_cache`            | `sudo chown -R $USER .` in the root folder                                                     |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
