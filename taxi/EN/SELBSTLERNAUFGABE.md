# Day 12 · Self-study task: find and remove keys

14:30–16:00 · exercise repository and this repo ·
[All tasks](../../TASKS-EN.md) · [Deutsch](../DE/SELBSTLERNAUFGABE.md)

Each person individually, in the VS Code terminal. All keys in the exercise
repository are made up. This task has no place in the code.

**Deviations from the course:**

- The exercise repository is
  [`../vorlagen/geheim-uebung.bundle`](../vorlagen/geheim-uebung.bundle) in
  this repo. Clone it **next to** `mlops-shango` (in the `Kurs` folder), not
  into it.
- A5.3: `taxi/` and `team/` are one repository. One run with `git` checks
  both, `dir` only `taxi/` (where your `.env` is).
- Podman: under SELinux add `,relabel=private` to every `--mount`.

## A5.1 · Run the scanner

In the VS Code terminal in the `Kurs` folder:

```bash
git clone -c core.autocrlf=false mlops-shango/taxi/vorlagen/geheim-uebung.bundle geheim-uebung
cd geheim-uebung
git log --oneline
docker run --rm -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e "GIT_CONFIG_VALUE_0=*" --mount "type=bind,src=.,target=/repo" ghcr.io/gitleaks/gitleaks:v8.30.1 git /repo -v
```

`-c core.autocrlf=false`: Git on Windows does not change line endings,
otherwise `git filter-repo` aborts in A5.2.

- [ ] `3 commits scanned` and `leaks found: 2`, both in `.env` in commit
      `e1348d5`, although the file is gone in the last commit

## A5.2 · Remove the file from the history

With the image `taxi-dvc:3` from the hands-on tutorial:

```bash
docker run --rm --mount "type=bind,src=.,target=/work" taxi-dvc:3 git filter-repo --path .env --invert-paths
git log --oneline
```

Then run the scanner from A5.1 again.

- [ ] `2 commits scanned`, `no leaks found`
- [ ] The last commit has a new ID (`7479000` instead of `bb3248e`)

## A5.3 · Check your own repositories

In the root folder `mlops-shango` the same command as in A5.1. Then only
`taxi/` with `dir` instead of `git`; the scanner then checks all files in the
folder, including your `.env`:

```bash
docker run --rm --mount "type=bind,src=./taxi,target=/repo" ghcr.io/gitleaks/gitleaks:v8.30.1 dir /repo -v
```

As of 8 Dec both report `no leaks found`. If it finds something: do not clean
it up, describe in your submission what it is.

**Linux only, at the end:** `git filter-repo` ran as root; in the VS Code
terminal `sudo chown -R $USER ~/Kurs`.

## A5.4 · Five sentences

- What else would you have had to do with a real key, and in which order?
- Why does the scanner not find `kurs-minio-2026` in your `.env`?

## Submission

Each person by 23:59, under *Aufgaben*.

- [ ] gitleaks output before and after the cleanup
- [ ] Output for `mlops-shango` (with `git`) and `taxi/` (with `dir`)
- [ ] The five sentences
- [ ] AI use (what for, if any), one sentence at the end
- [ ] One person per team in addition: the
      [group task](../../team/EN/GRUPPENAUFGABE.md) submission

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
