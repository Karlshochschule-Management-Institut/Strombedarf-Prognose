# Day 12 · Group task: make the team repository reproducible

13:00–14:30 · folder `team/` · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/GRUPPENAUFGABE.md)

Following [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md) (German), through
pull requests with review as on day 11. **A** is the person running MinIO and
MLflow. Your initials instead of `ab`. No plenary.

**Deviations from the course:**

- Instead of `lab4/team` the folder `team/` in this repo, instead of
  `lab12/team` the folder [`vorlage/`](../vorlage/). All commands in the
  **root folder** `mlops-shango/`, the container with `-w /work/team`.
- A4.2: the line `.env` goes into the `.gitignore` in the root folder, so it
  applies to `taxi/` and `team/`. `team/README.md` has no section “Ab Tag 10
  mit Remote und MLflow” and no password; only the new section is needed.
- A4.5: `team/.dvc/config` is not in Git. So instead of `dvc remote modify`:
  `dvc remote add -d minio s3://team-strombedarf/daten` and
  `dvc remote modify minio endpointurl http://host.docker.internal:9000`.
- Rootless Podman: `--userns=keep-id` after `podman run` with `team-dev:0.5`,
  the image runs as user `kurs`.

## A4 · Three pull requests

Everyone first: `git switch main`, `git pull`.

| Time  | Task                                                        | Where                                                                        |
| ----- | ----------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 13:05 | A4.1 B: lockfile with uv, branch `ab/lockfile`              | [`requirements.txt`](../requirements.txt)                                    |
| 13:05 | A4.2 C: `team/.env.example`, `.env` in `.gitignore`, README | [`env-vorlage.txt`](../vorlage/env-vorlage.txt), [`README.md`](../README.md) |
| 13:05 | A4.3 A: bucket `team-strombedarf` with Terraform            | [`main.tf`](../vorlage/main.tf)                                              |
| 13:45 | A4.4: reviews in turn, squash and merge                     | GitHub                                                                       |
| Extra | A4.5 A: build `team-dev:0.5`, switch remote, recompute      | [`Dockerfile`](../Dockerfile)                                                |

A4.1 (B):

```bash
git switch -c ab/lockfile
git mv team/requirements.txt team/requirements.in
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/team ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-11-21
git add team/requirements.in team/requirements.txt
git commit -m "Lockfile mit uv"
git push -u origin ab/lockfile
```

Expected: `Resolved 210 packages`, including `numpy==2.5.5` and
`dvc==3.67.1`. Put both in the description.

A4.2 (C): `git switch -c ab/env`,
`cp team/vorlage/env-vorlage.txt team/.env.example`, the line `.env` in the
root [`.gitignore`](../../.gitignore). In `team/README.md` at the marked spot
at the end of “Reproduzieren” (German, like the README):

````markdown
Ab Tag 12 mit Lockfile und .env (Image `team-dev:0.5`). Vorher `.env.example`
nach `.env` kopieren und die Werte eintragen. Die `.env` kommt nie in Git. Im
Wurzelordner des Repos:

```
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file
team/.env --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.5 bash
```
````

Then `git add team/.env.example .gitignore team/README.md`,
`git commit -m ".env für Zugangsdaten"`, `git push -u origin ab/env`.

A4.3 (A):

```bash
git switch -c ab/terraform
mkdir team/infra
cp team/vorlage/main.tf team/infra/
cp team/vorlage/infra-gitignore.txt team/infra/.gitignore
cp team/vorlage/env-vorlage.txt team/.env
```

In `team/infra/main.tf` replace `team-PROJEKT` with `team-strombedarf` and
delete the comments above it. In `team/.env` the values from this morning and
your initials at `AUTOR`. Then:

```bash
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file team/.env --mount "type=bind,src=.,target=/work" -w /work/team/infra --entrypoint sh hashicorp/terraform:1.17.2
```

There `terraform init`, `plan`, `apply` (with `yes`), `plan` again, `exit`.
Then `git add team/infra`, `git status`,
`git commit -m "Bucket mit Terraform"`, `git push -u origin ab/terraform`.
**Only `git add team/infra`, never `git add .`:** until A4.2 is merged,
`git status` shows `team/.env` as a new file.

A4.4: B reviews A's pull request, C reviews B's, A reviews C's. Check: no key,
no `terraform.tfstate`, no `.terraform/`, no `.env`, every lockfile line with
`==`.

A4.5 (extra, A): after A4.1 is merged `git switch main`, `git pull`,
`docker build -t team-dev:0.5 team`. Once all three are merged:

```bash
git pull
rm team/.dvc/config.local
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file team/.env --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.5 bash
```

In the container `dvc remote add -d minio s3://team-strombedarf/daten`,
`dvc remote modify minio endpointurl http://host.docker.internal:9000`,
`dvc repro --force` (same metric as before), `dvc push`, `exit`.
`team/.dvc/config` (and maybe `team/dvc.lock`) as a small pull request.

Alone in the team: all three in a row (A4.2 first, then A4.1, then A4.3); the
course instructor gives the approval. With two people, B does A4.1 and A4.2.

## Submission

One person per team by 23:59, in their self-study task under *Aufgaben*.

- [ ] Links to the three pull requests
- [ ] Screenshot of the MinIO console with the bucket `team-strombedarf` (with
      the folder `daten` if A4.5 worked)
- [ ] Number of packages in the lockfile

Check before:

- [ ] Every line in `team/requirements.txt` has `==`, 210 packages
- [ ] `team/.env.example` is in Git, `team/.env` is not
- [ ] `team/infra` holds in Git only `.gitignore`, `.terraform.lock.hcl` and
      `main.tf`
- [ ] The second `terraform plan` reported `No changes`; the output is in the
      description of A4.3
- [ ] What was not merged by 14:30 is merged by 23:59

## Troubleshooting

| Message                                               | Fix                                                                                                  |
| ----------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| `cp: … No such file or directory`                     | The terminal is not in the root folder `mlops-shango`                                                |
| `.env` is in the pull request                         | At once `git rm --cached team/.env`, commit, push. Real keys would now have to be changed            |
| `variable '…' contains whitespaces`                   | Spaces around the equals sign in `.env`                                                              |
| `Unable to locate credentials`                        | The shell ran without `--env-file team/.env`, or `.env` lacks values                                 |
| `bucket already exists!`                              | `terraform import minio_s3_bucket.daten team-strombedarf`, then `terraform plan`                     |
| `Access Denied.` or `signature … does not match`      | `MINIO_USER` or `MINIO_PASSWORD` in `team/.env` are missing or wrong                                 |
| `terraform.tfstate` shows up in `git status`          | `team/infra/.gitignore` is missing: copy it from the template                                        |
| `This branch has conflicts` in `.gitignore` or README | `git fetch`, `git merge origin/main`, keep both parts, `git add`, `git commit --no-edit`, `git push` |
| `Permission denied` when saving (Linux)               | A container wrote as root: `sudo chown -R $USER ~/Kurs`                                              |

More: [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md), section *Wenn es
hakt*.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
