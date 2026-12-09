# Day 13 · Group task: CI for the team project

13:00–14:30 · folder `team/` · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/GRUPPENAUFGABE.md)

Following [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md) (German). Goal:
every pull request is checked with linter, tests and Docker build, nothing can
be merged without green checks. Roles as on days 11 and 12: **A** sets up the
workflow, **B** and **C** write tests, **D** updates the ruleset. With three
people A also does D, with two A also writes tests. Replace `ab` with your
initials. No plenary.

**Deviations from the course:**

- Instead of `lab4/team` the folder `team/` in this repo, instead of
  `lab13/team` the folder [`vorlage/`](../vorlage/). All commands in the
  **root folder** `mlops-shango/`.
- The workflow is called `.github/workflows/team.yml`, uses
  `working-directory: team`, the jobs are called `team-lint`, `team-test` and
  `team-build`.
- A4.1: `team/tests/` already has 12 tests. So `team-test` is green right away
  (instead of `no tests ran`), and `team-build` already runs in the first pull
  request.
- A4.2: `team/tests/test_pipeline.py` already exists. So the template goes to
  `team/tests/test_vorlage.py`, the second person creates
  `team/tests/test_vorbereiten.py`. The tests run with the MLflow fake from
  `team/tests/conftest.py`.
- A4.3: Only admins of the repository see Settings. Since A3.2 the ruleset for
  `main` already requires `taxi-lint`, `taxi-test` and `taxi-build`, the three
  team checks are added.
- Rootless Podman: `--userns=keep-id` after `podman run` for `team-dev:0.5`.

## A4 · Workflow, tests, ruleset

First everyone: `git switch main`, `git pull`.

| Time  | Task                                                      | Where                                                                              |
| ----- | --------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| 13:00 | A4.1 A: workflow `team.yml`, branch `ab/ci-workflow`      | [`ci.yml`](../vorlage/ci.yml)                                                      |
| 13:15 | A4.2 B and C: one test each for `vorbereiten`, `ab/tests` | [`test_pipeline.py`](../vorlage/test_pipeline.py), [`pipeline.py`](../pipeline.py) |
| 13:55 | A4.3 D: `team-lint`, `team-test`, `team-build` required   | GitHub, Settings, Rules                                                            |
| Extra | A4.4: break `vorbereiten` on purpose, does it turn red?   | [`pipeline.py`](../pipeline.py)                                                    |

A4.1 (A):

```bash
git switch -c ab/ci-workflow
cp team/vorlage/ci.yml .github/workflows/team.yml
git add .github/workflows/team.yml
git commit -m "CI: Linter, Tests und Docker-Build"
git push -u origin ab/ci-workflow
```

Open a pull request. Expected: `team-lint` and `team-test` green, then
`team-build` (a bit over two minutes). Review by D (with two or three people
B), then merge.

A4.2 (B and C), after A4.1 is merged:

```bash
git switch main
git pull
git switch -c ab/tests
cp team/vorlage/test_pipeline.py team/tests/test_vorlage.py
```

Only one person copies the template (delete the first line `# AUFGABE …`),
the other creates `team/tests/test_vorbereiten.py`. Together at least two
tests for `vorbereiten`, one per person. Rules: no data from the internet, no
files from `daten/`, each test under one second. Check locally:

```bash
docker build -t team-dev:0.5 team
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.5 sh -c "pip install -q --user pytest==9.2.0 && python -m pytest -v tests"
```

Then commit, push, pull request. The other person reviews: would the test turn
red if `vorbereiten` broke?

A4.3 (D): Settings, Rules, Rulesets, open the ruleset for `main`, under
Require status checks to pass use Add checks to add `team-lint`, `team-test`
and `team-build`, Save changes.

A4.4 (extra): On a branch of your own break one line in `vorbereiten` on
purpose, push, pull request: does `team-test` turn red and does the merge
button stay grey? Close the pull request afterwards, do not merge.

## Submission

One person per team, in the self-study task.

- [ ] link to the pull request with the tests
- [ ] screenshot of the ruleset with the required checks `team-lint`,
      `team-test` and `team-build`
- [ ] locally and in `team-test`: at least two new tests for `vorbereiten`
      green

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
