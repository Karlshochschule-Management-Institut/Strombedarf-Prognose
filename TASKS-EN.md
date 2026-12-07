# Tasks day 11 · Git, branching and pull requests

Monday, 2026-12-07 · branch `lab11` · [Deutsch](TASKS-DE.md)

The tasks are comments `# AUFGABE Ax.y` in the code, where you change it. The
day-part files double as submission checklists. Open spots from days 9 and 10
are marked `# AUFGABE Tag 9 …` and `# AUFGABE Tag 10 …`; their texts are on
branches `lab09` and `lab10`. From today Git runs in the VS Code terminal, not
in the container.

## Self-study task (14:30–16:00)

[`taxi/EN/SELBSTLERNAUFGABE.md`](taxi/EN/SELBSTLERNAUFGABE.md), everyone on
their own, submission 23:59.

| Task | What                                                          | Where                                                                              |
| ---- | ------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| A5   | pre-commit with ruff in the root folder, block on large files | [`taxi/vorlagen/pre-commit-config.yaml`](taxi/vorlagen/pre-commit-config.yaml)     |
| A6   | One pull request on one of four topics, two reviews           | [`team/pipeline.py`](team/pipeline.py) (topic 2), [`team/vorlage/`](team/vorlage/) |

## Group task (13:00–14:30)

[`team/EN/GRUPPENAUFGABE.md`](team/EN/GRUPPENAUFGABE.md), one submission per
team, 23:59.

| Task | What                                                            | Where                                                                                            |
| ---- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| A4.1 | Check the state: no password, no `config.local`                 | commands only                                                                                    |
| A4.2 | Ruleset "main schützen", squash and merge only                  | GitHub, Settings                                                                                 |
| A4.3 | Six questions on the branching strategy                         | [`team/vorlage/adr-0002-branching-strategie.md`](team/vorlage/adr-0002-branching-strategie.md)   |
| A4.4 | Pull requests: PR template, ADR-0002, README sections, ADR-0003 | [`team/vorlage/`](team/vorlage/), guide [`team/vorlage/ANLEITUNG.md`](team/vorlage/ANLEITUNG.md) |

## Hands-on tutorial (08:00–12:15)

[`taxi/EN/MITMACHTUTORIUM.md`](taxi/EN/MITMACHTUTORIUM.md), no submission.

| Task | What                                                          | Where                                 |
| ---- | ------------------------------------------------------------- | ------------------------------------- |
| A1   | Clone the practice repository, branch, push to `main` fails   | `git-uebung` on GitHub, commands only |
| A2   | Review in pairs: suggestion, Request changes, Approve, squash | GitHub                                |
| A3   | Resolve a merge conflict in `params.yaml`, close the PR       | `git-uebung`, commands only           |

All spots in the code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
