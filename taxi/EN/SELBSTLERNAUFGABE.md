# Day 13 · Self-study task: cache and status badge

14:30–16:00 · folder `taxi/` · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/SELBSTLERNAUFGABE.md)

Everyone on their own, due 23:59. Starting point is `main` with the workflow
`taxi` from A3 ([`MITMACHTUTORIUM.md`](MITMACHTUTORIUM.md)).

**Deviations from the course:**

- Branches with your initials (`ab/ci-cache`, `ab/ci-messen`), paths from the
  root folder, the job is called `taxi-build`.
- A5.2: The badge goes into a new file `taxi/README.md`. `mlops-shango` is
  public, so everyone can see the badge. `ab/ci-cache` is merged only once per
  team, the others close their pull request.
- A pull request sees its own cache and the one of `main`. If the workflow
  with cache is already merged into `main`, your first run already shows
  `CACHED`. Write down what you see.

## A5.1 · Speed up the Docker build with a cache

In the repository under Actions open the last run of `taxi` on `main` and
write down the time of `taxi-build` (right of the job). Then, template
[`../vorlagen/ci-schnell.yml`](../vorlagen/ci-schnell.yml):

```bash
git switch main
git pull
git switch -c ab/ci-cache
cp taxi/vorlagen/ci-schnell.yml .github/workflows/taxi.yml
git commit -am "CI: Docker-Build mit Cache"
git push -u origin ab/ci-cache
```

Open a pull request. The first run fills the cache, the log of `taxi-build`
ends the build-push-action step with `exporting to GitHub Actions Cache`.
Write down the time. Then Re-run all jobs in the run and write down the time
again: `pip install` now says `CACHED`. In the job `taxi-test`, step
`astral-sh/setup-uv`, check whether uv found a cache.

- [ ] three times of `taxi-build`: before the cache, first and second run
      with cache
- [ ] link to the pull request `ab/ci-cache`

## A5.2 · Status badge

On the branch `ab/ci-cache` create a file `taxi/README.md` (German text, like
the rest of the code):

```markdown
# Taxi-Fahrtdauer

![taxi](https://github.com/Karlshochschule-Management-Institut/mlops-shango/actions/workflows/taxi.yml/badge.svg?branch=main)

Sagt die Dauer einer Taxifahrt in New York vorher. Daten mit DVC, Läufe in
MLflow, Prüfungen mit GitHub Actions.
```

```bash
git add taxi/README.md
git commit -m "README mit Status-Badge"
git push
```

When everything is green: merge (one person per team). The folder `taxi/` on
GitHub now shows whether `main` is green.

- [ ] screenshot of `taxi/` on GitHub with the badge

## A5.3 · Measure it yourself

In [`../requirements.txt`](../requirements.txt):

```bash
git switch main
git pull
git switch -c ab/ci-messen
```

Change only a comment in `taxi/fahrtdauer/training.py`, commit, push, open a
pull request (otherwise the workflow does not start). Write down the time of
`taxi-build` and which steps are `CACHED`. Then add a line `# Test` at the end
of `taxi/requirements.txt`, commit, push, write down the same. Close the pull
request afterwards, do not merge.

- [ ] two measurements: time and which steps were rebuilt

## A5.4 · Two sentences

Why does the cache stop helping when `requirements.txt` changes? Back it up
with your times from A5.3.

- [ ] two sentences with your times
- [ ] one person per team: link to the pull request with the tests and a
      screenshot of the ruleset from the group task
- [ ] one sentence: what did you use AI for, if at all?

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
