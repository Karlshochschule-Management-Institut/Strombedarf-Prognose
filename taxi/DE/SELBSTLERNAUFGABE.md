# Tag 13 · Selbstlernaufgabe: Cache und Status-Badge

14:30–16:00 · Ordner `taxi/` · [Alle Aufgaben](../../TASKS-DE.md) ·
[English](../EN/SELBSTLERNAUFGABE.md)

Jede Person einzeln, Abgabe 23:59. Ausgangspunkt ist `main` mit dem Workflow
`taxi` aus A3 ([`MITMACHTUTORIUM.md`](MITMACHTUTORIUM.md)).

**Abweichungen vom Kurs:**

- Branches mit Ihrem Kürzel (`ab/ci-cache`, `ab/ci-messen`), Pfade vom
  Wurzelordner aus, der Job heißt `taxi-build`.
- A5.2: Das Badge kommt in eine neue Datei `taxi/README.md`. `mlops-shango`
  ist öffentlich, das Badge sieht darum jede Person. Gemergt wird `ab/ci-cache`
  nur einmal im Team, die anderen schließen ihren Pull Request.
- Ein Pull Request sieht seinen eigenen Cache und den von `main`. Ist der
  Workflow mit Cache schon in `main` gemergt, steht bei Ihnen schon im ersten
  Lauf `CACHED`. Notieren Sie, was Sie sehen.

## A5.1 · Den Docker-Build mit Cache beschleunigen

Im Repository unter Actions den letzten Lauf von `taxi` auf `main` öffnen und
die Zeit von `taxi-build` notieren (rechts neben dem Job). Dann, Vorlage
[`../vorlagen/ci-schnell.yml`](../vorlagen/ci-schnell.yml):

```bash
git switch main
git pull
git switch -c ab/ci-cache
cp taxi/vorlagen/ci-schnell.yml .github/workflows/taxi.yml
git commit -am "CI: Docker-Build mit Cache"
git push -u origin ab/ci-cache
```

Pull Request öffnen. Der erste Lauf füllt den Cache, im Protokoll von
`taxi-build` steht beim Schritt build-push-action am Ende
`exporting to GitHub Actions Cache`. Zeit notieren. Dann im Lauf Re-run all
jobs, die Zeit noch einmal notieren: bei `pip install` steht jetzt `CACHED`.
Im Job `taxi-test` beim Schritt `astral-sh/setup-uv` nachsehen, ob uv einen
Cache gefunden hat.

- [ ] drei Zeiten von `taxi-build`: vor dem Cache, erster und zweiter Lauf
      mit Cache
- [ ] Link zum Pull Request `ab/ci-cache`

## A5.2 · Status-Badge

Auf dem Branch `ab/ci-cache` eine Datei `taxi/README.md` anlegen:

```markdown
# Taxi-Fahrtdauer

![taxi](https://github.com/Karlshochschule-Management-Institut/mlops-shango/actions/workflows/taxi.yml/badge.svg?branch=main)

Sagt die Dauer einer Taxifahrt in New York vorher. Daten mit DVC, Läufe in
MLflow, Prüfungen mit GitHub Actions.
```

```bash
git add taxi/README.md
git commit -m "README mit Status-Badge"
git push
```

Wenn alles grün ist: Merge (eine Person im Team). Im Ordner `taxi/` auf GitHub
zeigt das Badge jetzt, ob `main` grün ist.

- [ ] Screenshot von `taxi/` auf GitHub mit dem Badge

## A5.3 · Selbst messen

In [`../requirements.txt`](../requirements.txt):

```bash
git switch main
git pull
git switch -c ab/ci-messen
```

Nur einen Kommentar in `taxi/fahrtdauer/training.py` ändern, Commit, Push,
Pull Request öffnen (sonst startet der Workflow nicht). Zeit von `taxi-build`
notieren und welche Schritte `CACHED` sind. Dann eine Zeile `# Test` ans Ende
von `taxi/requirements.txt`, Commit, Push, dasselbe notieren. Den Pull Request
danach schließen, nicht mergen.

- [ ] zwei Messungen: Zeit und welche Schritte neu gebaut wurden

## A5.4 · Zwei Sätze

Warum hilft der Cache nicht mehr, wenn sich `requirements.txt` ändert? Belegen
Sie es mit Ihren Zeiten aus A5.3.

- [ ] zwei Sätze mit Ihren Zeiten
- [ ] eine Person pro Team: Link zum Pull Request mit den Tests und Screenshot
      des Rulesets aus der Gruppenaufgabe
- [ ] ein Satz: Wofür haben Sie KI genutzt, falls ja?

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
