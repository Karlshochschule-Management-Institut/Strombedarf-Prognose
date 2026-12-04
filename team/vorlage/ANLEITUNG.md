> **Hinweis zum gemeinsamen Repo:** `lab4/team` ist hier der Ordner `team/`,
> `lab9/team` bzw. `lab9/team/vorlage` ist `team/vorlage/`. `docker`-Befehle im
> Wurzelordner `mlops-kurs` starten (`-w /work/team`), statt `git init` +
> `dvc init` nur `dvc init --subdir`. Details:
> `aufgaben/2026-12-03_tag09_dvc-i/02_gruppenarbeit_team-dvc.md`.

# Team-Pipeline: Daten versionieren mit DVC (Gruppenarbeit Tag 9)

Sie arbeiten im Ordner `lab4/team`, wie an den letzten Tagen. Dort liegen
`Dockerfile`, `requirements.txt`, `pipeline.py` (Version 0.4.0 mit Registry),
`KONVENTION.md` und `FREIGABE.md`. Eine Person teilt den Bildschirm, bei ihr
laufen die Befehle. Wechseln Sie nach jedem Schritt, wer tippt: Wer teilt, gibt
in Teams oben über **Steuerung übergeben** die Maus an die nächste Person ab. So
arbeiten alle einmal selbst.

Zeitplan: 13:00 Image und Code, 13:30 DVC einrichten und Rohdaten versionieren,
13:50 Pipeline mit zwei Stufen, eine Einstellung ändern, 14:30 Ende. Eine Person
pro Team lädt bis 23:59 dvc.yaml, params.yaml, dvc.lock, pipeline.py und einen
Screenshot von `dvc dag` und `dvc metrics diff` in ihre Selbstlernaufgabe hoch.
Ein Plenum gibt es nicht, besprochen wird am Freitag früh. **Um 14:30** stellt
die Person, die geteilt hat, `dvc.yaml` und `params.yaml` in Ihren Team-Chat:
Alle brauchen sie für Teil 2 der Selbstlernzeit.

## 1. Image mit Git und DVC (10 Minuten)

Kopieren Sie im Finder, Explorer oder Dateimanager `Dockerfile` und
`requirements.txt` aus `lab9/team` nach `lab4/team` und ersetzen Sie die alten.
Neu sind Git und DVC. Dann im Terminal von VS Code im Ordner `lab4/team`:

```
docker build -t team-dev:0.3 .
```

Kopieren Sie außerdem die drei Dateien aus `lab9/team/vorlage` nach `lab4/team`:
`dvc.yaml`, `params.yaml` und `gitignore.txt`. Aus `gitignore.txt` wird gleich
in der Shell `.gitignore`.

## 2. Zwei Stufen im Code (20 Minuten)

Die Pipeline bekommt drei neue Funktionen und zwei neue Optionen. Oben bei den
Imports `import yaml` ergänzen, `__version__` auf `"0.5.0"`. Vor `def main():`
einfügen:

```python
# NEU an Tag 9: zwei Stufen für die DVC-Pipeline
ROH = "daten/roh.parquet"  # Wartung: "daten/CMAPSSData.zip"
TEILE = "daten/teile.pkl"  # Ergebnis der Stufe vorbereiten


def holen():
    """Rohdaten einmal holen und als Datei ablegen. Danach: dvc add mit dem Pfad aus ROH"""
    daten, datenstand = laden()
    os.makedirs("daten", exist_ok=True)
    daten.to_parquet(ROH)  # Wartung: diese Zeile weglassen, laden() legt das ZIP selbst ab
    print(f"Rohdaten in {ROH}")


def stufe_vorbereiten():
    """DVC-Stufe vorbereiten. Liest die Rohdaten, schreibt die Teile für das Training."""
    daten = pd.read_parquet(ROH)  # Wartung: daten, _ = laden()
    teile = vorbereiten(daten)
    with open(TEILE, "wb") as f:
        pickle.dump(teile, f)
    print(f"Vorbereitet: {len(teile['X_train'])} Zeilen Training, {len(teile['X_test'])} Zeilen Test")


def stufe_trainieren():
    """DVC-Stufe trainieren. Einstellungen aus params.yaml, Kennzahlen nach metriken.json."""
    with open("params.yaml", encoding="utf-8") as f:
        parameter = yaml.safe_load(f)["trainieren"] or {}
    with open(TEILE, "rb") as f:
        teile = pickle.load(f)
    EINSTELLUNGEN.update(parameter)  # die Werte aus params.yaml gelten für diesen Lauf
    modell = trainieren(teile)
    kennzahlen = {k: round(float(v), 4) for k, v in bewerten(modell, teile).items()}
    os.makedirs("models", exist_ok=True)
    with open("models/dvc-modell.pkl", "wb") as f:
        pickle.dump(modell, f)
    with open("metriken.json", "w", encoding="utf-8") as f:
        json.dump(kennzahlen, f, indent=2)
    print(parameter, kennzahlen)
```

In `main` nach der Zeile mit `--autor`:

```python
    parser.add_argument("--holen", action="store_true", help="NEU an Tag 9: nur die Rohdaten holen")
    parser.add_argument("--stufe", choices=["vorbereiten", "trainieren"], help="NEU an Tag 9: eine Stufe der DVC-Pipeline")
```

und direkt nach `args = parser.parse_args()`:

