# Gruppenarbeit Tag 13: CI für das Team-Repository

> Kurstext. In diesem Repo gelten die Abweichungen aus
> [`../DE/GRUPPENAUFGABE.md`](../DE/GRUPPENAUFGABE.md): Befehle im Wurzelordner,
> Workflow `.github/workflows/team.yml`, Jobs `team-lint`, `team-test`,
> `team-build`.

13:00 bis 14:30, in Ihrem Breakout-Raum. Ziel: Jeder Pull Request in Ihrem
Team-Repository wird automatisch geprüft, mit Linter, Tests und Docker-Build,
und ohne grüne Prüfungen lässt sich nichts mehr mergen.

Rollen wie an Tag 11 und 12: **A** teilt den Bildschirm und richtet den Workflow
ein, **B** und **C** schreiben Tests, **D** stellt das Ruleset um. Bei drei
Personen übernimmt A auch D, bei zwei Personen schreibt A auch Tests.

**Allein im Team** (GitHub Issue Triage): Sie übernehmen A bis D in `lab4/team`
(Pfade `../../lab13`): Schritt 1, dann zwei Tests auf einem Branch
`tests/<kürzel>`, dann Schritt 3. Das Approve gibt die Kursleitung, tragen Sie
die Kursleitung als Reviewer ein.

Alle arbeiten im Terminal von VS Code in Ihrem Klon des Team-Repositorys,
zuerst:

```
git switch main
git pull
```

## 1. Der Workflow (A, 15 Minuten)

```
git switch -c ci/workflow
mkdir .github
mkdir .github/workflows
cp ../../lab13/team/vorlagen/ci.yml .github/workflows/ci.yml
git add .github
git commit -m "CI: Linter, Tests und Docker-Build"
git push -u origin ci/workflow
```

A arbeitet wie an Tag 12 in `lab4/team`, darum `../../lab13`. Wer einen Klon
direkt im Ordner `Kurs` hat (B, C, D), nimmt `../lab13`, wie in Schritt 2.
`.github` gibt es seit Tag 11 mit der Vorlage für Pull Requests. Meldet
`mkdir .github` darum `File exists` (Windows: `already exists` oder
`bereits vorhanden`), einfach weitermachen.

Pull Request öffnen. Erwartet: `lint` grün, `test` rot mit `no tests ran`, weil
es noch keine Tests gibt, `build` läuft dann gar nicht erst. Das ist heute in
Ordnung: B und C liefern die Tests. Den Pull Request reviewt D, bei zwei oder
drei Personen B (den eigenen Pull Request kann A nicht freigeben). Dann mergen,
auch wenn test noch rot ist. Das geht, weil das Ruleset die Prüfungen erst in
Schritt 3 verlangt.

Ist `lint` rot: Die Befunde von ruff stehen im Protokoll. Im Terminal:

```
docker run --rm --mount "type=bind,src=.,target=/work" -w /work ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim uvx ruff@0.17.6 check --fix --extend-exclude "*.ipynb" .
```

Den Rest von Hand, Commit, Push.

## 2. Tests (B und C, 40 Minuten)

Nach dem Merge von Schritt 1: `git switch main`, `git pull`. Dann jede Person
auf einem eigenen Branch:

```
git switch -c tests/<kürzel>
mkdir tests
cp ../lab13/team/vorlagen/test_pipeline.py tests/test_pipeline.py
```

Nur eine Person kopiert die Vorlage, die andere legt eine eigene Datei an, zum
Beispiel `tests/test_vorbereiten.py`. So gibt es keinen Merge-Konflikt. In der
Vorlage stehen zwei fertige Tests für `pruefsumme` und Ideen für `vorbereiten`.
Schreiben Sie zusammen mindestens zwei Tests für `vorbereiten`, jede Person
einen. Regeln: keine Daten aus dem Netz, keine Dateien aus `daten/`, jeder Test
unter einer Sekunde. Bauen Sie sich ein paar erfundene Zeilen, so wie `laden()`
sie zurückgibt.

Lokal prüfen, im Image Ihres Teams von Tag 12. Gebaut hat es gestern höchstens
A, im Zusatz. Wer es nicht hat, baut es einmal im eigenen Klon, das dauert
einige Minuten:

```
docker build -t team-dev:0.5 .
```

Dann:

```
docker run --rm --mount "type=bind,src=.,target=/work" -w /work team-dev:0.5 sh -c "pip install -q pytest==9.2.0 && python -m pytest -v"
```

Dann Commit, Push, Pull Request. Die nächste Person reviewt: Prüft der Test
wirklich etwas, und würde er rot, wenn `vorbereiten` kaputtginge? Ein guter Weg:
im Review kurz eine Zeile in `vorbereiten` ändern und schauen, ob der Test rot
wird.

## 3. Prüfungen zur Pflicht machen (D, 10 Minuten)

Sobald `lint`, `test` und `build` einmal gelaufen sind: auf GitHub im Repository
Settings, Rules, Rulesets, Ihr Ruleset `main schützen` von Tag 11 öffnen.
Require status checks to pass anhaken, Add checks, `lint`, `test` und `build`
auswählen, Save changes. Ab jetzt steht bei den drei Prüfungen im Pull Request
Required.

## Zusatz, wenn Zeit bleibt (ab 14:05)

Auf einem eigenen Branch eine Zeile in `vorbereiten` absichtlich kaputt machen,
pushen, Pull Request: Wird `test` rot und bleibt der Merge-Knopf grau? Danach
den Pull Request schließen, nicht mergen. Ein Plenum gibt es nicht.

**Abgabe** (eine Person pro Team, unter Aufgaben in Teams): Link zum Pull
Request mit den Tests, Screenshot des Rulesets mit den drei Pflicht-Prüfungen.

## Wenn es hakt

| Meldung                                           | Was hilft                                                                                                                                                             |
| ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `test` rot mit `no tests ran`                     | Es gibt noch keinen Ordner `tests` mit Dateien `test_*.py`. Kommt in Schritt 2                                                                                        |
| `ModuleNotFoundError: No module named 'pipeline'` | `pipeline.py` liegt nicht im Hauptordner des Repositorys. Im Workflow die Zeile zu `- run: PYTHONPATH=<ordner> python -m pytest -v` ändern oder die Kursleitung holen |
| `build` rot bei `pip install`                     | `requirements.txt` ist nicht das Lockfile von Tag 12 oder das Dockerfile kopiert eine andere Datei. Im Protokoll nach der ersten Zeile mit ERROR suchen               |
| Test lokal grün, auf GitHub rot                   | Meist liest der Test eine Datei, die nur bei Ihnen liegt, etwa unter `daten/`. Erfundene Daten im Test bauen                                                          |
| `Unable to find image 'team-dev:0.5'`             | Das Image gibt es nur bei A. Im eigenen Klon `docker build -t team-dev:0.5 .`, dann noch einmal                                                                       |
| Zwei Pull Requests ändern dieselbe Testdatei      | Merge-Konflikt wie an Tag 11 lösen, oder Tests in getrennte Dateien legen                                                                                             |
| Merge-Knopf grau                                  | Das Ruleset verlangt ein Approve und grüne Prüfungen. Beides abwarten                                                                                                 |
