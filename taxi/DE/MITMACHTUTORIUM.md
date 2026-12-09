# Tag 13 · Mitmachtutorium: CI mit GitHub Actions

08:00–12:15 · Ordner `taxi/` · [Alle Aufgaben](../../TASKS-DE.md) ·
[English](../EN/MITMACHTUTORIUM.md)

Bei jedem Pull Request prüft GitHub Actions den Code: zuerst der Linter, dann
die Tests, dann der Docker-Build. Git läuft im Terminal von VS Code, Docker
muss laufen. MLflow und MinIO brauchen Sie heute nicht.

**Abweichungen vom Kurs:**

- Statt `lab9/taxi` der Ordner `taxi/` in diesem Repo, statt `lab13/taxi-neu`
  der Ordner [`../vorlagen/`](../vorlagen/). Alle Befehle laufen im
  **Wurzelordner** `mlops-shango/`.
- Kein eigenes Repository `taxi-<kürzel>`: `mlops-shango` liegt schon auf
  GitHub. Ein Workflow muss im Wurzelordner unter `.github/workflows/` liegen,
  darum heißt er `.github/workflows/taxi.yml` und arbeitet mit
  `working-directory: taxi`. Die Jobs heißen `taxi-lint`, `taxi-test` und
  `taxi-build`, denn `lint` gibt es schon im Workflow `checks`.
- Jede Person arbeitet auf eigenen Branches (statt `ab` Ihr Kürzel) und öffnet
  Pull Requests, um die Prüfungen zu sehen. In `main` kommt jede Stufe nur
  einmal, über den Pull Request einer Person (Absprache im Team). Die anderen
  schließen ihren Pull Request danach, ohne Merge.
- `taxi-test` startet nur die sieben Tests aus Tag 13. Die älteren Tests in
  `taxi/tests/` laufen im Workflow `checks` (Job `tests`) und sind auf `main`
  rot, siehe [`TODO.md`](../../TODO.md).
- ruff prüft hier mit `ruff.toml` aus dem Wurzelordner. Die zwei Befunde in
  `freigabe.py` und `protokoll.py` aus dem Kurs gibt es damit nicht,
  `taxi-lint` ist gleich grün.
- Ersatz-Repository `taxi-start.bundle` entfällt: `git switch main`,
  `git pull` holt den Stand.
- Podman: unter SELinux an jeden `--mount` noch `,relabel=private`. Ohne root
  entfällt das `sudo chown` am Ende.

## A1 · Der erste Workflow

A1.1: Stehen Zugangsdaten in der Geschichte? Das Übungspasswort
`kurs-minio-2026` steht hier absichtlich in den Texten von Tag 12, darum
prüfen Sie die Dateien:

```bash
git switch main
git pull
git status
git log --all --oneline -- taxi/.env team/.env .env taxi/.dvc/config.local
```

Erwartet: `nothing to commit, working tree clean`, der zweite Befehl gibt
nichts aus. Steht dort ein Commit, nicht pushen und die Kursleitung holen.

A1.2: Der Workflow, Stufe 1, auf einem eigenen Branch. Vorlage:
[`../vorlagen/ci-1.yml`](../vorlagen/ci-1.yml).

```bash
git switch -c ab/ci-linter
cp taxi/vorlagen/ci-1.yml .github/workflows/taxi.yml
git add .github/workflows/taxi.yml
git commit -m "CI: Linter"
git push -u origin ab/ci-linter
```

Im Terminal steht ein Link mit `pull/new/ab/ci-linter`: öffnen, Create pull
request. Unten im Pull Request erscheint `taxi / taxi-lint (pull_request)`,
erst gelb, nach etwa einer halben Minute grün. Unter Details das Protokoll,
beim letzten Schritt `All checks passed!`. Wenn grün: Merge (eine Person),
dann alle:

```bash
git switch main
git pull
```

- [ ] `taxi-lint` grün, im Protokoll `All checks passed!`

## A2 · Tests im Workflow

A2.1: Die Tests aus [`../vorlagen/tests/`](../vorlagen/tests/) kopieren und
lokal laufen lassen:

```bash
git switch -c ab/erste-tests
cp taxi/vorlagen/tests/test_merkmale.py taxi/vorlagen/tests/test_daten.py taxi/tests/
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:3 sh -c "pip install --root-user-action=ignore -q pytest==9.2.0 && python -m pytest -v tests/test_merkmale.py tests/test_daten.py"
```

Erwartet: `7 passed`. Die Tests bauen sich erfundene Fahrten, sie brauchen
keine Daten aus dem Netz. In den kopierten Dateien die erste Zeile
(`# AUFGABE A2.1 …`) löschen.

A2.2: Workflow Stufe 2 ([`../vorlagen/ci-2.yml`](../vorlagen/ci-2.yml)):