```python
    if args.holen:
        holen()
        return
    if args.stufe == "vorbereiten":
        stufe_vorbereiten()
        return
    if args.stufe == "trainieren":
        stufe_trainieren()
        return
```

Damit die Werte aus `params.yaml` ankommen, muss `trainieren` die Einstellungen
des Modells aus `EINSTELLUNGEN` lesen, zum Beispiel:

```python
HistGradientBoostingRegressor(learning_rate=EINSTELLUNGEN["learning_rate"], max_iter=EINSTELLUNGEN["max_iter"], random_state=EINSTELLUNGEN["seed"])
```

Steht bei Ihnen dort noch eine feste Zahl, ersetzen Sie sie so. Speichern. Die
Stufen nutzen kein MLflow, das verbinden wir an Tag 10.

## 3. DVC einrichten und Rohdaten versionieren (20 Minuten)

Die Shell im Container starten. Ihr Ordner erscheint als `/work`:

```
docker run -it --rm --mount "type=bind,src=.,target=/work" team-dev:0.3 bash
```

Dann dort:

```
mv gitignore.txt .gitignore
git init
dvc init
python pipeline.py --holen
dvc add daten/roh.parquet
git add .
git commit -m "Start mit DVC"
```

Wartung: `dvc add daten/CMAPSSData.zip`. Wichtig ist die Reihenfolge: erst
`dvc add`, dann `git add .`. Sonst landen die Rohdaten in Git. Die neue
`.gitignore` hält außerdem `models/` und `notebooks/daten/` aus Git heraus, dort
liegen Modelle und die entpackten Daten von Tag 4.

Strombedarf: `--holen` dauert knapp drei Minuten. Danach braucht `dvc repro` nur
noch Sekunden, weil die Rohdaten als Datei vorliegen. GitHub-Issues: Nur
`--holen` fragt GitHub, danach arbeiten die Stufen ohne Internet.

Passen Sie jetzt `dvc.yaml` an, falls Ihre Rohdaten anders heißen, und
`params.yaml` an Ihr Projekt:

| Projekt | Rohdaten | `params.yaml`, Abschnitt `trainieren` | Kennzahl |
| --- | --- | --- | --- |
| Strombedarf | `daten/roh.parquet` | `learning_rate: 0.1`, | `modell_mape`, |
| | | `max_iter: 100` | kleiner ist besser |
| GitHub-Issues | `daten/roh.parquet` | `logisticregression__C: 1.0` | `modell_makro_f1`, |
| | | | größer ist besser |
| Predictive | `daten/CMAPSSData.zip` | `n_estimators: 100`, | `modell_rmse_zyklen`, |
| Maintenance | | `max_depth: null` | kleiner ist |
| | | | besser |

## 4. Pipeline laufen lassen und eine Einstellung ändern (25 Minuten)

```
dvc repro
dvc repro
dvc dag
git add .
git commit -m "Pipeline vorbereiten und trainieren"
```

Dann in `params.yaml` die Einstellung Ihrer Version 2 von gestern eintragen,
speichern, und:

```
dvc params diff
dvc repro
dvc metrics diff
```

Nur `trainieren` darf neu laufen. Machen Sie jetzt den Screenshot von `dvc dag`
und `dvc metrics diff` für die Abgabe. Erst danach entscheiden: Behalten
(`git add .` und `git commit`) oder zurück (`git checkout params.yaml`, dann
`dvc repro`). `dvc metrics diff` zeigt den Test und dient zur Kontrolle: Wählen
Sie nicht jedes Mal neu nach dem Test aus, sonst passt sich die Einstellung dem
Test an. Ein kleiner Unterschied kann Zufall sein, wie beim Taxi an Tag 7
gemessen. Im Zweifel zwei, drei Seeds probieren und sonst nach Größe und Dauer
entscheiden.

## 5. Abgabe

Eine Person pro Team lädt unter Aufgaben hoch: `dvc.yaml`, `params.yaml`,
`dvc.lock`, `pipeline.py` und einen Screenshot mit der Ausgabe von `dvc dag` und
`dvc metrics diff`.

## Wenn es hakt

| Meldung | Lösung |
| --- | --- |
| `you are not inside of a DVC repository` | `dvc init` fehlt, oder die Shell |
| | läuft nicht im Ordner `lab4/team` |
| `'./dvc.yaml' validation failed` | Einrückung prüfen: jede Ebene zwei |
| oder `is invalid` | Leerzeichen mehr, keine Tabs |
| `name 'yaml' is not defined` | Oben fehlt `import yaml` |
| `dvc: command not found` | Altes Image oder nicht im Container. |
| | `docker build -t team-dev:0.3 .` und die Shell |
| | mit `team-dev:0.3` starten |
| `output 'daten/roh.parquet' is already tracked by SCM` | Die Rohdaten sind schon in Git. |
| | `git rm -r --cached daten/roh.parquet`, |
| | `git commit -m "Rohdaten aus Git"`, |
| | dann `dvc add` |
| Beide Stufen laufen neu, obwohl nur | `pipeline.py` wurde auch geändert, |
| `params.yaml` geändert wurde | sie steht in beiden Stufen unter |
| | deps. So soll es sein |
| GitHub-Issues: `403` oder | Nur `--holen` fragt GitHub. Eine |
| `rate limit` | Minute warten. Danach arbeiten die |
| | Stufen ohne Internet |
| `Unable to acquire lock` | Vor allem unter Windows möglich: |
| | `dvc config --local core.hardlink_lock true`, |
| | dann noch einmal |
