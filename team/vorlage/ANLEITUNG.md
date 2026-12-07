# Team-Repository auf GitHub: geschützt und strukturiert (Gruppenarbeit Tag 11)

Ihr Team bekommt ein eigenes Repository in der Organisation
Karlshochschule-Management-Institut: `team-strombedarf-<gruppe>` (zwei
Strom-Teams, etwa `team-strombedarf-2`), `team-github-triage` oder
`team-predictive-maintenance`. Es ist noch leer, alle im Team haben darin die
Rolle Admin. Der Stand von Tag 10 liegt im Ordner `lab4/team` bei einer Person.
Diese Person nennen wir unten **A**, die anderen **B**, **C** und **D**, in
alphabetischer Reihenfolge der Vornamen.

Zeitplan: 13:00 Repository auf GitHub, 13:15 Branch-Schutz, 13:25 gemeinsam
entscheiden, 13:35 Pull Requests mit Review. Was bis 14:30 nicht gemergt ist,
bis 23:59. Ein Plenum gibt es nicht. Wer früher fertig ist: Zusatz unten.

**Allein im Team** (GitHub Issue Triage): Sie sind A, B, C und D. Die Pull
Requests machen Sie nacheinander. Das Review mit Approve macht die Kursleitung:
rechts unter Reviewers die Kursleitung eintragen und im Chat Bescheid geben. Den
eigenen Pull Request kann man auf GitHub nicht selbst freigeben.

Ab heute läuft Git im Terminal von VS Code, mit Ihrem eigenen Namen. Python und
DVC bleiben im Container. Docker brauchen Sie für die Gruppenarbeit nicht. Die
Rolle Reviewer der Woche achtet darauf, dass jedes Review mindestens einen
Kommentar an einer Zeile hat.

Fehlt A heute: sofort im Chat melden. Die Kursleitung lädt die Beispiellösung
von Tag 10 für Ihr Projekt als Startstand hoch, alle klonen, und alle rücken
einen Buchstaben auf: B wird A, C wird B, D wird C.

## 1. Das Repository auf GitHub (15 Minuten)

**A** teilt den Bildschirm. Terminal von VS Code im Ordner `lab4/team` (rechte
Maustaste auf den Ordner, Open in Integrated Terminal). Zuerst nachsehen, ob
alles committet ist und kein Schlüssel in der Geschichte steht:

```
git status
```

Zeigt `git status` geänderte Dateien, meist `DATENREGELN.md` vom Freitag:

Steht in `DATENREGELN.md` das Passwort `kurs-minio-2026`? Dann vorher durch
`<passwort>` ersetzen, sonst landet es in der Geschichte.

```
git add DATENREGELN.md
git commit -m "Datenregeln vom Freitag"
```

Das ist Ihr erster Commit mit eigenem Namen. Stehen dort `params.yaml` oder
`dvc.lock`, holen Sie die Kursleitung.

Dann einheitliche Zeilenenden für Mac, Linux und Windows. In VS Code im Ordner
`lab4/team` eine neue Datei `.gitattributes` mit dieser einen Zeile anlegen und
speichern:

```
* text=auto eol=lf
```

```
git add .gitattributes
git commit -m "Zeilenenden einheitlich"
git status
```

Dann immer:

```
git add --renormalize .
git status
```

Stehen dort Dateien (nur möglich, wenn Dateien mit Windows-Zeilenenden committet
wurden): `git commit -m "Zeilenenden normalisiert"`. Sind pipeline.py,
params.yaml oder dvc.yaml dabei, holen Sie die Kursleitung, dann passt dvc.lock
nicht mehr. Warum das Ganze: DVC berechnet die Prüfsumme von pipeline.py über
die Bytes. Mit Windows-Zeilenenden sähe DVC bei anderen eine geänderte Datei.

Jetzt prüfen, dass kein Schlüssel in der Geschichte steht, auch nicht in
DATENREGELN.md:

```
git log --all --oneline -S kurs-minio-2026
```

Erwartet: keine Ausgabe. Steht dort ein Commit, nicht pushen und die Kursleitung
holen. Dann nach GitHub, statt `<projekt>` den Namen Ihres Repositorys:

