# Team-Repository: Lockfile, .env und Terraform (Gruppenarbeit Tag 12)

Sie bringen heute das, was Sie am Vormittag beim Taxi gemacht haben, in Ihr
Team-Repository, und zwar über Pull Requests mit Review wie an Tag 11. Wie
gestern: **A** ist die Person mit dem Stand in `lab4/team`, bei ihr laufen MinIO
und MLflow. **B** und **C** arbeiten in ihrem Klon, bei vier Personen auch
**D**. Statt `ab` Ihr Kürzel, statt `<projekt>` Ihr Projekt
(`predictive-maintenance`, `strombedarf` oder `github-triage`).

Zeitplan: 13:00 alle auf main, Aufgaben verteilen. 13:05 drei Pull Requests
parallel. 13:45 Reviews und Merge, bis 14:30, der Rest bis 23:59. Ein Plenum
gibt es nicht. Wer früher fertig ist: Zusatz unten.

**Allein im Team** (GitHub Issue Triage): Sie sind A, B und C und arbeiten nur
in `lab4/team`, mit den Pfaden `../../lab12`. Die Pull Requests machen Sie
nacheinander: erst 2 (.env), dann 1 (Lockfile), dann 3 (Bucket), nach jedem
Merge `git switch main` und `git pull`. Das Approve gibt die Kursleitung, tragen
Sie die Kursleitung als Reviewer ein.

Bei zwei Personen macht B die Pull Requests 1 und 2 und A und B reviewen sich
gegenseitig. Bei vier Personen arbeitet D bei Pull Request 3 am geteilten
Bildschirm von A mit und schreibt dessen Beschreibung, denn MinIO und Terraform
laufen bei A.

Zuerst alle, im Terminal von VS Code im eigenen Klon (A in `lab4/team`):

```
git switch main
git pull
```

## Pull Request 1 (B): Lockfile

```
git switch -c ab/lockfile
git mv requirements.txt requirements.in
docker run --rm --mount "type=bind,src=.,target=/work" -w /work ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-11-21
git add requirements.in requirements.txt
git commit -m "Lockfile mit uv"
git push -u origin ab/lockfile
```

Erwartet: `Resolved 210 packages`. In die Beschreibung: wie viele Pakete jetzt
fest sind und welche Versionen numpy und dvc haben.

## Pull Request 2 (C): Vorlage für die .env und README

```
git switch -c ab/env
cp ../lab12/team/vorlagen/env-vorlage.txt .env.example
```

(Liegt Ihr Klon nicht direkt im Ordner Kurs, passen Sie den Pfad zu lab12 an.)
In `.gitignore` eine Zeile `.env` ergänzen. In der `README.md` zwei Änderungen:

1. Im Abschnitt „Ab Tag 10 mit Remote und MLflow“ die beiden Zeilen mit
   `dvc remote modify --local` löschen und unter den Codeblock schreiben: „Die
   Zugangsdaten stehen ab Tag 12 in der `.env`.“ So steht kein Passwort mehr in
   der README.
2. Am Ende des Abschnitts „Reproduzieren“ einen neuen Abschnitt:

````
Ab Tag 12 mit Lockfile und .env (Image `team-dev:0.5`). Vorher `.env.example` nach `.env` kopieren und die Werte eintragen. Die `.env` kommt nie in Git.

```
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file .env
--mount "type=bind,src=.,target=/work" team-dev:0.5 bash
```
````

Dann:

```
git add .env.example .gitignore README.md
git commit -m ".env für Zugangsdaten"
git push -u origin ab/env
```

## Pull Request 3 (A): Bucket mit Terraform

In `lab4/team`:

```
git switch -c ab/terraform
mkdir infra
cp ../../lab12/team/vorlagen/main.tf infra/
cp ../../lab12/team/vorlagen/infra-gitignore.txt infra/.gitignore
cp ../../lab12/team/vorlagen/env-vorlage.txt .env
```

In `infra/main.tf` `team-PROJEKT` durch den Namen Ihres Projekts ersetzen, etwa
`team-strombedarf`. Den Kommentar darüber können Sie löschen. In der `.env` die
Werte von heute Vormittag eintragen und bei `AUTOR` Ihr Kürzel. Dann Terraform
starten:

```
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file .env --mount "type=bind,src=.,target=/work" -w /work/infra --entrypoint sh hashicorp/terraform:1.17.2
```

Dort `terraform init`, `terraform plan`, `terraform apply` (mit `yes`
bestätigen), `terraform plan` (erwartet: `No changes`), `exit`. Dann:

```
git add infra
git status
git commit -m "Bucket mit Terraform"
git push -u origin ab/terraform
```

