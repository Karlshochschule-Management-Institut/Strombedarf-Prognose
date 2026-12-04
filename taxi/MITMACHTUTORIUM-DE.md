# Tag 9 · Mitmachtutorium: Data Versioning mit DVC I

08:00–12:15 · Ordner `taxi/` · [Alle Aufgaben](../TASKS-DE.md) ·
[English](MITMACHTUTORIUM-EN.md)

MLflow wird heute nicht gebraucht. Docker (oder Podman) läuft.

## Die Shell im Container

Im Wurzelordner des Repos, nicht in `taxi/`:

```bash
docker build -f taxi/Dockerfile-dvc -t taxi-dvc:1 taxi
docker run -it --rm --mount "type=bind,src=.,target=/work" -w /work/taxi taxi-dvc:1
```

Mit just: `just taxi-build`, dann `just taxi-shell`.

**Abweichung vom Kurs:** `taxi/` ist kein eigenes Repository. Die Shell
startet im Wurzelordner mit `-w /work/taxi`, damit Git das gemeinsame Repo
findet. Statt `git init` und `dvc init` nur `dvc init --subdir`.

## A1 · Daten versionieren

Nur Befehle, kein Code:

```bash
dvc init --subdir
git add .
git commit -m "Taxi: Start mit DVC"
python -m fahrtdauer.holen 2024-01
dvc add daten/roh/fahrten.parquet
git add daten/roh/fahrten.parquet.dvc daten/roh/.gitignore
git commit -m "Taxi: Rohdaten 2024-01"
rm daten/roh/fahrten.parquet
dvc status
dvc checkout
```

- [ ] `Rohdaten 2024-01: 56551 Fahrten, 1.4 MB`
- [ ] `daten/roh/fahrten.parquet.dvc` enthält
      `md5: 33f3af0093a4bea95512fbd0df7f1b84` und `size: 1362284`; die Rohdaten
      selbst stehen nicht in Git
- [ ] Gelöschte Rohdaten mit `dvc checkout` zurückgeholt

## A2 · Die Pipeline

- **A2.1** in [`vorlagen/1-vorbereiten.yaml`](vorlagen/1-vorbereiten.yaml):
  Inhalt in eine neue Datei `taxi/dvc.yaml`, dann `dvc repro`.
- **A2.2** in [`vorlagen/2-trainieren.yaml`](vorlagen/2-trainieren.yaml):
  unten in `dvc.yaml` anfügen, dann `dvc repro`, `dvc repro`, `dvc dag`,
  `git add .`, `git commit -m "Taxi: Pipeline vorbereiten und trainieren"`.

- [ ] `Vorbereitet: 51062 von 56551 Fahrten`
- [ ] `30 Bäume, Tiefe 20: RMSE 5.0735 Minuten`; zweites `dvc repro`:
      `Data and pipelines are up to date.`
- [ ] `dvc dag` zeigt `vorbereiten` vor `trainieren`

## A3 · Eine Einstellung ändern

- **A3** in [`params.yaml`](params.yaml): `max_depth` 20 → 15, dann
  `dvc status`, `dvc params diff`, `dvc repro`, `dvc metrics diff`. Zurück mit
  `git checkout params.yaml` und `dvc repro`.

- [ ] Nur `trainieren` lief: `30 Bäume, Tiefe 15: RMSE 5.0930 Minuten`
- [ ] Nach `git checkout params.yaml`: `Stage 'trainieren' is cached`
- [ ] Nur Linux mit Docker: `exit`, dann im Wurzelordner
      `sudo chown -R $USER .`

Keine Abgabe für das Mitmachtutorium.

## Wenn es hakt

| Meldung | Lösung |
| --- | --- |
| `you are not inside of a DVC repository` | `dvc init --subdir` fehlt, oder die |
| | Shell läuft nicht in `/work/taxi` |
| `not a git repository` | `docker run` im Ordner `taxi` statt im Wurzelordner |
| | gestartet |
| `'./dvc.yaml' validation failed` | Einrückung prüfen: jede Ebene zwei |
| | Leerzeichen mehr, keine Tabs |
| `missing data 'source'` | Rohdaten fehlen: |
| | `python -m fahrtdauer.holen 2024-01` oder |
| | `dvc checkout` |
| `Unable to acquire lock` | `dvc config --local core.hardlink_lock true`, |
| | dann noch einmal |
| `dvc: command not found` | Nicht im Container: den `docker run`-Befehl oben |
| | starten |

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