```
git log --format="%h  %an  %s"
git remote add origin https://github.com/Karlshochschule-Management-Institut/team-<projekt>.git
git push -u origin main
```

Im Log steht bei den alten Commits `MLOps-Kurs`, das war Git im Container. Bei
den neuen steht Ihr Name. Nach dem Push zeigt GitHub die Dateien. Prüfen Sie im
Browser im Ordner `.dvc`: Dort liegen `config` und `.gitignore`, aber keine
`config.local`.

**B, C und D** klonen, jede Person auf dem eigenen Rechner, im Terminal von VS
Code im Ordner `Kurs`:

```
git clone https://github.com/Karlshochschule-Management-Institut/team-<projekt>.git
```

Die Daten kommen nicht mit. `dvc pull` geht erst mit einem gemeinsamen Speicher.
Den bereiten wir ab Tag 12 mit Terraform vor, bis dahin liegen die Daten bei A.
Heute arbeiten B, C und D nur an Dateien, die in Git liegen.

## 2. Branch-Schutz (10 Minuten)

**B** auf GitHub im Repository: Settings, links Rules, Rulesets, New ruleset,
New branch ruleset.

| Feld                                  | Eintrag                                                                                                                                               |
| ------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Ruleset Name                          | `main schützen`                                                                                                                                       |
| Enforcement status                    | Active                                                                                                                                                |
| Target branches                       | Add target, Include default branch                                                                                                                    |
| Restrict deletions                    | an (ist schon an)                                                                                                                                     |
| Block force pushes                    | an (ist schon an)                                                                                                                                     |
| Require a pull request before merging | an, dazu Required approvals 1, Dismiss stale pull request approvals when new commits are pushed an, Require conversation resolution before merging an |

Unten Create. Dann Settings, General, Abschnitt Pull Requests: nur Allow squash
merging anlassen, Allow merge commits und Allow rebase merging aus. Weiter unten
Automatically delete head branches an. Das darf Ihr ADR später ändern.

## 3. Gemeinsam entscheiden (10 Minuten)

Öffnen Sie `lab11/team/vorlagen/adr-0002-branching-strategie.md`. Besprechen Sie
die sechs Fragen unter Entscheidung und halten Sie die Antworten in Stichpunkten
fest. B schreibt sie gleich ins ADR.

## 4. Pull Requests mit Review (30 Minuten)

Jede Person macht einen Pull Request. Reviews gehen reihum: Den Pull Request von
A reviewt B, den von B reviewt C, den von C reviewt D, den von D reviewt A. Bei
drei Personen reviewt A den von C. Bei zwei Personen reviewen sich A und B
gegenseitig, A übernimmt zusätzlich die README und das Release, B zusätzlich
ADR-0003.

| Wer | Branch              | Was                                                                                                                                                                                   | Aufnehmen mit            |
| --- | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| A   | `kürzel/pr-vorlage` | Ordner `.github` anlegen, darin `pull_request_template.md` aus `lab11/team/vorlagen`, an Ihr Projekt anpassen (Kennzahl, Befehle)                                                     | `git add .github`        |
| B   | `kürzel/adr-0002`   | Ordner `docs/adr`, darin `0002-branching-strategie.md` aus der Vorlage, ausgefüllt mit den Antworten aus Schritt 3                                                                    | `git add docs`           |
| C   | `kürzel/readme`     | In `README.md` die zwei Abschnitte aus `lab11/team/vorlagen/readme-abschnitt.md`, angepasst. Dazu Ihr ADR-0001 von Tag 3 (aus Ihrer Abgabe vom 25.11.) als `docs/adr/0001-<thema>.md` | `git add README.md docs` |
| D   | `kürzel/adr-0003`   | `docs/adr/0003-ein-repository.md` aus der Vorlage. Bei drei Personen schreibt das, wer zuerst fertig ist                                                                              | `git add docs`           |

So geht es für jede Person, im Terminal von VS Code in Ihrem Klon (A in
`lab4/team`). Statt `ab` Ihr Kürzel, statt `.github` Ihre Dateien aus der
Tabelle:

```
git switch main
git pull
git switch -c ab/pr-vorlage
```

