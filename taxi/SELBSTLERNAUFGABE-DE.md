# Tag 10 · Selbstlernaufgabe: einen alten Lauf zurückholen

14:30–16:00 · Ordner `taxi/` · [Alle Aufgaben](../TASKS-DE.md) ·
[English](SELBSTLERNAUFGABE-EN.md)

Jede Person einzeln, in der Shell mit `taxi-dvc:2` wie im
[Mitmachtutorium](MITMACHTUTORIUM-DE.md). MLflow und MinIO laufen.

**Abweichungen vom Kurs:** Zurück zum eigenen Branch mit `git switch -` statt
`git checkout main`. Der frische Klon braucht `cd /tmp/frisch/taxi`, zurück mit
`cd /work/taxi`.

## A5 · Einen alten Lauf zurückholen

Nur Befehle. In MLflow (Experiment `taxi-fahrtdauer`, Filter
`tags.zweck = "dvc"`) den Lauf mit `max_depth` 15 öffnen und den Commit aus
`git_commit` notieren:

```bash
git checkout <commit>
dvc checkout
dvc status
cat metriken.json
dvc repro --force
git status --short
git switch -
dvc checkout
```

Drei Sätze: Was hat Git geholt, was DVC, und warum ist der RMSE gleich?

Zur Selbstkontrolle: Tiefe 15 mit den Daten vom Februar ergibt 5,0738, vorher
wie nachher, und `git status --short` bleibt leer. Wer noch beim Januar ist:
5,0930.

## A6 · Derselbe Lauf ohne Ihren Cache

Nur Befehle, statt `<commit>` der Commit aus A5:

```bash
git clone /work /tmp/frisch
cd /tmp/frisch/taxi
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
git checkout <commit>
dvc pull
md5sum models/modell.pkl
cd /work/taxi
```

Fünf Sätze: Was müsste man zusätzlich festhalten, damit der Lauf auch in einem
Jahr genauso herauskommt? Denken Sie an die fünf Versionen von Tag 5.

## Abgabe

Jede Person bis 23:59 unter *Aufgaben*.


## A5
- [ ] A5: Screenshot des Laufs mit den Tags

## A5
- [ ] A5: Ausgabe von `dvc repro --force`

## A5
- [ ] A5: drei Sätze: was Git geholt hat, was DVC, warum der RMSE gleich ist

## A6
- [ ] A6: Ausgabe von `md5sum models/modell.pkl`

## A6
- [ ] A6: fünf Sätze: was man zusätzlich festhalten müsste

## KI
- [ ] KI-Nutzung (wofür, falls ja), ein Satz am Ende
- Erklären lassen wie yaml dateien in python gelesen werden.


Vorher prüfen:

- [ ] `dvc repro --force` ergab denselben RMSE wie der Lauf
- [ ] `git status --short` war danach leer
- [ ] Sie sind mit `git switch -` und `dvc checkout` zurückgekehrt
- [ ] `3 files fetched and 3 files added`, und die Prüfsumme von `md5sum` ist
      gleich dem Tag `modell_md5`
- [ ] Nur Linux mit Docker: `exit`, dann im Wurzelordner
      `sudo chown -R $USER .`

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
