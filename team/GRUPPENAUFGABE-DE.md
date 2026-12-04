# Tag 9 · Gruppenaufgabe: DVC im Team-Projekt

13:00–14:30 · Ordner `team/` · [Alle Aufgaben](../TASKS-DE.md) ·
[English](GRUPPENAUFGABE-EN.md)

Eine Person teilt den Bildschirm, nach jedem Schritt wechselt, wer tippt. Kein
Plenum. Der Code zu A4.2 steht in
[`vorlage/ANLEITUNG.md`](vorlage/ANLEITUNG.md),
Abschnitt 2.

**Abweichung vom Kurs:** `lab4/team` ist hier `team/`. Die Shell startet im
Wurzelordner mit `-w /work/team`; statt `git init` und `dvc init` nur
`dvc init --subdir`.

## A4 · DVC im Team-Projekt

| Zeit | Aufgabe | Wo |
| --- | --- | --- |
| 13:00 | A4.1: Image mit Git und DVC, | [`../dvc/Dockerfile`](../dvc/Dockerfile) |
| | `docker build -t team-dev:0.3 team` | |
| | A4.2: `import yaml`, Version `0.5.0`, | [`pipeline.py`](pipeline.py) |
| | `ROH`, `TEILE`, `holen()`, | |
| | `stufe_vorbereiten()`, | |
| | `stufe_trainieren()`, Optionen `--holen` | |
| | und `--stufe`, `trainieren` liest | |
| | `EINSTELLUNGEN` | |
| 13:30 | A4.3: DVC einrichten, Rohdaten | [`../.gitignore`](../.gitignore) |
| | versionieren (Befehle unten) | |
| 13:50 | A4.4: `dvc.yaml` und | [`dvc.yaml`](dvc.yaml), |
| | `params.yaml` anpassen, | [`vorlage/params.yaml`](vorlage/params.yaml) |
| | `dvc repro`, Commit; dann die | |
| | Einstellung eurer Version 2 von | |
| | Tag 8 eintragen, | |
| | `dvc params diff`, `dvc repro`, | |
| | `dvc metrics diff` | |
| 14:30 | Die Person, die geteilt hat, stellt `dvc.yaml` und `params.yaml` | |
| | in den Team-Chat (für A6) | |

Shell im Container (`just team-shell`):

```bash
docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.3 bash
```

A4.3 in der Shell. **Erst `dvc add`, dann `git add`**, sonst landen die
Rohdaten in Git:

```bash
dvc init --subdir
python pipeline.py --holen
dvc add daten/roh.parquet
git add .
git commit -m "Team: Start mit DVC"
```

Podman ohne root: Das Image arbeitet als Benutzer `kurs`; ohne
`--userns=keep-id` darf es nicht in den Ordner schreiben.

## Abgabe

Eine Person pro Team bis 23:59, in ihrer Selbstlernaufgabe (eigenes Feld).

- [ ] `team/dvc.yaml`, `team/params.yaml`, `team/dvc.lock`
- [ ] `team/pipeline.py`
- [ ] Screenshot mit `dvc dag` und `dvc metrics diff`, gemacht **bevor**
      entschieden wurde, ob die Einstellung bleibt
- [ ] KI-Nutzung (ob und wofür), ein Satz

Vorher prüfen:

- [ ] Die Rohdaten stehen nicht in Git, nur ihre `.dvc`-Datei
- [ ] `__version__` ist `0.5.0`
- [ ] `trainieren` liest die Einstellungen aus `EINSTELLUNGEN`, keine festen
      Zahlen
- [ ] Nach der Änderung in `params.yaml` lief nur `trainieren`
- [ ] `dvc.yaml` und `params.yaml` stehen im Team-Chat

## Wenn es hakt

| Meldung | Lösung |
| --- | --- |
| `you are not inside of a DVC repository` | `dvc init --subdir` fehlt, oder die |
| | Shell läuft nicht in `/work/team` |
| `name 'yaml' is not defined` | Oben fehlt `import yaml` |
| `dvc: command not found` | Altes Image oder nicht im Container: |
| | `docker build -t team-dev:0.3 team` |
| `output 'daten/roh.parquet' is already tracked by SCM` | `git rm -r --cached daten/roh.parquet`, |
| | Commit, dann `dvc add` |
| Beide Stufen laufen neu, obwohl nur | `pipeline.py` wurde auch geändert |
| `params.yaml` geändert | und steht in beiden Stufen unter |
| | `deps`. So soll es sein |
| `Unable to acquire lock` | `dvc config --local core.hardlink_lock true` |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
