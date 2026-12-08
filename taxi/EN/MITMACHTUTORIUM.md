# Day 12 · Hands-on tutorial: lockfile, .env and Terraform

08:00–12:15 · folder `taxi/` · [All tasks](../../TASKS-EN.md) ·
[Deutsch](../DE/MITMACHTUTORIUM.md)

Git runs in the VS Code terminal; Python, DVC and Terraform run in containers.
MLflow (`mlflow/`) and MinIO (`minio/`) must be running. Pull two images right
at the start, this runs during the recap:

```bash
docker pull ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim
docker pull hashicorp/terraform:1.17.2
```

**Deviations from the course:**

- Instead of `lab9/taxi` the folder `taxi/` in this repo, instead of
  `lab12/taxi-neu` the folder [`../vorlagen/`](../vorlagen/). All commands run
  in the **root folder** `mlops-shango/`; the container works with
  `-w /work/taxi`, because DVC needs the `.git` folder in the mount.
- `main` has been protected since day 11. Commit on your own branch:
  `git switch main`, `git pull`, `git switch -c ab/tag12` (your initials
  instead of `ab`). Do not merge this branch: everyone changes `taxi/` the same
  way today, it goes into `main` only once, through one person's pull request.
- Podman: use the full name `docker.io/hashicorp/terraform:1.17.2`; under
  SELinux add `,relabel=private` to every `--mount`.

## A1 · A lockfile with uv

In [`../requirements.txt`](../requirements.txt) and
[`../Dockerfile-dvc`](../Dockerfile-dvc):

```bash
git status
git mv taxi/requirements.txt taxi/requirements.in
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/taxi ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-11-21
```

Expected: `Resolved 53 packages`, then the lockfile. `--exclude-newer` only
takes versions that already existed on 21 Nov 2026, so everyone gets the same
lockfile. In `taxi/requirements.txt` every package has a fixed version, even
`numpy==2.5.5`, and `# via` says who needs it. Then copy the content of
[`../vorlagen/Dockerfile-dvc`](../vorlagen/Dockerfile-dvc) into
`taxi/Dockerfile-dvc` and save:

```bash
docker build -f taxi/Dockerfile-dvc -t taxi-dvc:3 taxi
docker run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:3
```

In the container `dvc repro --force`, then `exit`. Back in the VS Code
terminal:

```bash
git add taxi/requirements.in taxi/requirements.txt taxi/Dockerfile-dvc
git commit -m "Lockfile mit uv"
```

- [ ] Every line in `taxi/requirements.txt` has `==`, 53 packages
- [ ] `dvc repro --force` gives `30 Bäume, Tiefe 20: RMSE 5.0528 Minuten`
      (January: 5.0735), as before

## A2 · Credentials into .env

In [`../.gitignore`](../.gitignore):

```bash
cp taxi/vorlagen/env-vorlage.txt taxi/.env.example
cp taxi/.env.example taxi/.env
```

Open `taxi/.env` in VS Code and fill in, without spaces around the equals sign
and without quotes:

```text
AWS_ACCESS_KEY_ID=kurs
AWS_SECRET_ACCESS_KEY=kurs-minio-2026
MINIO_USER=kurs
MINIO_PASSWORD=kurs-minio-2026
MLFLOW_TRACKING_URI=http://host.docker.internal:5050
```

Add a line `.env` to `taxi/.gitignore`, save both. Then:

```bash
git status --short
rm taxi/.dvc/config.local
git add taxi/.gitignore taxi/.env.example
git commit -m ".env statt config.local"
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file taxi/.env --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:3
```

In the container `dvc status --cloud`, `python -m fahrtdauer.protokoll`,
`exit`.

- [ ] `git status --short` shows `taxi/.gitignore` and `taxi/.env.example`,
      but not `taxi/.env`
- [ ] `Cache and remote 'minio' are in sync.`
- [ ] `Lauf protokolliert: Commit …, Daten 8d7c4dbf, RMSE 5.0528` (January:
      `Daten 33f3af00, RMSE 5.0735`)

## A3 · A bucket with Terraform

In [`../vorlagen/infra/`](../vorlagen/infra/):

```bash
mkdir taxi/infra
cp taxi/vorlagen/infra/main.tf taxi/infra/
cp taxi/vorlagen/infra/gitignore.txt taxi/infra/.gitignore
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file taxi/.env --mount "type=bind,src=.,target=/work" -w /work/taxi/infra --entrypoint sh hashicorp/terraform:1.17.2
```

