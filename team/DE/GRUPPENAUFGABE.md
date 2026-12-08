# Tag 12 · Gruppenaufgabe: das Team-Repository reproduzierbar machen

13:00–14:30 · Ordner `team/` · [Alle Aufgaben](../../TASKS-DE.md) ·
[English](../EN/GRUPPENAUFGABE.md)

Nach [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md), über Pull Requests mit
Review wie an Tag 11. **A** ist die Person, bei der MinIO und MLflow laufen.
Statt `ab` Ihr Kürzel. Kein Plenum.

**Abweichungen vom Kurs:**

- Statt `lab4/team` der Ordner `team/` in diesem Repo, statt `lab12/team` der
  Ordner [`vorlage/`](../vorlage/). Alle Befehle im **Wurzelordner**
  `mlops-shango/`, der Container mit `-w /work/team`.
- A4.2: Die Zeile `.env` kommt in die `.gitignore` im Wurzelordner, sie gilt
  dann für `taxi/` und `team/`. Den Abschnitt „Ab Tag 10 mit Remote und
  MLflow“ gibt es in `team/README.md` nicht, dort steht kein Passwort; nur der
  neue Abschnitt ist zu tun.
- A4.5: `team/.dvc/config` liegt nicht in Git. Statt `dvc remote modify`
  darum `dvc remote add -d minio s3://team-strombedarf/daten` und
  `dvc remote modify minio endpointurl http://host.docker.internal:9000`.
- Podman ohne root: `--userns=keep-id` nach `podman run` bei `team-dev:0.5`,
  das Image arbeitet als Benutzer `kurs`.

## A4 · Drei Pull Requests

Zuerst alle: `git switch main`, `git pull`.

| Zeit   | Aufgabe                                                     | Wo                                                                           |
| ------ | ----------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 13:05  | A4.1 B: Lockfile mit uv, Branch `ab/lockfile`               | [`requirements.txt`](../requirements.txt)                                    |
| 13:05  | A4.2 C: `team/.env.example`, `.env` in `.gitignore`, README | [`env-vorlage.txt`](../vorlage/env-vorlage.txt), [`README.md`](../README.md) |
| 13:05  | A4.3 A: Bucket `team-strombedarf` mit Terraform             | [`main.tf`](../vorlage/main.tf)                                              |
| 13:45  | A4.4: Reviews reihum, Squash and merge                      | GitHub                                                                       |
| Zusatz | A4.5 A: `team-dev:0.5` bauen, Remote umstellen, nachrechnen | [`Dockerfile`](../Dockerfile)                                                |

A4.1 (B):

```bash
git switch -c ab/lockfile
git mv team/requirements.txt team/requirements.in
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/team ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-11-21
git add team/requirements.in team/requirements.txt
git commit -m "Lockfile mit uv"
git push -u origin ab/lockfile
```

Erwartet: `Resolved 210 packages`, darunter `numpy==2.5.5` und `dvc==3.67.1`.
Beides in die Beschreibung.

A4.2 (C): `git switch -c ab/env`,
`cp team/vorlage/env-vorlage.txt team/.env.example`, in
[`.gitignore`](../../.gitignore) im Wurzelordner die Zeile `.env`. In
`team/README.md` an der markierten Stelle am Ende von „Reproduzieren“:

````markdown
Ab Tag 12 mit Lockfile und .env (Image `team-dev:0.5`). Vorher `.env.example`
nach `.env` kopieren und die Werte eintragen. Die `.env` kommt nie in Git. Im
Wurzelordner des Repos:

```
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file
team/.env --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.5 bash
```
````

Dann `git add team/.env.example .gitignore team/README.md`,
`git commit -m ".env für Zugangsdaten"`, `git push -u origin ab/env`.

A4.3 (A):

```bash
git switch -c ab/terraform
mkdir team/infra
cp team/vorlage/main.tf team/infra/
cp team/vorlage/infra-gitignore.txt team/infra/.gitignore
cp team/vorlage/env-vorlage.txt team/.env
```

In `team/infra/main.tf` `team-PROJEKT` durch `team-strombedarf` ersetzen, die
Kommentare darüber löschen. In `team/.env` die Werte von heute Vormittag und
bei `AUTOR` Ihr Kürzel. Dann:

