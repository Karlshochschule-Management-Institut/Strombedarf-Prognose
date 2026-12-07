# Tag 11 · Mitmachtutorium: Git, Branching und Pull Requests

08:00–12:15 · Übungsrepository auf GitHub · [Alle Aufgaben](../../TASKS-DE.md)
· [English](../EN/MITMACHTUTORIUM.md)

Heute läuft Git im Terminal von VS Code auf Ihrem Rechner, mit Ihrem eigenen
Namen, nicht im Container. Docker brauchen Sie heute nicht. Statt `ab` immer
Ihr Kürzel. Voraussetzung: Die Einladung in die Organisation
Karlshochschule-Management-Institut ist angenommen
(github.com/orgs/Karlshochschule-Management-Institut/invitation).

**Abweichung vom Kurs:** Das Mitmachtutorium läuft im Übungsrepository
`git-uebung`, nicht in diesem Repo. Klonen Sie es **neben** `mlops-shango`
(im Ordner `Kurs`), nicht hinein.

## A1 · Der erste Pull Request

Nur Befehle, im Terminal von VS Code im Ordner `Kurs`:

```bash
git config --global user.name
git config --global user.email
git clone https://github.com/Karlshochschule-Management-Institut/git-uebung.git
cd git-uebung
git log --oneline
git switch -c ab/regel
cp regeln/VORLAGE.md regeln/ab.md
```

Beim ersten Zugriff öffnet sich die Anmeldung bei GitHub im Browser. Name und
E-Mail aus `git config` stehen in jedem Commit. Wer die private Adresse nicht
zeigen möchte: auf GitHub Settings, Emails, „Keep my email addresses private“
und die noreply-Adresse eintragen:
`git config --global user.email "…@users.noreply.github.com"`.

`regeln/ab.md` ausfüllen: eine Regel, die Sie im Review von ML-Code prüfen
würden, worauf Sie achten und warum. Dann:

```bash
git add regeln/ab.md
git commit -m "Review-Regel von ab"
git push origin HEAD:main
git push -u origin ab/regel
```

Den Link hinter `Create a pull request for 'ab/regel' on GitHub by visiting`
öffnen, Beschreibung schreiben, Create pull request.

- [ ] Der direkte Push auf `main` wurde abgelehnt:
      `GH013: Repository rule violations found for refs/heads/main`
- [ ] Der Push von `ab/regel` klappte, der Pull Request zeigt Review required

## A2 · Review zu zweit

Reviewer ist die nächste Person Ihres Teams in alphabetischer Reihenfolge der
Vornamen, die letzte nimmt die erste. Reagiert niemand nach 5 Minuten: im Chat
melden, dann übernimmt die Kursleitung.

1. Im eigenen Pull Request rechts bei Reviewers die Person wählen.
2. Als Reviewer: Files changed, an einer Zeile das blaue Plus, mit dem Symbol
   für Vorschläge eine bessere Zeile vorschlagen, ein Satz warum. Start a
   review, dann Review changes, Request changes, Submit review.
3. Als Autorin oder Autor: Commit suggestion, Commit changes, Resolve
   conversation, lokal `git pull`.
4. Als Reviewer: Review changes, Approve, Submit review.
5. Als Autorin oder Autor: Squash and merge, lokal `git switch main`,
   `git pull`.

- [ ] Ihr Pull Request hat einen übernommenen Vorschlag und ein Approve und
      ist mit Squash and merge in `main`
- [ ] Sie haben einen Pull Request reviewt: erst Request changes, dann Approve

## A3 · Ein Merge-Konflikt

Vom alten Stand `start` abzweigen, auf `main` steht inzwischen
`max_depth: 12`:

```bash
git switch -c ab/tiefe start
```

In `params.yaml` `max_depth: 10` auf einen eigenen Wert ändern, etwa 15 (nicht
10, nicht 12), dann:

```bash
git commit -am "Tiefe 15"
git push -u origin ab/tiefe
git fetch
git merge origin/main
```

Pull Request öffnen: `This branch has conflicts that must be resolved`. Nach
`git merge origin/main` meldet Git
`CONFLICT (content): Merge conflict in params.yaml`. In VS Code Accept Current
Change oder Accept Incoming Change, speichern, dann:

```bash
git add params.yaml
git commit --no-edit
git push
```

- [ ] Der Pull Request zeigt
      `This branch has no conflicts with the base branch`
- [ ] Der Pull Request ist **geschlossen, nicht gemergt** (Close pull request)

Weitere Meldungen und Lösungen: Tabelle *Wenn es hakt* in der
[Gruppenaufgabe](../../team/DE/GRUPPENAUFGABE.md) und in
[`../../team/vorlage/ANLEITUNG.md`](../../team/vorlage/ANLEITUNG.md).

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-07</sub>
