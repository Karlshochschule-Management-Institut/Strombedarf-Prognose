# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Copilot, Cursor, …) and
human maintainers working on this repository. Read this file before changing
anything.

## What this repo is

The working repository of team Shango in the KHMI course T2 *KI-Infrastruktur
& MLOps*. It holds two projects side by side:

- `taxi/` – the individual project of the course (taxi trip duration,
  package `fahrtdauer`), the same for every participant.
- `team/` – the group project Strombedarf (hourly grid load in Germany,
  `pipeline.py`).

Both share one Git repository; DVC runs per project (`dvc init --subdir`).
Course dates, fees, certificates and exam rules are KHMI's; point people there.

## Layout

```
README.md               entry point (team-maintained)
AGENTS.md, CLAUDE.md    agent instructions (CLAUDE.md only imports this file)
TASKS-DE.md, -EN.md     all tasks of the current course day, with links into the code
PAPERS.md               further reading of all days, each source once (German)
TODO.md                 open repo work outside the course tasks
justfile                short commands (just setup, just check, …), via uv
pyproject.toml, uv.lock Python 3.14 project; groups dev and test
ruff.toml               formatter and linter config
ci/<stage>.sh           one script per CI stage (format, markdown, lint, parity,
                        test, build, train, gate, release), shared by GitHub
                        Actions and `just <stage>`; ci/lib.sh shared helpers
ci/check.sh             runs one stage or `all` (`just check`); stage table
.github/workflows/      GitHub Actions -> ci/<stage>.sh
tools/md_zeilen.py      Markdown: wraps text to 80, checks max. 120, aligns tables
tools/Dockerfile        check image shango-tools (Python, Git, uv, just); usage in tools/README.md
mlflow/, minio/         local services (docker compose)
dvc/                    tool image and helper scripts for DVC shells
notebooks/              start notebooks from the course
taxi/                   individual project; MITMACHTUTORIUM-*.md, SELBSTLERNAUFGABE-*.md, tests/
team/                   group project; GRUPPENAUFGABE-*.md, docs/, vorlage/, tests/
```

**Do not add folders named after a day or lab** (no `lab10/`, no
`aufgaben/2026-12-04_…`). The day is in the branch name; the files keep their
place in `taxi/` and `team/`.

## Branch model

| Branch    | Content                                                                                                                        |
| --------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `main`    | the team's state; mirrors `upstream/main` until the team decides otherwise                                                     |
| `tooling` | checks, CI, justfile, tests, agent instructions; merged into every `labNN`                                                     |
| `labNN`   | course day NN (`lab09`, `lab10`, …): material and tasks of that day; starts from `lab<NN-1>` (`lab09` from `main` + `tooling`) |

Remotes: `origin` = `git@github.com:llm-error-contact/mlops-shango.git`
(push target, key `~/.ssh/khmi-tutorium` via `core.sshCommand`), `upstream` =
the Karlshochschule repository, **read only** (push URL disabled). Never push
to `upstream`. Push only after the maintainer says so.

Commit identity: `llm.error.contact <llm@error.contact>`; agents add their own
`Co-Authored-By:` trailer. Commit messages short, imperative, may be bilingual
(`Tag 10: Aufgaben – DVC II / tasks`).

## Tasks (important)

- **Tasks live in the code** as comments `# AUFGABE Ax.y: …` (YAML too), placed
  where the change happens. Leave a runnable skeleton.
- **Day-part files** list the steps, link to the `AUFGABE` places and are at
  the same time the submission checklist (`- [ ]`); there are no separate
  submission templates:
  - `taxi/MITMACHTUTORIUM-DE.md` / `-EN.md` – morning, hands-on tutorial
  - `team/GRUPPENAUFGABE-DE.md` / `-EN.md` – midday, group task
  - `taxi/SELBSTLERNAUFGABE-DE.md` / `-EN.md` – afternoon, self-study task
- **`TASKS-DE.md` / `TASKS-EN.md`** at the root: all tasks of the day in three
  sections (Selbstlernaufgabe, Gruppenaufgabe, Mitmachtutorium) with links to
  the code.
- Each `labNN` branch replaces these files with the content of day NN.
- **Do not solve tasks.** Add only what the course material gives. Keep course
  material as close to the original as possible; where the shared repo needs
  something else, say so in the Markdown as *Abweichung vom Kurs* instead of
  changing course code.

## Languages

- Code, comments, identifiers, output messages and `# AUFGABE` markers:
  **German only**.
- DE/EN pairs (`name-DE.md` + `name-EN.md`, same content): `TASKS-*` and the
  three day-part files. English texts quote German code names verbatim and use
  a decimal point; German texts use a decimal comma.
- Everything else stays in the language the team wrote it in.
  `bash ci/parity.sh` checks the pairs (`-DE.md`/`-EN.md` and `DE/`/`EN/`).

## Content conventions

- Markdown text lines: 80 characters, at most 120 (code blocks exempt; CI
  fails above 120). `just fmt` wraps.
- Tables: one row per entry, columns padded so every `|` sits above the one in
  the row below (`just fmt` aligns them). For tables 120 characters is a
  recommendation, not a limit: keep cells short, but do not split a cell over
  continuation rows; no `<br>`.
- Numbers in task texts (RMSE, file counts) come from actually running the
  steps (Docker or Podman; with SELinux add `,relabel=private` to bind mounts).
- GDPR: no personal, customer or employer data. Team members appear only by
  their pseudonyms. Credentials only in `.dvc/config.local` or `.env`, never in
  Git; the MinIO login `kurs` / `kurs-minio-2026` is a fixed course value.
- Authorship: files written by an AI carry a line
  `Authored by <model name> (<model id>) · <vendor> · <YYYY-MM-DD>` in the
  file's comment syntax (Markdown: `<sub>✦ …</sub>` footer after `---`). Do not
  stamp files the team or the course wrote.
- YAML files use `.yaml` and start with `---` where the tool allows it.
- Further reading: papers, books and docs found for a day go into `PAPERS.md`
  under `### Tag NN · <topic>` (papers) or the sections *Bücher* / *Online*.
  Each source appears once, at the day it first came up; a later day only adds
  a note to the existing entry. Cite only what a trustworthy source confirms
  (publisher, DOI, arXiv, proceedings, official docs): authors, year, title,
  venue, no invented links.
- `TODO.md`: remove items that are done; add repo work you notice that is not
  a course task.

## Checks

```bash
just setup              # uv: .venv with Python 3.14, groups dev and test
just check              # everything CI runs: format, markdown, lint, parity, tests
just fmt                # ruff format + wrap Markdown
just test team          # one stage, one project: bash ci/test.sh team (min. 80 %)
just build taxi         # image build as in CI: bash ci/build.sh taxi
```

Without local uv/just, use the check image (see `tools/README.md`):
`docker build -t shango-tools:1 -f tools/Dockerfile tools`, then
`docker run --rm -v .:/repo -v shango-cache:/cache shango-tools:1`.

Every check is on by default and can be switched off with a repository
variable `KHMI_CHECK_<NAME>=false` (all: `KHMI_CHECKS=false`).

Tests run offline: downloads, MLflow, Git and DVC are replaced by fakes in
`conftest.py`. They must pass with the day's tasks open **and** after they are
solved: skip a check that needs a solved task.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
