# Tag 11 · Selbstlernaufgabe: pre-commit und zwei Reviews

14:30–16:00 · Ordner `taxi/` und `team/` · [Alle Aufgaben](../../TASKS-DE.md)
· [English](../EN/SELBSTLERNAUFGABE.md)

Jede Person einzeln, im Terminal von VS Code, nicht im Container.

**Abweichungen vom Kurs:**

- pre-commit liest `.pre-commit-config.yaml` nur im Wurzelordner des
  Git-Repos. Die Datei kommt darum nach `mlops-shango/`, nicht nach `taxi/`,
  und gilt für `taxi/` und `team/` zusammen.
- `taxi/` ist schon sauber: ruff findet dort nichts, statt
  `Found 6 errors (4 fixed, 2 remaining)` steht `Passed`. Über alle Dateien
  meldet ruff einen Befund in `team/pipeline.py`
  (`F841 Local variable EINSTELLUNGEN is assigned to but never used`). Den
  behebt Thema 2 in A6, nicht A5.
- Die Rohdaten liegen nur bei der Person, die `dvc pull` gemacht hat. Ohne
  `taxi/daten/roh/fahrten.parquet`: Test mit `gross.bin` (unten).

## A5 · pre-commit mit ruff

In [`../vorlagen/pre-commit-config.yaml`](../vorlagen/pre-commit-config.yaml).
Umgebung aktivieren (`source .venv/bin/activate`, Windows
`.venv\Scripts\Activate.ps1`, oder die von Tag 1), dann im Wurzelordner:

```bash
python -m pip install pre-commit==4.7.0
git status
cp taxi/vorlagen/pre-commit-config.yaml .pre-commit-config.yaml
pre-commit install
pre-commit run --files $(git ls-files taxi)
pre-commit run --all-files
git add .pre-commit-config.yaml
git commit -m "pre-commit mit ruff"
python -c "open('gross.bin', 'wb').write(b'0' * 600000)"
git add gross.bin
git commit -m "Große Datei"
git restore --staged gross.bin
rm gross.bin
```

Erwartung: Für `taxi` dreimal `Passed`. `--all-files` meldet
`ruff check ... Failed` mit dem Befund in `team/pipeline.py` (siehe oben),
committen Sie trotzdem: ruff prüft beim Commit nur die geänderten Dateien. Der
zweite Commit wird blockiert: `gross.bin (586 KB) exceeds 500 KB.` Mit den
Rohdaten: `git add -f taxi/daten/roh/fahrten.parquet`,
`git commit -m "Rohdaten in Git"`, Meldung
`taxi/daten/roh/fahrten.parquet (1254 KB) exceeds 500 KB.`, dann
`git restore --staged taxi/daten/roh/fahrten.parquet`.

## A6 · Ein Pull Request und zwei Reviews im Team-Repository

Im Team absprechen, wer welches Thema nimmt. `git switch main`, `git pull`,
`git switch -c ab/thema`. Pull Request bis 15:30.

| Thema                                | Was                                                                                                                                                 | Wo                                                                                               |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| 1. pre-commit für das Team           | Steht nach A5 im Wurzelordner. In `team/README.md` ein Abschnitt „pre-commit einrichten“ mit den Befehlen aus A5                                    | [`../../team/vorlage/pre-commit-config.yaml`](../../team/vorlage/pre-commit-config.yaml)         |
| 2. Befunde von ruff in `pipeline.py` | `ruff check team/pipeline.py`, `--fix`, Rest von Hand bis `All checks passed!`, `__version__` auf `0.6.1`. Danach `dvc repro`, `dvc.lock` committen | [`../../team/pipeline.py`](../../team/pipeline.py)                                               |
| 3. Git-Regeln in `DATENREGELN.md`    | Abschnitt „Git und Pull Requests“: fünf Regeln, drei typische Fehler mit Folge und Gegenmittel                                                      | `team/DATENREGELN.md`                                                                            |
| 4. ADR-0003 oder CODEOWNERS          | ADR-0003, falls nicht fertig. Sonst `.github/CODEOWNERS` mit `* @Karlshochschule-Management-Institut/<team>`                                        | [`../../team/vorlage/adr-0003-ein-repository.md`](../../team/vorlage/adr-0003-ein-repository.md) |

Thema 2: `pipeline.py` ist eine Abhängigkeit in `team/dvc.yaml`. Die Person
mit den Daten holt Ihren Branch, führt im Container `dvc repro` und `dvc push`
aus (gleiche Kennzahlen, in `dvc.lock` ändert sich nur die Prüfsumme von
`pipeline.py`) und committet `dvc.lock`. Geht das heute nicht, morgen früh vor
dem Merge.

Dann zwei Pull Requests von Teammitgliedern reviewen, je mit mindestens einem
Kommentar an einer Zeile, abgeschickt mit Approve oder Request changes. Bei
zwei Personen im Team oder ohne zweiten Pull Request bis 18:00: zusätzlich
einer aus einem anderen Team.

## Abgabe

Jede Person bis 23:59, unter *Aufgaben*.

- [ ] A5: Ausgabe von `pre-commit run` mit allen `Passed`
- [ ] A5: Ausgabe des blockierten Commits
- [ ] A6: Link zu Ihrem Pull Request
- [ ] A6: Links zu den zwei Pull Requests, die Sie reviewt haben
- [ ] KI-Nutzung (wofür, falls ja), ein Satz am Ende

Vorher prüfen:

- [ ] `.pre-commit-config.yaml` liegt im Wurzelordner und ist committet
- [ ] Der Commit mit der großen Datei wurde mit `exceeds 500 KB` blockiert,
      die Datei ist wieder heraus
- [ ] Thema 2: `ruff check team/pipeline.py` meldet `All checks passed!`,
      `__version__` ist `0.6.1`
- [ ] Ihre zwei Reviews haben je einen Kommentar an einer Zeile

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