**Wichtig:** Bis Pull Request 2 gemergt ist, fehlt in `.gitignore` die Zeile
`.env`. Darum zeigt `git status` die `.env` noch als neue Datei. Nehmen Sie nur
`git add infra`, nie `git add .`. Unter „Changes to be committed“ dürfen nur die
drei Dateien in `infra` stehen. In die Beschreibung: die Ausgabe des zweiten
`terraform plan`.

## Reviews und Merge (ab 13:45)

Den Pull Request von A reviewt B (bei vier Personen D), den von B reviewt C, den
von C reviewt A. Achten Sie im Review auf: Steht irgendwo ein Zugangsschlüssel?
Steht `terraform.tfstate`, `.terraform/` oder `.env` im Pull Request? Ist im
Lockfile jede Zeile mit `==`? Nach dem Approve: Squash and merge.

## Zusatz, wenn Zeit bleibt (A): Image bauen, Remote umstellen, nachrechnen

Sobald Pull Request 1 gemergt ist, baut A schon das Image, das dauert ein paar
Minuten. In `lab4/team`:

```
git switch main
git pull
docker build -t team-dev:0.5 .
```

Sind alle drei Pull Requests gemergt, noch einmal `git pull`, dann:

```
rm .dvc/config.local
docker run -it --rm --add-host=host.docker.internal:host-gateway --env-file .env --mount "type=bind,src=.,target=/work" team-dev:0.5 bash
```

Im Container (statt `<projekt>` Ihr Projekt):

```
dvc remote modify minio url s3://team-<projekt>/daten
dvc repro --force
dvc push
exit
```

Erwartet: `dvc repro --force` ergibt dieselbe Kennzahl wie vorher, `dvc push`
lädt die Dateien in den neuen Bucket. Danach `git status` im Terminal von VS
Code: geändert ist `.dvc/config`, vielleicht auch `dvc.lock`. Das geht über
einen kleinen Pull Request (Branch, Commit, Push, Review, Merge). Wird es knapp,
bis 23:59 oder morgen früh.

## Abgabe

Eine Person pro Team lädt unter Aufgaben hoch: die Links zu den Pull Requests,
einen Screenshot der Konsole von MinIO mit dem Bucket `team-<projekt>` (mit dem
Ordner `daten`, falls der Zusatz geklappt hat), und die Zahl der Pakete im
Lockfile.

## Wenn es hakt

| Meldung                                                                                                               | Lösung                                                                                                                                                                            |
| --------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cp: … No such file or directory`                                                                                     | Der Pfad zu lab12 stimmt nicht. lab12 liegt im Ordner Kurs, Ihr Klon auch? Sonst den Pfad anpassen                                                                                |
| `.env` steht im Pull Request                                                                                          | Sofort `git rm --cached .env`, committen, pushen. Im Kurs sind es Übungswerte, bei echten Schlüsseln müssten sie jetzt gewechselt werden                                          |
| `variable '…' contains whitespaces`                                                                                   | In der `.env` stehen Leerzeichen um das Gleichheitszeichen                                                                                                                        |
| `Unable to locate credentials`                                                                                        | Die Shell lief ohne `--env-file .env`, oder in der `.env` fehlen Werte                                                                                                            |
| `Failed to resolve 'host.docker.internal'`, `Could not connect to the endpoint URL` oder bei Terraform `no such host` | Im `docker run` fehlt `--add-host=host.docker.internal:host-gateway`, unter Linux kennt der Container den Namen dann nicht. `exit`, dann den Befehl aus dieser Anleitung kopieren |
| `Unable to acquire lock`                                                                                              | Vor allem unter Windows: im Container `dvc config --local core.hardlink_lock true`. Das stand bisher in der gelöschten `config.local`                                             |
| `bucket already exists!`                                                                                              | Der Bucket ist schon da. `terraform import minio_s3_bucket.daten team-<projekt>`, dann `terraform plan`                                                                           |
| `Access Denied.`, `signature … does not match` oder `The Access Key Id you provided does not exist` bei Terraform     | `MINIO_USER` oder `MINIO_PASSWORD` in der `.env` fehlen oder sind falsch                                                                                                          |
| `Apply cancelled.`                                                                                                    | Bei `Enter a value:` muss `yes` stehen                                                                                                                                            |
| `terraform.tfstate` steht bei `git status`                                                                            | `infra/.gitignore` fehlt. Aus der Vorlage kopieren, dann noch einmal `git status`                                                                                                 |
| `This branch has conflicts` bei der README                                                                            | Zwei Pull Requests haben die README geändert. `git fetch`, `git merge origin/main`, in VS Code beide Teile behalten, `git add README.md`, `git commit --no-edit`, `git push`      |