```bash
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file team/.env --mount "type=bind,src=.,target=/work" -w /work/team/infra --entrypoint sh hashicorp/terraform:1.17.2
```

Dort `terraform init`, `plan`, `apply` (mit `yes`), noch einmal `plan`,
`exit`. Dann `git add team/infra`, `git status`,
`git commit -m "Bucket mit Terraform"`, `git push -u origin ab/terraform`.
**Nur `git add team/infra`, nie `git add .`:** Bis A4.2 gemergt ist, zeigt
`git status` die `team/.env` als neue Datei.

A4.4: Den Pull Request von A reviewt B, den von B reviewt C, den von C reviewt
A. Achten Sie auf: kein Schlüssel, kein `terraform.tfstate`, kein
`.terraform/`, keine `.env`, im Lockfile jede Zeile mit `==`.

A4.5 (Zusatz, A): nach dem Merge von A4.1 `git switch main`, `git pull`,
`docker build -t team-dev:0.5 team`. Sind alle drei gemergt:

```bash
git pull
rm team/.dvc/config.local
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file team/.env --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.5 bash
```

Im Container `dvc remote add -d minio s3://team-strombedarf/daten`,
`dvc remote modify minio endpointurl http://host.docker.internal:9000`,
`dvc repro --force` (dieselbe Kennzahl wie vorher), `dvc push`, `exit`.
`team/.dvc/config` (und vielleicht `team/dvc.lock`) als kleiner Pull Request.

Allein im Team: alle drei nacheinander (erst A4.2, dann A4.1, dann A4.3), das
Approve gibt die Kursleitung. Bei zwei Personen macht B A4.1 und A4.2.

## Abgabe

Eine Person pro Team bis 23:59, in ihrer Selbstlernaufgabe unter *Aufgaben*.

- [ ] Links zu den drei Pull Requests
- [ ] Screenshot der Konsole von MinIO mit dem Bucket `team-strombedarf` (mit
      dem Ordner `daten`, falls A4.5 geklappt hat)
- [ ] Zahl der Pakete im Lockfile

Vorher prüfen:

- [ ] `team/requirements.txt` hat jede Zeile mit `==`, 210 Pakete
- [ ] `team/.env.example` ist in Git, `team/.env` nicht
- [ ] In `team/infra` liegen in Git nur `.gitignore`, `.terraform.lock.hcl` und
      `main.tf`
- [ ] Der zweite `terraform plan` meldete `No changes`, die Ausgabe steht in
      der Beschreibung von A4.3
- [ ] Was bis 14:30 nicht gemergt war, ist bis 23:59 gemergt

## Wenn es hakt

| Meldung                                                  | Lösung                                                                                                    |
| -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `cp: … No such file or directory`                        | Das Terminal steht nicht im Wurzelordner `mlops-shango`                                                   |
| `.env` steht im Pull Request                             | Sofort `git rm --cached team/.env`, committen, pushen. Echte Schlüssel müssten jetzt gewechselt werden    |
| `variable '…' contains whitespaces`                      | Leerzeichen um das Gleichheitszeichen in der `.env`                                                       |
| `Unable to locate credentials`                           | Die Shell lief ohne `--env-file team/.env`, oder in der `.env` fehlen Werte                               |
| `bucket already exists!`                                 | `terraform import minio_s3_bucket.daten team-strombedarf`, dann `terraform plan`                          |
| `Access Denied.` oder `signature … does not match`       | `MINIO_USER` oder `MINIO_PASSWORD` in `team/.env` fehlen oder sind falsch                                 |
| `terraform.tfstate` steht bei `git status`               | `team/infra/.gitignore` fehlt: aus der Vorlage kopieren                                                   |
| `This branch has conflicts` bei `.gitignore` oder README | `git fetch`, `git merge origin/main`, beide Teile behalten, `git add`, `git commit --no-edit`, `git push` |
| `Permission denied` beim Speichern (Linux)               | Ein Container hat als root geschrieben: `sudo chown -R $USER ~/Kurs`                                      |

Mehr: [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md), Abschnitt *Wenn es
hakt*.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
