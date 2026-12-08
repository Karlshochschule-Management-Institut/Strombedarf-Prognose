# Tag 12 · Mitmachtutorium: Lockfile, .env und Terraform

08:00–12:15 · Ordner `taxi/` · [Alle Aufgaben](../../TASKS-DE.md) ·
[English](../EN/MITMACHTUTORIUM.md)

Git läuft im Terminal von VS Code, Python, DVC und Terraform laufen in
Containern. MLflow (`mlflow/`) und MinIO (`minio/`) müssen laufen. Gleich zu
Beginn zwei Images laden, das läuft während des Rückblicks:

```bash
docker pull ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim
docker pull hashicorp/terraform:1.17.2
```

**Abweichungen vom Kurs:**

- Statt `lab9/taxi` der Ordner `taxi/` in diesem Repo, statt `lab12/taxi-neu`
  der Ordner [`../vorlagen/`](../vorlagen/). Alle Befehle laufen im
  **Wurzelordner** `mlops-shango/`, der Container arbeitet mit
  `-w /work/taxi`, denn DVC braucht den Ordner `.git` im Mount.
- `main` ist seit Tag 11 geschützt. Committen Sie auf einen eigenen Branch:
  `git switch main`, `git pull`, `git switch -c ab/tag12` (statt `ab` Ihr
  Kürzel). Diesen Branch nicht mergen: `taxi/` ändert heute jede Person
  gleich, in `main` kommt er nur einmal, über einen Pull Request einer Person.
- Podman: `docker.io/hashicorp/terraform:1.17.2` mit vollem Namen, unter
  SELinux an jeden `--mount` noch `,relabel=private`.

## A1 · Ein Lockfile mit uv

In [`../requirements.txt`](../requirements.txt) und
[`../Dockerfile-dvc`](../Dockerfile-dvc):

```bash
git status
git mv taxi/requirements.txt taxi/requirements.in
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/taxi ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-11-21
```

Erwartet: `Resolved 53 packages`, danach das Lockfile. `--exclude-newer`
nimmt nur Versionen, die es am 21.11.2026 schon gab, so bekommen alle dasselbe
Lockfile. In `taxi/requirements.txt` hat jedes Paket eine feste Version, auch
`numpy==2.5.5`, und `# via` sagt, wer es braucht. Dann den Inhalt von
[`../vorlagen/Dockerfile-dvc`](../vorlagen/Dockerfile-dvc) nach
`taxi/Dockerfile-dvc` kopieren, speichern:

```bash
docker build -f taxi/Dockerfile-dvc -t taxi-dvc:3 taxi
docker run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:3
```

Im Container `dvc repro --force`, dann `exit`. Zurück im Terminal von VS Code:

```bash
git add taxi/requirements.in taxi/requirements.txt taxi/Dockerfile-dvc
git commit -m "Lockfile mit uv"
```

- [ ] `taxi/requirements.txt` hat jede Zeile mit `==`, 53 Pakete
- [ ] `dvc repro --force` ergibt `30 Bäume, Tiefe 20: RMSE 5.0528 Minuten`
      (beim Januar 5,0735), wie vorher

## A2 · Zugangsdaten in die .env

In [`../.gitignore`](../.gitignore):

```bash
cp taxi/vorlagen/env-vorlage.txt taxi/.env.example
cp taxi/.env.example taxi/.env
```

`taxi/.env` in VS Code öffnen und eintragen, ohne Leerzeichen um das
Gleichheitszeichen und ohne Anführungszeichen:

```text
AWS_ACCESS_KEY_ID=kurs
AWS_SECRET_ACCESS_KEY=kurs-minio-2026
MINIO_USER=kurs
MINIO_PASSWORD=kurs-minio-2026
MLFLOW_TRACKING_URI=http://host.docker.internal:5050
```

In `taxi/.gitignore` eine Zeile `.env` ergänzen, beides speichern. Dann:

```bash
git status --short
rm taxi/.dvc/config.local
git add taxi/.gitignore taxi/.env.example
git commit -m ".env statt config.local"
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file taxi/.env --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:3
```

Im Container `dvc status --cloud`, `python -m fahrtdauer.protokoll`, `exit`.

- [ ] `git status --short` zeigt `taxi/.gitignore` und `taxi/.env.example`,
      aber nicht `taxi/.env`
- [ ] `Cache and remote 'minio' are in sync.`
- [ ] `Lauf protokolliert: Commit …, Daten 8d7c4dbf, RMSE 5.0528` (beim
      Januar `Daten 33f3af00, RMSE 5.0735`)

## A3 · Ein Bucket mit Terraform

In [`../vorlagen/infra/`](../vorlagen/infra/):

```bash
mkdir taxi/infra
cp taxi/vorlagen/infra/main.tf taxi/infra/
cp taxi/vorlagen/infra/gitignore.txt taxi/infra/.gitignore
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file taxi/.env --mount "type=bind,src=.,target=/work" -w /work/taxi/infra --entrypoint sh hashicorp/terraform:1.17.2
```

