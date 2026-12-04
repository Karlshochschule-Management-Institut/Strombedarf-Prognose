# Tag 10 · Gruppenaufgabe: ein Remote für das Team

13:00–14:30 · Ordner `team/` · [Alle Aufgaben](../TASKS-DE.md) ·
[English](GRUPPENAUFGABE-EN.md)

Eine Person teilt den Bildschirm, bei ihr laufen MinIO und MLflow. Kein
Plenum. Der Code zu A4.2 steht in
[`vorlage/ANLEITUNG.md`](vorlage/ANLEITUNG.md),
Abschnitt 2.

**Voraussetzung:** Die Gruppenaufgabe von Tag 9 ist erledigt (Version 0.5.0,
`dvc.yaml` mit `vorbereiten` und `trainieren`). Offene Stellen von Tag 9 stehen
als `# AUFGABE Tag 9 …` im Code; die Anleitung dazu liegt im Branch `lab09`.

**Abweichungen vom Kurs:** `lab4/team` ist `team/`, die Pakete des
Team-Images stehen in [`../dvc/Dockerfile`](../dvc/Dockerfile) (die Liste aus
[`vorlage/requirements.txt`](vorlage/requirements.txt) ist dort schon drin,
bis auf `dvc[s3]`). Die Shell startet im Wurzelordner mit `-w /work/team`, der
Klon braucht `cd /tmp/kollegin/team`. `--protokoll` prüft mit `git status` das
ganze Repo, auch `taxi/`.

## A4 · Ein Remote für das Team

| Zeit  | Aufgabe                                               | Wo                                                 |
| ---   | ---                                                   | ---                                                |
| 13:00 | A4.1: `dvc[s3]` ins Team-Image,                       | [`../dvc/Dockerfile`](../dvc/Dockerfile)           |
|       | `docker build -t team-dev:0.4 -f dvc/Dockerfile team` |                                                    |
| 13:00 | A4.2: Funktion `protokoll`, Option                    | [`pipeline.py`](pipeline.py)                       |
|       | `--protokoll`, Version `0.6.0`                        |                                                    |
| 13:20 | A4.3: Remote `s3://dvc/team` eintragen, `dvc repro`,  | nur Befehle                                        |
|       | Commit, `dvc push` (Befehle unten)                    |                                                    |
| 13:40 | A4.4: Klon in `/tmp/kollegin`, erstes `dvc pull`      | nur Befehle                                        |
|       | scheitert, Zugangsdaten mit `--local`, `dvc pull`     |                                                    |
| 13:55 | A4.5:                                                 | [`vorlage/DATENREGELN.md`](vorlage/DATENREGELN.md) |
|       | `python pipeline.py --protokoll`,                     |                                                    |
|       | dann gemeinsam `DATENREGELN.md`                       |                                                    |
|       | ausfüllen                                             |                                                    |

Shell im Container, statt `kuerzel` Ihr Kürzel (`AUTOR=kuerzel just
team-shell team-dev:0.4`):

```bash
docker run -it --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 -e AUTOR=kuerzel --mount "type=bind,src=.,target=/work" -w /work/team team-dev:0.4
```

Podman ohne root: `--userns=keep-id` nach `podman run`, das Image arbeitet als
Benutzer `kurs`.

A4.3 und A4.4 in der Shell:

```bash
dvc remote add -d minio s3://dvc/team
dvc remote modify minio endpointurl http://host.docker.internal:9000
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
dvc repro
git add .
git commit -m "Team: Remote MinIO und protokoll"
dvc push
git clone /work /tmp/kollegin
cd /tmp/kollegin/team
dvc pull
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
dvc pull
dvc status
cd /work/team
```

## Abgabe

Eine Person pro Team bis 23:59, unter *Aufgaben*.

- [ ] `team/DATENREGELN.md` (aus `vorlage/DATENREGELN.md`)
- [ ] `team/.dvc/config`
- [ ] `team/pipeline.py`
- [ ] Screenshot des Laufs in MLflow mit den Tags
- [ ] KI-Nutzung (ob und wofür)

Vorher prüfen:

- [ ] `__version__` ist `0.6.0`
- [ ] `.dvc/config.local` ist **nicht** dabei, in `DATENREGELN.md` steht kein
      Passwort, nur `<passwort>`
- [ ] `dvc push` meldete `3 files pushed`, der Klon holte drei Dateien
- [ ] Der Lauf trägt `git_commit`, `daten_md5`, `zweck` = `dvc` und `autor`
- [ ] `DATENREGELN.md` nennt mindestens drei typische Fehler mit Folge und
      Gegenmittel und sagt, wie Sie einen alten Lauf wiederherstellen

Weitere Meldungen und Lösungen: [`vorlage/ANLEITUNG.md`](vorlage/ANLEITUNG.md),
Abschnitt *Wenn es hakt*.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
