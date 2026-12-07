# Day 11 · Group task: the team repository on GitHub

13:00–14:30 · folders `team/` and `.github/` · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/GRUPPENAUFGABE.md)

Following [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md) (German). One
person shares the screen. No plenary. Git in the VS Code terminal, not in the
container.

**Deviations from the course:**

- Our team repository already exists: this repo,
  `Karlshochschule-Management-Institut/mlops-shango`, with `taxi/` and `team/`.
  `git remote add origin` and the first push are not needed. If you work with
  a fork, the team repository is your `upstream`.
- `.gitattributes` with `* text=auto eol=lf` is already in the root folder.
- `git log --all --oneline -S kurs-minio-2026` finds commits here (5 as of
  07.12.): the MinIO password is a fixed course value and appears in the task
  texts. Instead, check that no `.dvc/config.local` is in Git
  (`git ls-files | grep config.local` without output) and no real password.
- The ADRs go into `team/docs/adr/`, the pull request template into `.github/`
  in the root folder (GitHub only reads it there). The templates are in
  [`vorlage/`](../vorlage/), not in `lab11/team/vorlagen`.
- The ruleset applies to the whole repo, including `taxi/`.

## A4 · The team project on GitHub

| Time  | Task                                                                                             | Where                                                                                   |
| ----- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| 13:00 | A4.1: check the state: `git status`, no password, no `config.local`; everyone clones             | commands only                                                                           |
| 13:15 | A4.2: ruleset "main schützen", squash and merge only, automatically delete head branches         | GitHub, Settings                                                                        |
| 13:25 | A4.3: answer the six questions on the branching strategy together                                | [`vorlage/adr-0002-branching-strategie.md`](../vorlage/adr-0002-branching-strategie.md) |
| 13:35 | A4.4 A: pull request template as `.github/pull_request_template.md`                              | [`vorlage/pull_request_template.md`](../vorlage/pull_request_template.md)               |
| 13:35 | A4.4 B: `team/docs/adr/0002-branching-strategie.md`                                              | [`vorlage/adr-0002-branching-strategie.md`](../vorlage/adr-0002-branching-strategie.md) |
| 13:35 | A4.4 C: two sections in `team/README.md`, ADR-0001 from day 3 as `team/docs/adr/0001-<thema>.md` | [`vorlage/readme-abschnitt.md`](../vorlage/readme-abschnitt.md)                         |
| 13:35 | A4.4 D: `team/docs/adr/0003-ein-repository.md`                                                   | [`vorlage/adr-0003-ein-repository.md`](../vorlage/adr-0003-ein-repository.md)           |
| Extra | Release `v0.6.0` on GitHub                                                                       | GitHub, Releases                                                                        |

Ruleset (A4.2) on GitHub: Settings, Rules, Rulesets, New branch ruleset, name
`main schützen`, Active, Include default branch, Require a pull request before
merging with 1 approval, Dismiss stale pull request approvals, Require
conversation resolution. Then Settings, General, Pull Requests: only Allow
squash merging, Automatically delete head branches on. This needs the Admin
role in the repository.

Pull requests (A4.4), each person, your initials instead of `ab`:

```bash
git switch main
git pull
git switch -c ab/pr-vorlage
git add .github
git commit -m "Vorlage für Pull Requests"
git push -u origin ab/pr-vorlage
```

Reviews go round: A by B, B by C, C by D, D by A. Each review has at least one
comment on a line. After the approval: Squash and merge. A best merges first,
so all later pull requests have the template.

ADR-0003 concerns us directly: this repo is already a monorepo with two
projects. Write down whether it should stay that way when Terraform (day 12)
and GitHub Actions (day 13) are added.

## Submission

One person per team by 23:59, under *Assignments*.

- [ ] `team/docs/adr/0002-branching-strategie.md`
- [ ] Screenshot of the Rulesets page
- [ ] Link to the repository as a comment
- [ ] AI use (whether and what for)

Check first:

- [ ] No `.dvc/config.local` in Git, no real password in the history
- [ ] Ruleset "main schützen" is Active, only squash and merge allowed
- [ ] ADR-0002 answers all six questions, the alternatives are filled in
- [ ] Each person has a pull request with review; each review has a comment on
      a line
- [ ] Whatever wasn't merged by 14:30 is merged by 23:59

## Troubleshooting

| Message                                                  | Fix                                                                                                     |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `remote: Repository not found`                           | Invitation to the organisation not accepted yet, or signed in with another GitHub account               |
| `GH013: Repository rule violations found`                | Branch protection works. Create a branch, `git push -u origin <branch>`                                 |
| `rejected ... (fetch first)`                             | GitHub has newer commits, e.g. from Commit suggestion. First `git pull`, then `git push`                |
| `Merging is blocked`                                     | The approval is missing, or a comment is open: Resolve conversation                                     |
| `This branch has conflicts that must be resolved`        | `git fetch`, `git merge origin/main`, resolve in VS Code, `git add`, `git commit --no-edit`, `git push` |
| `GH007: Your push would publish a private email address` | Set the noreply address, `git commit --amend --reset-author --no-edit`, push again                      |
| `detected dubious ownership in repository`               | Run the `git config --global --add safe.directory …` command from the message                           |
| The log shows `MLOps-Kurs`                               | The commit ran in the container. From today Git runs in the VS Code terminal                            |

More: [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md), section *Wenn es
hakt*.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