Im Terraform-Container (die Eingabezeile endet auf `/work/taxi/infra #`):
`terraform init`, `terraform plan`, `terraform apply` (bei `Enter a value:`
`yes` tippen), noch einmal `terraform plan`, `exit`. Dann:

```bash
git add taxi/infra
git status
git commit -m "Bucket mit Terraform"
```

- [ ] `Plan: 1 to add, 0 to change, 0 to destroy.`, dann
      `Apply complete! Resources: 1 added, 0 changed, 0 destroyed.`
- [ ] Der zweite `plan` meldet
      `No changes. Your infrastructure matches the configuration.`
- [ ] In der Konsole von MinIO (localhost:9001) steht der Bucket `taxi-daten`
- [ ] Unter `Changes to be committed` nur `taxi/infra/.gitignore`,
      `taxi/infra/.terraform.lock.hcl` und `taxi/infra/main.tf`, kein
      `terraform.tfstate`, kein `.terraform/`; der Commit meldet
      `3 files changed`

A3.4, wer fertig ist: das Remote in [`../.dvc/config`](../.dvc/config) auf den
neuen Bucket umstellen. Im Container `taxi-dvc:3` mit `--env-file taxi/.env`
wie in A2: `dvc remote modify minio url s3://taxi-daten/taxi`, `dvc push`,
`exit` (erwartet: `3 files pushed`). Dann `git add taxi/.dvc/config` und
`git commit -m "DVC-Remote auf taxi-daten"`.

**Nur Linux, zum Schluss:** uv, DVC und Terraform haben im Container als root
gearbeitet. Im Terminal von VS Code (nicht im Container):
`sudo chown -R $USER ~/Kurs`. Nach der Selbstlernzeit noch einmal.

## Die wichtigsten Befehle

| Befehl                                               | Was er macht                                                      |
| ---------------------------------------------------- | ----------------------------------------------------------------- |
| `uv pip compile requirements.in -o requirements.txt` | Lockfile aus der kurzen Liste erzeugen                            |
| `… --exclude-newer 2026-11-21`                       | Nur Versionen, die es an diesem Tag schon gab                     |
| `… --upgrade-package numpy`                          | Ein indirektes Paket anheben; direkte Pakete in `requirements.in` |
| `docker run --env-file taxi/.env …`                  | Jede Zeile der `.env` wird eine Variable im Container             |
| `terraform init`                                     | Provider laden, `.terraform.lock.hcl` schreiben                   |
| `terraform plan`                                     | Zeigen, was sich ändern würde                                     |
| `terraform apply`                                    | Plan umsetzen, nach `yes`                                         |
| `terraform import <ressource> <name>`                | Bestehende Ressource in den Zustand aufnehmen                     |
| `dvc remote modify minio url …`                      | Adresse des Remotes ändern                                        |

## Wenn es hakt

| Meldung                                                        | Lösung                                                                                                     |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `File not found: requirements.in`                              | `git mv` fehlt, oder der Container lief ohne `-w /work/taxi`                                               |
| `Unable to locate credentials`                                 | Die Shell lief ohne `--env-file taxi/.env`, oder in der `.env` fehlen Werte                                |
| `variable '…' contains whitespaces`                            | Leerzeichen um das Gleichheitszeichen in der `.env`. So: `AWS_ACCESS_KEY_ID=kurs`                          |
| `.env` erscheint bei `git status`                              | Die Zeile `.env` in `taxi/.gitignore` fehlt oder ist nicht gespeichert                                     |
| `.env` wurde schon committet                                   | `git rm --cached taxi/.env`, committen, Zugangsdaten wechseln. In der Geschichte steht sie weiter          |
| `Apply cancelled.`                                             | Bei `Enter a value:` muss `yes` stehen, nicht `y`                                                          |
| `bucket already exists!`                                       | Terraform kennt ihn nur nicht: `terraform import minio_s3_bucket.taxi taxi-daten`, dann `terraform plan`   |
| `The request signature we calculated does not match`           | `MINIO_PASSWORD` in der `.env` ist falsch                                                                  |
| `The Access Key Id you provided does not exist in our records` | `MINIO_USER` oder `AWS_ACCESS_KEY_ID` ist falsch, richtig ist `kurs`                                       |
| `Unable to acquire lock`                                       | Vor allem unter Windows: im Container `dvc config --local core.hardlink_lock true` (ohne Zugangsdaten, ok) |
| `Access Denied.` bei Terraform                                 | `MINIO_USER` und `MINIO_PASSWORD` sind leer, oder die Shell lief ohne `--env-file taxi/.env`               |
| `connection refused` bei Terraform                             | MinIO läuft nicht: `docker compose -f minio/compose.yaml up -d`                                            |
| `Failed to resolve 'host.docker.internal'` oder `no such host` | Im `docker run` fehlt `--add-host=host.docker.internal:host-gateway`. `exit`, Befehl von oben kopieren     |
| `short-name resolution enforced` (Podman)                      | Image mit vollem Namen: `docker.io/hashicorp/terraform:1.17.2`                                             |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
