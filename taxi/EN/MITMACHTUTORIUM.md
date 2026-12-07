# Day 11 · Hands-on tutorial: Git, branching and pull requests

08:00–12:15 · practice repository on GitHub · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/MITMACHTUTORIUM.md)

Today Git runs in the VS Code terminal on your own machine, with your own name,
not in the container. You don't need Docker today. Instead of `ab`, always your
initials. Prerequisite: you have accepted the invitation to the organisation
Karlshochschule-Management-Institut
(github.com/orgs/Karlshochschule-Management-Institut/invitation).

**Deviation from the course:** the tutorial runs in the practice repository
`git-uebung`, not in this repo. Clone it **next to** `mlops-shango` (in the
`Kurs` folder), not inside it.

## A1 · The first pull request

Commands only, in the VS Code terminal in the `Kurs` folder:

```bash
git config --global user.name
git config --global user.email
git clone https://github.com/Karlshochschule-Management-Institut/git-uebung.git
cd git-uebung
git log --oneline
git switch -c ab/regel
cp regeln/VORLAGE.md regeln/ab.md
```

On first access, the GitHub sign-in opens in the browser. Name and e-mail from
`git config` are in every commit. If you don't want to show your private
address: on GitHub Settings, Emails, "Keep my email addresses private", and set
the noreply address:
`git config --global user.email "…@users.noreply.github.com"`.

Fill in `regeln/ab.md`: one rule you would check when reviewing ML code, what
you look for and why. Then:

```bash
git add regeln/ab.md
git commit -m "Review-Regel von ab"
git push origin HEAD:main
git push -u origin ab/regel
```

Open the link after `Create a pull request for 'ab/regel' on GitHub by
visiting`, write a description, Create pull request.

- [ ] The direct push to `main` was rejected:
      `GH013: Repository rule violations found for refs/heads/main`
- [ ] The push of `ab/regel` worked; the pull request shows Review required

## A2 · Review in pairs

Your reviewer is the next person in your team in alphabetical order of first
names; the last one takes the first. If nobody reacts within 5 minutes: say so
in the chat, the trainer takes over.

1. In your own pull request, choose the person next to Reviewers.
2. As reviewer: Files changed, blue plus on a line, suggest a better line with
   the suggestion icon, one sentence why. Start a review, then Review changes,
   Request changes, Submit review.
3. As author: Commit suggestion, Commit changes, Resolve conversation, locally
   `git pull`.
4. As reviewer: Review changes, Approve, Submit review.
5. As author: Squash and merge, locally `git switch main`, `git pull`.

- [ ] Your pull request has an accepted suggestion and an approval and is in
      `main` via Squash and merge
- [ ] You reviewed a pull request: first Request changes, then Approve

## A3 · A merge conflict

Branch off from the old state `start`; meanwhile `main` has `max_depth: 12`:

```bash
git switch -c ab/tiefe start
```

In `params.yaml` change `max_depth: 10` to your own value, e.g. 15 (not 10, not
12), then:

```bash
git commit -am "Tiefe 15"
git push -u origin ab/tiefe
git fetch
git merge origin/main
```

Open a pull request: `This branch has conflicts that must be resolved`. After
`git merge origin/main`, Git reports
`CONFLICT (content): Merge conflict in params.yaml`. In VS Code, Accept Current
Change or Accept Incoming Change, save, then:

```bash
git add params.yaml
git commit --no-edit
git push
```

- [ ] The pull request shows
      `This branch has no conflicts with the base branch`
- [ ] The pull request is **closed, not merged** (Close pull request)

More messages and fixes: the *Troubleshooting* table in the
[group task](../../team/EN/GRUPPENAUFGABE.md) and in
[`../../team/vorlage/ANLEITUNG.md`](../../team/vorlage/ANLEITUNG.md) (German).

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