Dateien in VS Code anlegen und speichern, dann:

```
git add .github
git commit -m "Vorlage für Pull Requests"
git push -u origin ab/pr-vorlage
```

Den Link aus der Ausgabe öffnen, Pull Request anlegen, rechts unter Reviewers
Ihre Person eintragen. Die reviewt unter Files changed, schreibt mindestens
einen Kommentar an eine Zeile und schickt das Review mit Comment, Approve oder
Request changes ab. Nach dem Approve: Squash and merge, Confirm squash and
merge.

Tipp: A mergt am besten zuerst. Dann haben alle späteren Pull Requests schon die
Vorlage.

## Zusatz, wenn Zeit bleibt: Das erste Release (5 Minuten)

**C** (bei zwei Personen A) auf GitHub: rechts Releases, Create a new release.
Bei Choose a tag `v0.6.0` eintippen, dann Create new tag. Target: main. Generate
release notes, dann Publish release. Die Versionsnummer passt zu `__version__`
in pipeline.py.

## 6. Abgabe

Eine Person pro Team lädt unter Aufgaben hoch:
`docs/adr/0002-branching-strategie.md`, einen Screenshot der Seite Rulesets und
den Link zum Repository als Kommentar. Die Kursleitung hat Zugriff auf das
Repository und sieht die Pull Requests dort.

## Wenn es hakt

| Meldung                                                                        | Lösung                                                                                                                                                                                                                                                                       |
| ------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `remote: Repository not found`                                                 | Die Einladung in die Organisation ist noch nicht angenommen (github.com/orgs/Karlshochschule-Management-Institut/invitation), oder Sie sind mit einem anderen GitHub-Konto angemeldet                                                                                        |
| `GH013: Repository rule violations found`                                      | Der Branch-Schutz wirkt. Erst einen Branch anlegen, dann `git push -u origin <branch>`                                                                                                                                                                                       |
| `GH007: Your push would publish a private email address`                       | Am einfachsten: auf GitHub unter Settings, Emails „Block command line pushes that expose my email“ ausschalten und noch einmal pushen. Wer seine Adresse nicht zeigen will: noreply-Adresse eintragen und die Kursleitung holen, dann schreiben Sie gemeinsam die Commits um |
| `error: remote origin already exists`                                          | Das Remote ist schon eingetragen. `git remote -v` zeigt die Adresse, mit `git remote set-url origin <adresse>` ändern                                                                                                                                                        |
| `src refspec main does not match any`                                          | Der Branch heißt anders. `git branch -M main`, dann noch einmal pushen                                                                                                                                                                                                       |
| `rejected ... (fetch first)` bei `git push`                                    | Auf GitHub gibt es neuere Commits auf diesem Branch, etwa durch Commit suggestion. Erst `git pull`, dann `git push`                                                                                                                                                          |
| `git status` zeigt viele geänderte Dateien, `old mode 100644, new mode 100755` | Unter Windows möglich: `git config core.fileMode false`                                                                                                                                                                                                                      |
| `LF will be replaced by CRLF`                                                  | Unter Windows harmlos, weitermachen                                                                                                                                                                                                                                          |
| `detected dubious ownership in repository`                                     | Den Befehl `git config --global --add safe.directory …` aus der Meldung ausführen                                                                                                                                                                                            |
| Linux: `detected dubious ownership` oder `Permission denied` in `lab4/team`    | Ein Container hat dort Dateien als root oder als anderer Benutzer angelegt, `safe.directory` reicht hier nicht. Einmal `sudo chown -R $USER ~/Kurs`, dann noch einmal                                                                                                        |
| Im Log steht wieder `MLOps-Kurs`                                               | Der Commit lief im Container. Git ab heute im Terminal von VS Code                                                                                                                                                                                                           |
| Merging is blocked                                                             | Es fehlt das Approve, oder ein Kommentar ist noch offen: Resolve conversation                                                                                                                                                                                                |
| `This branch has conflicts that must be resolved`                              | `git switch <ihr-branch>`, `git fetch`, `git merge origin/main`, Konflikt in VS Code lösen, `git add <datei>`, `git commit --no-edit`, `git push`                                                                                                                            |
