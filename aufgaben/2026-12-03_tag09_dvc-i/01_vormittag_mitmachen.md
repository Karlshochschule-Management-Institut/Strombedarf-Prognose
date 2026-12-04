# Tag 9 · Donnerstag, 03.12.2026 · Teil 1: Vormittag – Mitmachen (DVC I)

> T2 KI-Infrastruktur & MLOps · Ordner: `taxi/` · MLflow wird heute nicht
> gebraucht.
> Docker muss laufen (Docker Desktop gestartet).

## 0. Die Shell im Container

- [ ] In VS Code den Ordner `mlops-kurs` öffnen, dann Terminal → New Terminal.
      Alle `docker`-Befehle laufen im Wurzelordner `mlops-kurs`.
- [ ] Image bauen (beim ersten Mal 2–3 Minuten):

  ```
  docker build -f taxi/Dockerfile-dvc -t taxi-dvc:1 taxi
  ```

- [ ] Shell starten. **Abweichung vom Kurs:** im Wurzelordner starten und
      `-w /work/taxi` setzen, damit Git das gemeinsame Repo findet:

  ```
  docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:1
  ```

  Die Eingabezeile beginnt mit `root@…:/work/taxi#`. Mit `exit` raus, die
  Dateien bleiben.

## Mitmachen 1: Daten versionieren

**Abweichung vom Kurs:** Kein `git init`, und `dvc init --subdir` statt
`dvc init`.

```
dvc init --subdir
git add .
git commit -m "Taxi: Start mit DVC"
python -m fahrtdauer.holen 2024-01
dvc add daten/roh/fahrten.parquet
git add daten/roh/fahrten.parquet.dvc daten/roh/.gitignore
git commit -m "Taxi: Rohdaten 2024-01"
```

- [ ] Erwartet: `Rohdaten 2024-01: 56551 Fahrten, 1.4 MB`
- [ ] In `daten/roh/fahrten.parquet.dvc` steht
      `md5: 33f3af0093a4bea95512fbd0df7f1b84` und `size: 1362284`
- [ ] Datei löschen und zurückholen:

  ```
  rm daten/roh/fahrten.parquet
  dvc status
  dvc checkout
  ls daten/roh
  ```

## Mitmachen 2: Die Pipeline

- [ ] In VS Code `taxi/vorlagen/1-vorbereiten.yaml` öffnen, alles markieren und
      kopieren (Strg+A, Strg+C).
- [ ] Im Ordner `taxi` eine neue Datei `dvc.yaml` anlegen, einfügen, speichern.
      In der Shell: `dvc repro`.
- [ ] Den Inhalt von `taxi/vorlagen/2-trainieren.yaml` unten in `dvc.yaml`
      anfügen und speichern. `trainieren:` steht genau unter `vorbereiten:`
      (jede Ebene zwei Leerzeichen, keine Tabs).
- [ ] Dann in der Shell:

```
dvc repro
dvc repro
dvc dag
git add .
git commit -m "Taxi: Pipeline vorbereiten und trainieren"
```

- [ ] Erstes `dvc repro`: `Vorbereitet: 51062 von 56551 Fahrten`, dann
      `30 Bäume, Tiefe 20: RMSE 5.0735 Minuten`
- [ ] Zweites `dvc repro`: `Data and pipelines are up to date.`
- [ ] `dvc dag` zeigt `daten/roh/fahrten.parquet.dvc` → `vorbereiten` →
      `trainieren`

## Mitmachen 3: Eine Einstellung ändern

- [ ] In `params.yaml` `max_depth: 20` → `max_depth: 15`, speichern.

  ```
  dvc status
  dvc params diff
  dvc repro
  dvc metrics diff
  ```

- [ ] Erwartet: nur `trainieren` läuft,
      `30 Bäume, Tiefe 15: RMSE 5.0930 Minuten`; `dvc metrics diff`: 5.0735
      gegen 5.093
- [ ] Zurück zu Tiefe 20:

  ```
  git checkout params.yaml
  dvc repro
  ```

  Erwartet: `Stage 'trainieren' is cached - skipping run, checking out outputs`

- [ ] Nur Linux: `exit`, dann im Wurzelordner `sudo chown -R $USER .`

## Die wichtigsten Befehle

| Befehl | Was er macht |
| --- | --- |
| `dvc init --subdir` | Macht den Ordner zu einem DVC-Projekt innerhalb des |
| | gemeinsamen Git-Repos |
| `dvc add <datei>` | Prüfsumme in `<datei>.dvc`, Inhalt in den Cache |
| `dvc status` | Was hat sich seit dem letzten Stand geändert? |
| `dvc checkout` | Dateien so herstellen, wie `.dvc`-Dateien und `dvc.lock` es |
| | sagen |
| `dvc repro` | Pipeline laufen lassen, nur was sich geändert hat |
| `dvc dag` | Stufen und Reihenfolge zeigen |
| `dvc params diff`, | Einstellungen und Kennzahlen gegen |
| `dvc metrics diff` | den letzten Commit |
| `git log --oneline` | Die Commits, einer pro Zeile |

## Wenn es hakt

| Meldung | Lösung |
| --- | --- |
| `you are not inside of a DVC repository` | `dvc init --subdir` fehlt, oder die |
| | Shell läuft nicht in `/work/taxi` |
| `not a git repository` | `docker run` wurde im Ordner `taxi` statt im |
| | Wurzelordner `mlops-kurs` gestartet |
| `'./dvc.yaml' validation failed` | Einrückung prüfen: jede Ebene zwei |
| | Leerzeichen mehr, keine Tabs |
| `missing data 'source'` | Rohdaten fehlen: |
| | `python -m fahrtdauer.holen 2024-01` oder |
| | `dvc checkout` |
| `Unable to acquire lock` | `dvc config --local core.hardlink_lock true`, |
| | dann noch einmal |
| `dvc: command not found` | Nicht im Container, den `docker run`-Befehl oben |
| | starten |

Material: `taxi/` im Repo, DVC-Doku unter dvc.org/doc (Get Started: Data
Versioning, Data Pipelines), Glossar `Tag 09 Glossar.pdf`.