```bash
cp taxi/vorlagen/ci-2.yml .github/workflows/taxi.yml
git add taxi/tests .github/workflows/taxi.yml
git commit -m "Tests für Merkmale und Bereinigen"
git push -u origin ab/erste-tests
```

Pull Request öffnen. Jetzt laufen `taxi-lint` und `taxi-test`, im Protokoll
von `taxi-test` steht `7 passed`.

A2.3: Spielen Sie Tom. Er findet, die Orte als Zahl seien sauberer. In
[`../fahrtdauer/merkmale.py`](../fahrtdauer/merkmale.py) die beiden Zeilen mit
`astype(str)` löschen, speichern:

```bash
git commit -am "Orte als Zahl"
git push
```

Erwartet: `taxi-test` rot, im Protokoll
`FAILED tests/test_merkmale.py::test_orte_sind_text` und `assert 74 == '74'`.
Toms Änderung zurücknehmen:

```bash
git revert --no-edit HEAD
git push
```

Wieder grün: Merge (eine Person), dann alle `git switch main`, `git pull`.

- [ ] lokal `7 passed`
- [ ] nach „Orte als Zahl“ `taxi-test` rot mit `assert 74 == '74'`, nach
      `git revert` wieder grün

## A3 · Docker-Build und Pflicht-Prüfungen

A3.1: Workflow Stufe 3 ([`../vorlagen/ci-3.yml`](../vorlagen/ci-3.yml)):

```bash
git switch -c ab/ci-build
cp taxi/vorlagen/ci-3.yml .github/workflows/taxi.yml
git commit -am "CI: Docker-Build"
git push -u origin ab/ci-build
```

Pull Request öffnen. `taxi-lint` und `taxi-test` laufen gleichzeitig,
`taxi-build` startet erst, wenn beide grün sind (`needs`). Der Build dauert
ein bis zwei Minuten.

A3.2: Ruleset. Nur wer im Repository Admin ist, sieht Settings, die anderen
schauen zu. Settings, Rules, Rulesets, das Ruleset für `main` von Tag 11
öffnen (sonst New branch ruleset, Name `main schützen`, Active, Include
default branch, Restrict deletions und Block force pushes angehakt, Require a
pull request before merging):

- Require status checks to pass anhaken, Add checks, nacheinander
  `taxi-lint`, `taxi-test` und `taxi-build` eintippen und auswählen
- Save changes (oder Create)

Im Pull Request steht bei den drei Prüfungen jetzt Required. Wenn alle grün
sind: Merge (eine Person).

A3.3: Die Gegenprobe, direkt auf `main`:

```bash
git switch main
git pull
git commit --allow-empty -m "Direkt auf main"
git push
git reset --hard origin/main
```

Erwartet beim Push: `GH013: Repository rule violations found` und
`Changes must be made through a pull request`. `git reset` nimmt den leeren
Commit wieder weg.

A3.4: Übung (11:57): In
[`../vorlagen/uebung/ci-mit-fehlern.yml`](../vorlagen/uebung/ci-mit-fehlern.yml)
stecken sechs Fehler. Finden Sie sie, ohne den Workflow laufen zu lassen.

- [ ] `taxi-build` startet erst nach `taxi-lint` und `taxi-test`
- [ ] bei den drei Prüfungen steht Required
- [ ] direkter Push auf `main` endet mit `GH013`

## Wenn es hakt

| Meldung                                    | Was hilft                                                                                       |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------- |
| Im Pull Request erscheint keine Prüfung    | Die Datei liegt nicht unter `.github/workflows/` im Wurzelordner. Pfad und Endung `.yml` prüfen |
| `refusing to allow an OAuth App to create` | Die gespeicherte Anmeldung darf keine Workflows ändern. Den                                     |
| `or update workflow`                       | Eintrag für github.com löschen wie an Tag 11, neu pushen                                        |
| `Invalid workflow file`                    | Einrückung kaputt, die Vorlage noch einmal mit `cp` kopieren                                    |
| `ModuleNotFoundError: No module named`     | Im Workflow steht `pytest` statt `python -m pytest`, oder                                       |
| `'fahrtdauer'`                             | `working-directory: taxi` fehlt. Vorlage neu kopieren                                           |
| `Unable to find image 'taxi-dvc:3'`        | Das Image von Tag 12 fehlt: `docker build -f taxi/Dockerfile-dvc -t taxi-dvc:3 taxi`            |
| `taxi-lint` usw. fehlen bei Add checks     | Sie erscheinen erst, nachdem sie einmal gelaufen sind                                           |
| Merge-Knopf grau, `Required statuses must` | Genau so gewollt, solange eine Prüfung rot ist oder läuft                                       |
| `pass`                                     |                                                                                                 |
| Linux mit Docker: `Permission denied` bei  | Container haben als root geschrieben:                                                           |
| `.pytest_cache` oder `.ruff_cache`         | `sudo chown -R $USER .` im Wurzelordner                                                         |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
