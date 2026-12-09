# Tasks day 13 · CI with GitHub Actions

Wednesday, 2026-12-09 · branch `lab13` · [Deutsch](TASKS-DE.md)

The tasks are comments `# AUFGABE Ax.y` in the code, where you change it. The
files of the day parts are also the submission checklists. Open spots from
earlier days are called `# AUFGABE Tag N …`; their texts are in the branches
`lab09` to `lab12`. Git in the VS Code terminal, tests and builds in
containers and on GitHub, all commands in the root folder.

## Self-study task (14:30–16:00)

[`taxi/EN/SELBSTLERNAUFGABE.md`](taxi/EN/SELBSTLERNAUFGABE.md), everyone on
their own, due 23:59.

| Task | What                                                    | Where                                                          |
| ---- | ------------------------------------------------------- | -------------------------------------------------------------- |
| A5.1 | Docker build with cache, three times of `taxi-build`    | [`taxi/vorlagen/ci-schnell.yml`](taxi/vorlagen/ci-schnell.yml) |
| A5.2 | Status badge in `taxi/README.md`                        | new file                                                       |
| A5.3 | Measure it yourself: a comment, then `requirements.txt` | [`taxi/requirements.txt`](taxi/requirements.txt)               |
| A5.4 | Two sentences: why the cache stops helping then         | submission                                                     |

## Group task (13:00–14:30)

[`team/EN/GRUPPENAUFGABE.md`](team/EN/GRUPPENAUFGABE.md), one submission per
team, 23:59.

| Task | What                                                     | Where                                                                                                    |
| ---- | -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| A4.1 | Workflow `.github/workflows/team.yml` via pull request   | [`team/vorlage/ci.yml`](team/vorlage/ci.yml)                                                             |
| A4.2 | At least two tests for `vorbereiten`                     | [`team/vorlage/test_pipeline.py`](team/vorlage/test_pipeline.py), [`team/pipeline.py`](team/pipeline.py) |
| A4.3 | Ruleset: `team-lint`, `team-test`, `team-build` required | GitHub                                                                                                   |
| A4.4 | Extra: break `vorbereiten`, does `team-test` turn red?   | [`team/pipeline.py`](team/pipeline.py)                                                                   |

Instructions (German): [`team/vorlage/ANLEITUNG.md`](team/vorlage/ANLEITUNG.md).

## Hands-on tutorial (08:00–12:15)

[`taxi/EN/MITMACHTUTORIUM.md`](taxi/EN/MITMACHTUTORIUM.md), no submission.

| Task | What                                                     | Where                                                        |
| ---- | -------------------------------------------------------- | ------------------------------------------------------------ |
| A1.1 | No credentials in the history                            | commands only                                                |
| A1.2 | Workflow stage 1: linter (`taxi-lint`)                   | [`taxi/vorlagen/ci-1.yml`](taxi/vorlagen/ci-1.yml)           |
| A2.1 | Seven tests into `taxi/tests/`, locally `7 passed`       | [`taxi/vorlagen/tests/`](taxi/vorlagen/tests/)               |
| A2.2 | Workflow stage 2: tests (`taxi-test`)                    | [`taxi/vorlagen/ci-2.yml`](taxi/vorlagen/ci-2.yml)           |
| A2.3 | Tom: locations as numbers, test red, `git revert`        | [`taxi/fahrtdauer/merkmale.py`](taxi/fahrtdauer/merkmale.py) |
| A3.1 | Workflow stage 3: Docker build (`taxi-build`, `needs`)   | [`taxi/vorlagen/ci-3.yml`](taxi/vorlagen/ci-3.yml)           |
| A3.2 | Ruleset: three required checks                           | GitHub                                                       |
| A3.3 | Counter-check: a direct push to `main` ends with `GH013` | commands only                                                |
| A3.4 | Exercise: find six mistakes in a workflow                | [`taxi/vorlagen/uebung/`](taxi/vorlagen/uebung/)             |

All spots in the code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
