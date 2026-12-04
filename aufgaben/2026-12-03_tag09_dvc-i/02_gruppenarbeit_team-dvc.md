# Tag 9 · Donnerstag, 03.12.2026 · Teil 2: Gruppenarbeit 13:00–14:30 – DVC im Team-Projekt

> Ordner: `team/` (Projekt Strombedarf) · Eine Person teilt den Bildschirm, nach
> jedem Schritt wechselt, wer tippt (Teams: **Steuerung übergeben**).
> Kein Plenum, Besprechung Freitag früh.

Anleitung mit allem Code: `team/vorlage/ANLEITUNG.md`. Die Stellen zum Ändern
sind in den Dateien mit `# AUFGABE Tag 9` markiert.

## 13:00 – Image und Code

- [ ] `Dockerfile` und `requirements.txt` aus `team/vorlage/` nach `team/`
      kopieren und die alten ersetzen (neu: Git und DVC)
- [ ] Image bauen, im Wurzelordner `mlops-kurs`:

  ```
  docker build -t team-dev:0.3 team
  ```

- [ ] Die drei Dateien `dvc.yaml`, `params.yaml` und `gitignore.txt` aus
      `team/vorlage/` nach `team/` kopieren
- [ ] In `team/pipeline.py`: oben `import yaml`, `__version__` auf `"0.5.0"`
- [ ] Vor `def main():` die Konstanten `ROH`, `TEILE` und die Funktionen
      `holen()`, `stufe_vorbereiten()`, `stufe_trainieren()` einfügen
      (ANLEITUNG, Abschnitt 2)
- [ ] In `main` die Optionen `--holen` und `--stufe` ergänzen und nach
      `args = parser.parse_args()` aufrufen
- [ ] `trainieren` so ändern, dass es `learning_rate` und `max_iter` aus
      `EINSTELLUNGEN` liest

## 13:30 – DVC einrichten und Rohdaten versionieren

**Abweichung vom Kurs:** im Wurzelordner `mlops-kurs` starten (`-w /work/team`),
`dvc init --subdir` statt `git init` + `dvc init`.

```
docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.3 bash
```

```
mv gitignore.txt .gitignore
dvc init --subdir
python pipeline.py --holen
dvc add daten/roh.parquet
git add .
git commit -m "Team: Start mit DVC"
```

- [ ] `--holen` dauert knapp drei Minuten (SMARD + Bright Sky)
- [ ] **Wichtig: erst `dvc add`, dann `git add`.** Sonst landen die Rohdaten in
      Git.

## 13:50 – Pipeline laufen lassen, eine Einstellung ändern

```
dvc repro
dvc repro
dvc dag
git add .
git commit -m "Team: Pipeline vorbereiten und trainieren"
```

- [ ] `dvc.yaml` und `params.yaml` an euer Projekt anpassen (Rohdaten, Abschnitt
      `trainieren`; Kennzahl `modell_mape`, kleiner ist besser), `dvc repro`,
      dann `git add .` und Commit
- [ ] In `params.yaml` die Einstellung eurer **Version 2 von Tag 8** eintragen
      (steht in `FREIGABE.md`), speichern:

  ```
  dvc params diff
  dvc repro
  dvc metrics diff
  ```

- [ ] Nur `trainieren` darf neu laufen
- [ ] **Screenshot** von `dvc dag` und `dvc metrics diff` machen – *bevor*
      entschieden wird
- [ ] Entscheiden: behalten (`git add .`, `git commit -m "Team: Version 2"`)
      oder zurück (`git checkout params.yaml`, `dvc repro`)

  Ausgewählt wurde die Einstellung an Tag 7 auf der Validierung.
  `dvc metrics diff` zeigt den Test nur zur Kontrolle – nicht jedes Mal nach dem
  Test neu auswählen. Kleine Unterschiede können Zufall sein; im Zweifel zwei,
  drei Seeds probieren.

## 14:30 – Übergabe

- [ ] Die Person, die geteilt hat, stellt `dvc.yaml` und `params.yaml` in den
      Team-Chat (alle brauchen sie für Teil 2 der Selbstlernzeit)

## Abgabe bis 23:59 (eine Person pro Team, in ihrer Selbstlernaufgabe, eigenes Feld)

- [ ] `team/dvc.yaml`
- [ ] `team/params.yaml`
- [ ] `team/dvc.lock`
- [ ] `team/pipeline.py`
- [ ] Screenshot mit `dvc dag` und `dvc metrics diff`
- [ ] Ein Satz: ob und wofür ihr KI genutzt habt

## Wenn es hakt

| Meldung | Lösung |
| --- | --- |
| `you are not inside of a DVC repository` | `dvc init --subdir` fehlt, oder die |
| | Shell läuft nicht in `/work/team` |
| `name 'yaml' is not defined` | Oben fehlt `import yaml` |
| `dvc: command not found` | Altes Image oder nicht im Container: |
| | `docker build -t team-dev:0.3 team` |
| `output 'daten/roh.parquet' is already tracked by SCM` | `git rm -r --cached daten/roh.parquet`, |
| | `git commit -m "Rohdaten aus Git"`, |
| | dann `dvc add` |
| Beide Stufen laufen neu, obwohl nur | `pipeline.py` wurde auch geändert, |
| `params.yaml` geändert | sie steht in beiden Stufen unter |
| | `deps`. So soll es sein |
| `Unable to acquire lock` | `dvc config --local core.hardlink_lock true` |
