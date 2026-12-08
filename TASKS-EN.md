# Tasks day 12 · Lockfile, .env and Terraform

Tuesday, 8 Dec 2026 · branch `lab12` · [Deutsch](TASKS-DE.md)

The tasks are comments `# AUFGABE Ax.y` in the code, where you change it. The
day-part files are also the submission checklists. Open spots of earlier days
are marked `# AUFGABE Tag N …`; their texts are on the branches `lab09` to
`lab11`. Git in the VS Code terminal; Python, DVC and Terraform in containers;
all commands in the root folder.

## Self-study task (14:30–16:00)

[`taxi/EN/SELBSTLERNAUFGABE.md`](taxi/EN/SELBSTLERNAUFGABE.md), everyone on
their own, due 23:59.

| Task | What                                                      | Where                                                                      |
| ---- | --------------------------------------------------------- | -------------------------------------------------------------------------- |
| A5.1 | gitleaks over the exercise repository's history           | [`taxi/vorlagen/geheim-uebung.bundle`](taxi/vorlagen/geheim-uebung.bundle) |
| A5.2 | Remove `.env` from all commits with `git filter-repo`     | exercise repository, commands only                                         |
| A5.3 | Check this repo with `git`, `taxi/` with `dir`            | commands only                                                              |
| A5.4 | Five sentences: real key, why `kurs-minio-2026` is missed | submission                                                                 |

## Group task (13:00–14:30)

[`team/EN/GRUPPENAUFGABE.md`](team/EN/GRUPPENAUFGABE.md), one submission per
team, 23:59.

| Task | What                                                   | Where                                                          |
| ---- | ------------------------------------------------------ | -------------------------------------------------------------- |
| A4.1 | Pull request: lockfile with uv (210 packages)          | [`team/requirements.txt`](team/requirements.txt)               |
| A4.2 | Pull request: `.env.example`, `.gitignore`, README     | [`.gitignore`](.gitignore), [`team/README.md`](team/README.md) |
| A4.3 | Pull request: bucket `team-strombedarf` with Terraform | [`team/vorlage/main.tf`](team/vorlage/main.tf)                 |
| A4.4 | Reviews in turn, squash and merge                      | GitHub                                                         |
| A4.5 | Extra: `team-dev:0.5`, switch remote, recompute        | [`team/Dockerfile`](team/Dockerfile)                           |

Instructions (German): [`team/vorlage/ANLEITUNG.md`](team/vorlage/ANLEITUNG.md).

## Hands-on tutorial (08:00–12:15)

[`taxi/EN/MITMACHTUTORIUM.md`](taxi/EN/MITMACHTUTORIUM.md), no submission.

| Task | What                                                  | Where                                                            |
| ---- | ----------------------------------------------------- | ---------------------------------------------------------------- |
| A1.1 | `requirements.in` and lockfile with uv (53 packages)  | [`taxi/requirements.txt`](taxi/requirements.txt)                 |
| A1.2 | New `Dockerfile-dvc`, image `taxi-dvc:3`, `dvc repro` | [`taxi/Dockerfile-dvc`](taxi/Dockerfile-dvc)                     |
| A2   | Credentials in `taxi/.env`, delete `config.local`     | [`taxi/vorlagen/env-vorlage.txt`](taxi/vorlagen/env-vorlage.txt) |
| A3   | Bucket `taxi-daten` with Terraform, state not in Git  | [`taxi/vorlagen/infra/`](taxi/vorlagen/infra/)                   |
| A3.4 | If done: DVC remote to `taxi-daten`                   | [`taxi/.dvc/config`](taxi/.dvc/config)                           |

All spots in the code: `git grep -n "AUFGABE A"`.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