In the Terraform container (the prompt ends in `/work/taxi/infra #`):
`terraform init`, `terraform plan`, `terraform apply` (type `yes` at
`Enter a value:`), `terraform plan` again, `exit`. Then:

```bash
git add taxi/infra
git status
git commit -m "Bucket mit Terraform"
```

- [ ] `Plan: 1 to add, 0 to change, 0 to destroy.`, then
      `Apply complete! Resources: 1 added, 0 changed, 0 destroyed.`
- [ ] The second `plan` reports
      `No changes. Your infrastructure matches the configuration.`
- [ ] The MinIO console (localhost:9001) shows the bucket `taxi-daten`
- [ ] Under `Changes to be committed` only `taxi/infra/.gitignore`,
      `taxi/infra/.terraform.lock.hcl` and `taxi/infra/main.tf`, no
      `terraform.tfstate`, no `.terraform/`; the commit reports
      `3 files changed`

A3.4, if you are done: point the remote in [`../.dvc/config`](../.dvc/config)
to the new bucket. In the `taxi-dvc:3` container with `--env-file taxi/.env` as
in A2: `dvc remote modify minio url s3://taxi-daten/taxi`, `dvc push`, `exit`
(expected: `3 files pushed`). Then `git add taxi/.dvc/config` and
`git commit -m "DVC-Remote auf taxi-daten"`.

**Linux only, at the end:** uv, DVC and Terraform worked as root in the
container. In the VS Code terminal (not in the container):
`sudo chown -R $USER ~/Kurs`. Again after the self-study time.

## Key commands

| Command                                              | What it does                                                       |
| ---------------------------------------------------- | ------------------------------------------------------------------ |
| `uv pip compile requirements.in -o requirements.txt` | Build the lockfile from the short list                             |
| `… --exclude-newer 2026-11-21`                       | Only versions that already existed on that day                     |
| `… --upgrade-package numpy`                          | Raise an indirect package; change direct ones in `requirements.in` |
| `docker run --env-file taxi/.env …`                  | Every line of `.env` becomes a variable in the container           |
| `terraform init`                                     | Load providers, write `.terraform.lock.hcl`                        |
| `terraform plan`                                     | Show what would change                                             |
| `terraform apply`                                    | Carry out the plan, after `yes`                                    |
| `terraform import <resource> <name>`                 | Take an existing resource into the state                           |
| `dvc remote modify minio url …`                      | Change the remote's address                                        |

## Troubleshooting

| Message                                                        | Fix                                                                                                       |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `File not found: requirements.in`                              | `git mv` is missing, or the container ran without `-w /work/taxi`                                         |
| `Unable to locate credentials`                                 | The shell ran without `--env-file taxi/.env`, or `.env` lacks values                                      |
| `variable '…' contains whitespaces`                            | Spaces around the equals sign in `.env`. Write: `AWS_ACCESS_KEY_ID=kurs`                                  |
| `.env` shows up in `git status`                                | The line `.env` in `taxi/.gitignore` is missing or not saved                                              |
| `.env` was already committed                                   | `git rm --cached taxi/.env`, commit, change the credentials. It stays in the history                      |
| `Apply cancelled.`                                             | At `Enter a value:` type `yes`, not `y`                                                                   |
| `bucket already exists!`                                       | Terraform just doesn't know it: `terraform import minio_s3_bucket.taxi taxi-daten`, then `terraform plan` |
| `The request signature we calculated does not match`           | `MINIO_PASSWORD` in `.env` is wrong                                                                       |
| `The Access Key Id you provided does not exist in our records` | `MINIO_USER` or `AWS_ACCESS_KEY_ID` is wrong; it is `kurs`                                                |
| `Unable to acquire lock`                                       | Mostly on Windows: in the container `dvc config --local core.hardlink_lock true` (no credentials, fine)   |
| `Access Denied.` with Terraform                                | `MINIO_USER` and `MINIO_PASSWORD` are empty, or the shell ran without `--env-file taxi/.env`              |
| `connection refused` with Terraform                            | MinIO is not running: `docker compose -f minio/compose.yaml up -d`                                        |
| `Failed to resolve 'host.docker.internal'` or `no such host`   | `--add-host=host.docker.internal:host-gateway` is missing. `exit`, copy the command from above            |
| `short-name resolution enforced` (Podman)                      | Use the full image name: `docker.io/hashicorp/terraform:1.17.2`                                           |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
