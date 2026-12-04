# Day 10 · Self-study task: bringing back an old run

14:30–16:00 · folder `taxi/` · [All tasks](../TASKS-EN.md) ·
[Deutsch](SELBSTLERNAUFGABE-DE.md)

Everyone on their own, in the shell with `taxi-dvc:2` as in the
[hands-on tutorial](MITMACHTUTORIUM-EN.md). MLflow and MinIO are running.

**Differences from the course:** go back to your own branch with `git switch -`
instead of `git checkout main`. The fresh clone needs `cd /tmp/frisch/taxi`, go
back with `cd /work/taxi`.

## A5 · Bringing back an old run

Commands only. In MLflow (experiment `taxi-fahrtdauer`, filter
`tags.zweck = "dvc"`) open the run with `max_depth` 15 and note the commit from
`git_commit`:

```bash
git checkout <commit>
dvc checkout
dvc status
cat metriken.json
dvc repro --force
git status --short
git switch -
dvc checkout
```

Three sentences: what did Git bring back, what did DVC, and why is the RMSE
the same?

Self-check: depth 15 with the February data gives 5.0738, before and after,
and `git status --short` stays empty. Still on January: 5.0930.

## A6 · The same run without your cache

Commands only, the commit from A5 instead of `<commit>`:

```bash
git clone /work /tmp/frisch
cd /tmp/frisch/taxi
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
git checkout <commit>
dvc pull
md5sum models/modell.pkl
cd /work/taxi
```

Five sentences: what else would you need to record so that the run comes out
the same in a year? Think of the five versions from day 5.

## Submission

Everyone by 23:59 under *Aufgaben*.

- [ ] A5: screenshot of the run with the tags
- [ ] A5: output of `dvc repro --force`
- [ ] A5: three sentences: what Git brought back, what DVC, why the RMSE is
      the same
- [ ] A6: output of `md5sum models/modell.pkl`
- [ ] A6: five sentences: what else you would need to record
- [ ] AI use (what for, if any), one sentence at the end

Check first:

- [ ] `dvc repro --force` gave the same RMSE as the run
- [ ] `git status --short` was empty afterwards
- [ ] You went back with `git switch -` and `dvc checkout`
- [ ] `3 files fetched and 3 files added`, and the checksum from `md5sum`
      equals the tag `modell_md5`
- [ ] Linux with Docker only: `exit`, then in the repo root
      `sudo chown -R $USER .`

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
