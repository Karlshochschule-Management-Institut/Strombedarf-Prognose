# Tag 11 · Gruppenaufgabe: das Team-Repository auf GitHub

13:00–14:30 · Ordner `team/` und `.github/` ·
[Alle Aufgaben](../../TASKS-DE.md) · [English](../EN/GRUPPENAUFGABE.md)

Nach [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md). Eine Person teilt den
Bildschirm. Kein Plenum. Git im Terminal von VS Code, nicht im Container.

**Abweichungen vom Kurs:**

- Unser Team-Repository gibt es schon: dieses Repo,
  `Karlshochschule-Management-Institut/mlops-shango`, mit `taxi/` und `team/`.
  `git remote add origin` und der erste Push entfallen. Wer mit einem Fork
  arbeitet, hat das Team-Repository als `upstream`.
- `.gitattributes` mit `* text=auto eol=lf` steht schon im Wurzelordner.
- `git log --all --oneline -S kurs-minio-2026` findet hier Commits (5 beim
  Stand vom 07.12.): Das MinIO-Passwort ist ein fester Kurswert und steht in
  den Aufgabentexten. Prüfen Sie stattdessen, dass keine `.dvc/config.local`
  in Git liegt (`git ls-files | grep config.local` ohne Ausgabe) und kein
  echtes Passwort.
- Die ADRs liegen in `team/docs/adr/`, die Vorlage für Pull Requests in
  `.github/` im Wurzelordner (GitHub liest sie nur dort). Die Vorlagen liegen
  in [`vorlage/`](../vorlage/), nicht in `lab11/team/vorlagen`.
- Das Ruleset gilt für das ganze Repo, also auch für `taxi/`.

## A4 · Das Team-Projekt auf GitHub

| Zeit   | Aufgabe                                                                                             | Wo                                                                                      |
| ------ | --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| 13:00  | A4.1: Stand prüfen: `git status`, kein Passwort, keine `config.local`; alle klonen                  | nur Befehle                                                                             |
| 13:15  | A4.2: Ruleset „main schützen“, nur Squash and merge, Automatically delete head branches             | GitHub, Settings                                                                        |
| 13:25  | A4.3: Die sechs Fragen zur Branching-Strategie gemeinsam beantworten                                | [`vorlage/adr-0002-branching-strategie.md`](../vorlage/adr-0002-branching-strategie.md) |
| 13:35  | A4.4 A: Vorlage für Pull Requests als `.github/pull_request_template.md`                            | [`vorlage/pull_request_template.md`](../vorlage/pull_request_template.md)               |
| 13:35  | A4.4 B: `team/docs/adr/0002-branching-strategie.md`                                                 | [`vorlage/adr-0002-branching-strategie.md`](../vorlage/adr-0002-branching-strategie.md) |
| 13:35  | A4.4 C: zwei Abschnitte in `team/README.md`, ADR-0001 von Tag 3 als `team/docs/adr/0001-<thema>.md` | [`vorlage/readme-abschnitt.md`](../vorlage/readme-abschnitt.md)                         |
| 13:35  | A4.4 D: `team/docs/adr/0003-ein-repository.md`                                                      | [`vorlage/adr-0003-ein-repository.md`](../vorlage/adr-0003-ein-repository.md)           |
| Zusatz | Release `v0.6.0` auf GitHub                                                                         | GitHub, Releases                                                                        |

Ruleset (A4.2) auf GitHub: Settings, Rules, Rulesets, New branch ruleset, Name
`main schützen`, Active, Include default branch, Require a pull request before
merging mit 1 Approval, Dismiss stale pull request approvals, Require
conversation resolution. Dann Settings, General, Pull Requests: nur Allow
squash merging, Automatically delete head branches an. Dafür braucht es die
Rolle Admin im Repository.

Pull Requests (A4.4), jede Person, statt `ab` Ihr Kürzel:

```bash
git switch main
git pull
git switch -c ab/pr-vorlage
git add .github
git commit -m "Vorlage für Pull Requests"
git push -u origin ab/pr-vorlage
```

Reviews reihum: A von B, B von C, C von D, D von A. Jedes Review hat mindestens
einen Kommentar an einer Zeile. Nach dem Approve: Squash and merge. A mergt am
besten zuerst, dann haben alle späteren Pull Requests die Vorlage.

ADR-0003 betrifft uns direkt: Dieses Repo ist schon ein Monorepo mit zwei
Projekten. Schreiben Sie auf, ob das so bleiben soll, wenn Terraform (Tag 12)
und GitHub Actions (Tag 13) dazukommen.

## Abgabe

Eine Person pro Team bis 23:59, unter *Aufgaben*.

- [ ] `team/docs/adr/0002-branching-strategie.md`
- [ ] Screenshot der Seite Rulesets
- [ ] Link zum Repository als Kommentar
- [ ] KI-Nutzung (ob und wofür)

Vorher prüfen:

- [ ] Keine `.dvc/config.local` in Git, kein echtes Passwort in der
      Geschichte
- [ ] Ruleset „main schützen“ ist Active, nur Squash and merge erlaubt
- [ ] ADR-0002 beantwortet alle sechs Fragen, die Alternativen sind
      ausgefüllt
- [ ] Jede Person hat einen Pull Request mit Review, jedes Review hat einen
      Kommentar an einer Zeile
- [ ] Was bis 14:30 nicht gemergt war, ist bis 23:59 gemergt

## Wenn es hakt

| Meldung                                                  | Lösung                                                                                                         |
| -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `remote: Repository not found`                           | Einladung in die Organisation noch nicht angenommen, oder mit einem anderen GitHub-Konto angemeldet            |
| `GH013: Repository rule violations found`                | Der Branch-Schutz wirkt. Branch anlegen, `git push -u origin <branch>`                                         |
| `rejected ... (fetch first)`                             | Auf GitHub gibt es neuere Commits, etwa durch Commit suggestion. Erst `git pull`, dann `git push`              |
| `Merging is blocked`                                     | Es fehlt das Approve, oder ein Kommentar ist offen: Resolve conversation                                       |
| `This branch has conflicts that must be resolved`        | `git fetch`, `git merge origin/main`, Konflikt in VS Code lösen, `git add`, `git commit --no-edit`, `git push` |
| `GH007: Your push would publish a private email address` | noreply-Adresse eintragen, `git commit --amend --reset-author --no-edit`, noch einmal pushen                   |
| `detected dubious ownership in repository`               | Den Befehl `git config --global --add safe.directory …` aus der Meldung ausführen                              |
| Im Log steht `MLOps-Kurs`                                | Der Commit lief im Container. Git ab heute im Terminal von VS Code                                             |

Mehr: [`vorlage/ANLEITUNG.md`](../vorlage/ANLEITUNG.md), Abschnitt *Wenn es
hakt*.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
