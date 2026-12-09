# Tag 13 · Gruppenaufgabe: CI für das Team-Projekt

13:00–14:30 · Ordner `team/` · [Alle Aufgaben](../../TASKS-DE.md) ·
[English](../EN/GRUPPENAUFGABE.md)

Nach [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md). Ziel: Jeder Pull
Request wird mit Linter, Tests und Docker-Build geprüft, ohne grüne Prüfungen
lässt sich nichts mergen. Rollen wie an Tag 11 und 12: **A** richtet den
Workflow ein, **B** und **C** schreiben Tests, **D** stellt das Ruleset um.
Bei drei Personen übernimmt A auch D, bei zwei schreibt A auch Tests. Statt
`ab` Ihr Kürzel. Kein Plenum.

**Abweichungen vom Kurs:**

- Statt `lab4/team` der Ordner `team/` in diesem Repo, statt `lab13/team` der
  Ordner [`vorlage/`](../vorlage/). Alle Befehle im **Wurzelordner**
  `mlops-shango/`.
- Der Workflow heißt `.github/workflows/team.yml`, arbeitet mit
  `working-directory: team`, die Jobs heißen `team-lint`, `team-test` und
  `team-build`.
- A4.1: In `team/tests/` gibt es schon 12 Tests. `team-test` ist darum gleich
  grün (statt `no tests ran`), und `team-build` läuft schon im ersten Pull
  Request.
- A4.2: `team/tests/test_pipeline.py` gibt es schon. Die Vorlage kommt darum
  nach `team/tests/test_vorlage.py`, die zweite Person legt
  `team/tests/test_vorbereiten.py` an. Die Tests laufen mit dem MLflow-Ersatz
  aus `team/tests/conftest.py`.
- A4.3: Nur Admins des Repositorys sehen Settings. Das Ruleset für `main`
  verlangt seit A3.2 schon `taxi-lint`, `taxi-test` und `taxi-build`, dazu
  kommen die drei Team-Prüfungen.
- Podman ohne root: `--userns=keep-id` nach `podman run` bei `team-dev:0.5`.

## A4 · Workflow, Tests, Ruleset

Zuerst alle: `git switch main`, `git pull`.

| Zeit   | Aufgabe                                                    | Wo                                                                                 |
| ------ | ---------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| 13:00  | A4.1 A: Workflow `team.yml`, Branch `ab/ci-workflow`       | [`ci.yml`](../vorlage/ci.yml)                                                      |
| 13:15  | A4.2 B und C: je ein Test für `vorbereiten`, `ab/tests`    | [`test_pipeline.py`](../vorlage/test_pipeline.py), [`pipeline.py`](../pipeline.py) |
| 13:55  | A4.3 D: `team-lint`, `team-test`, `team-build` als Pflicht | GitHub, Settings, Rules                                                            |
| Zusatz | A4.4: `vorbereiten` absichtlich kaputt, wird es rot?       | [`pipeline.py`](../pipeline.py)                                                    |

A4.1 (A):

```bash
git switch -c ab/ci-workflow
cp team/vorlage/ci.yml .github/workflows/team.yml
git add .github/workflows/team.yml
git commit -m "CI: Linter, Tests und Docker-Build"
git push -u origin ab/ci-workflow
```

Pull Request öffnen. Erwartet: `team-lint` und `team-test` grün, danach
`team-build` (gut zwei Minuten). Review durch D (bei zwei oder drei Personen
B), dann mergen.

A4.2 (B und C), nach dem Merge von A4.1:

```bash
git switch main
git pull
git switch -c ab/tests
cp team/vorlage/test_pipeline.py team/tests/test_vorlage.py
```

Nur eine Person kopiert die Vorlage (erste Zeile `# AUFGABE …` löschen), die
andere legt `team/tests/test_vorbereiten.py` an. Zusammen mindestens zwei
Tests für `vorbereiten`, jede Person einen. Regeln: keine Daten aus dem Netz,
keine Dateien aus `daten/`, jeder Test unter einer Sekunde. Lokal prüfen:

```bash
docker build -t team-dev:0.5 team
docker run --rm --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.5 sh -c "pip install -q --user pytest==9.2.0 && python -m pytest -v tests"
```

Dann Commit, Push, Pull Request. Die andere Person reviewt: Würde der Test rot,
wenn `vorbereiten` kaputtginge?

A4.3 (D): Settings, Rules, Rulesets, das Ruleset für `main` öffnen, bei
Require status checks to pass mit Add checks `team-lint`, `team-test` und
`team-build` hinzufügen, Save changes.

A4.4 (Zusatz): Auf einem eigenen Branch eine Zeile in `vorbereiten`
absichtlich kaputt machen, pushen, Pull Request: Wird `team-test` rot und
bleibt der Merge-Knopf grau? Danach den Pull Request schließen, nicht mergen.

## Abgabe

Eine Person pro Team, in der Selbstlernaufgabe.

- [ ] Link zum Pull Request mit den Tests
- [ ] Screenshot des Rulesets mit den Pflicht-Prüfungen `team-lint`,
      `team-test` und `team-build`
- [ ] lokal und in `team-test`: mindestens zwei neue Tests für `vorbereiten`
      grün

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09</sub>
