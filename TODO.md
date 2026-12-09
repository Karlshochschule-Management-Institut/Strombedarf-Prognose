- [ ] update/migrate Dockerfile
- [ ] add ci-cd for docker build (day 13: `taxi-build`, `team-build`, only
      built, not pushed)
- [ ] add ci-cd for model train
- [ ] add ci-cd for model deploy
- [ ] add code signing
- [ ] lock main branch and require pull requests

## Repo upkeep (not course tasks)

- [ ] `taxi/MITMACHTUTORIUM.md`, `taxi/SELBSTLERNAUFGABE.md` and
      `team/GRUPPENAUFGABE.md` are committed symlinks to an absolute path on
      one person's Mac (`/Users/…`): broken for everyone else. Make them
      relative (`DE/MITMACHTUTORIUM.md`) or drop them and let
      `tools/set_language.sh` create them, git-ignored
- [ ] after the move to `DE/` and `EN/` folders: `AGENTS.md` still describes
      `name-DE.md`, and `ci/check.sh parity` only checks `-DE.md`/`-EN.md`
      names, so `taxi/DE/x.md` ↔ `taxi/EN/x.md` is not checked
- [ ] get `main` green again: `bash ci/check.sh all` currently fails
  - [ ] `taxi/fahrtdauer/repository.py` imports `pygit2`, which is not in
        `taxi/requirements.txt`: 3 failed and 6 errors in `taxi/tests`
        (`test_fahrtdauer.py`). Add `pygit2` to the requirements (or the day-12
        lockfile), or read the commit with `git rev-parse HEAD` as before
  - [ ] `taxi/tests/test_dvc.py` still expects the stages `vorbereiten`,
        `trainieren`; `taxi/dvc.yaml` now starts with `holen`. Update the test
  - [ ] once both are green: run all of `taxi/tests` in the day-13 workflow
        `taxi.yml` (`python -m pytest -v tests`), not only the two course files
  - [ ] ruff format for `notebooks/*.ipynb` (and any new code): `just fmt`
  - [ ] team coverage is 50 % because `team/pipeline-duplicate.py` has no
        tests: merge it into `team/pipeline.py` (commit "duplicate pipelines,
        merge later") or exclude it in `ci/coveragerc` until then
- [ ] enable GitHub Actions on the fork `llm-error-contact/mlops-shango`
      (Actions tab), so pushed branches get CI before a pull request
- [ ] one Dockerfile for the team image: `dvc/Dockerfile` (day 10, `dvc[s3]`
      task) and `team/Dockerfile` + `team/requirements.txt` (already with
      `dvc[s3]`) now duplicate each other; pick one and point the texts and
      `justfile` there
- [ ] build scripts: `taxi/build-dvc.sh` still builds `taxi-dvc:1` (day 10
      needs `taxi-dvc:2`), `dvc/podman-build-dvc.sh` hard-codes `--arch arm64`;
      replace both with the `justfile` recipes (`just taxi-build`,
      `just team-build`)
- [ ] remove duplicates and leftovers in `team/`: `team-steckbrief.md` vs.
      `docs/team-steckbrief.md`, `README-broken.md`, `timing-build.txt`
- [ ] `.envrc`: `MLFLOW_TRACKING_URI` points to an internal host and
      `T2_DAY=09` is fixed; move both into the git-ignored `.env` (day 12
      adds `taxi/.env.example` and `team/.env.example`;
      `dotenv_if_exists .env` only reads a root `.env`)
- [ ] secret scan in CI and pre-commit: gitleaks (`ghcr.io/gitleaks/gitleaks`,
      pinned) on every push, same as the day-12 self-study task
- [ ] Terraform state (`taxi/infra`, `team/infra` from day 12) is local per
      person; a shared backend with locking (S3 on MinIO) before the team
      relies on it
- [ ] tests that `taxi/vorlagen/dvc-nachholen.yaml` matches `taxi/dvc.yaml`
      (dropped from `taxi/tests/test_dvc.py` in the merge) and that no
      `dvc.yaml` sits in `vorlagen/`
- [ ] smoke-test the start notebooks in CI (`jupyter nbconvert --execute`
      with downloads faked or skipped offline)
- [ ] a CI job that runs `dvc repro` for `taxi/` against a MinIO service
      container, so pipeline breaks show up before class
- [ ] dependency updates: Dependabot or Renovate for `uv.lock`, the
      Dockerfiles and GitHub Actions, grouped and pinned to course versions
- [ ] pre-commit hook (ruff format, ruff check, `tools/md_zeilen.py --pruefen`)
- [ ] publish the check image `tools/Dockerfile` to GHCR, so nobody needs to
      build it locally

