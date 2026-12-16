"""Pipeline Strombedarf: Netzlast in Deutschland für jede Stunde vorhersagen.

Aufruf im Team-Image (im Ordner mit dieser Datei):
docker run --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 -e AUTOR=kuerzel --mount "type=bind,src=.,target=/work" -w /work/team shango-dvc:1 python pipeline.py
"""

import argparse
import hashlib
import itertools
import json
import os
import pickle
import platform
import subprocess
import time
from datetime import UTC, datetime

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import requests
import sklearn
import yaml
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_percentage_error, root_mean_squared_error

__version__ = "0.6.0"
EXPERIMENT = "team-strombedarf"
TEAM = "strombedarf"  # Konvention: Pflicht-Tag team
# Raster für die Hyperparameter-Suche, jede Kombination wird ein Kindlauf
RASTER = {"learning_rate": [0.05, 0.1, 0.2], "max_iter": [100, 300]}
ZIEL = "modell_mape"  # nach dieser Kennzahl wählt die Suche, kleiner ist besser
# Name in der Model Registry, Einstellungen des Modells für den Einzellauf, Freigabekriterium
MODELL = "strombedarf-last"
PARAMETER = {}  # für die zweite Version: die beste Kombination aus der Suche
KLEINER_IST_BESSER = True
VERGLEICH = "naiv_mape"  # die einfache Prognose, die der challenger schlagen muss
MINDESTENS_BESSER = 0.01  # der challenger muss um mindestens 1 % besser sein als der champion, siehe FREIGABE.md
DEFAULT_CONFIG_FILE = "params.yaml"

# Dateien der DVC-Stufen
ROH = "daten/roh.parquet"  # Stufe holen
TEILE = "daten/teile.pkl"  # Stufe vorbereiten
MODELL_DVC = "models/dvc-modell.pkl"  # Stufe trainieren
METRIKEN = "metriken.json"  # Stufe trainieren
DEFAULT_DATA_PATH = ROH
datastore = DEFAULT_DATA_PATH

# Standardwerte für Import und Tests. main() liest params.yaml darüber.
EINSTELLUNGEN = {
    "seed": 42,
    "daten_von": "2024-11-04",
    "daten_bis": "2026-11-02",
    "test_wochen": 8,
    "staedte": {
        "Hamburg": [53.55, 9.99],
        "Berlin": [52.52, 13.40],
        "Köln": [50.94, 6.96],
        "Frankfurt": [50.11, 8.68],
        "München": [48.14, 11.58],
    },
    "learning_rate": 0.1,
    "max_iter": 100,
}
MERKMALE = ["stunde", "wochentag", "monat", "temperatur", "last_vor_2_tagen", "last_vor_1_woche"]
SMARD = "https://www.smard.de/app/chart_data/410/DE"


def pruefsumme(df):
    """Prüfsumme einer Tabelle. Gleiche Daten ergeben immer dieselbe Zeichenkette."""
    werte = pd.util.hash_pandas_object(df, index=True).values
    return hashlib.sha256(werte.tobytes()).hexdigest()


def json_holen(url, params=None, versuche=3):
    """Holt JSON von einer Web-Schnittstelle. Bei Serverfehlern bis zu drei Versuche."""
    for versuch in range(1, versuche + 1):
        antwort = requests.get(url, params=params, timeout=120)
        if antwort.status_code < 500:
            break
        print(f"Serverfehler {antwort.status_code} bei {url}, Versuch {versuch} von {versuche}")
        time.sleep(10 * versuch)
    antwort.raise_for_status()
    return antwort.json()


def einstellungen_lesen(config_file=DEFAULT_CONFIG_FILE):
    """Liest params.yaml. Der Abschnitt trainieren wird flach übernommen, damit learning_rate und max_iter in EINSTELLUNGEN stehen."""
    if not os.path.exists(config_file):
        print(f"{config_file} fehlt, es gelten die Standardwerte")
        return {}
    with open(config_file, encoding="utf-8") as f:
        daten = yaml.safe_load(f)
    trainieren = daten.pop("trainieren", {})
    return daten | trainieren


# | Nr. | Schritt                         | Eingang                              | Ausgang                           | Pakete       | Dauer etwa       |
# |-----|---------------------------------|--------------------------------------|-----------------------------------|--------------|------------------|
# | 1   | laden()                         | daten Quelle, SMARD                  | Tuple (pd.DataFrame, dict)        | pandas       | ????    Sekunden |
# |     |                                 |                                      |                                   | requests     |                  |
def laden():
    """Netzlast von SMARD und Temperatur vom DWD (über Bright Sky) für den festen Zeitraum."""
    von = pd.Timestamp(EINSTELLUNGEN["daten_von"], tz="Europe/Berlin")
    bis = pd.Timestamp(EINSTELLUNGEN["daten_bis"], tz="Europe/Berlin")
    pakete = json_holen(f"{SMARD}/index_hour.json")["timestamps"]
    woche_ms = 7 * 24 * 3600 * 1000
    pakete = [ts for ts in pakete if ts + woche_ms > von.value // 10**6 and ts < bis.value // 10**6]

    teile = []
    for ts in pakete:
        serie = json_holen(f"{SMARD}/410_DE_hour_{ts}.json")["series"]
        teile.append(pd.DataFrame(serie, columns=["zeit", "last_mwh"]))
    last = pd.concat(teile)
    last["zeit"] = pd.to_datetime(last["zeit"], unit="ms", utc=True)
    last = last.dropna().drop_duplicates("zeit").set_index("zeit").sort_index()
    last = last[(last.index >= von) & (last.index < bis)]

    # Bright Sky in Stücken von 180 Tagen abfragen: Zwei Jahre am Stück lehnt der Server manchmal ab.
    starts = pd.date_range(EINSTELLUNGEN["daten_von"], EINSTELLUNGEN["daten_bis"], freq="180D")
    grenzen = [d.strftime("%Y-%m-%d") for d in starts if d < pd.Timestamp(EINSTELLUNGEN["daten_bis"])]
    grenzen.append(EINSTELLUNGEN["daten_bis"])

    temps = []
    for stadt, (lat, lon) in EINSTELLUNGEN["staedte"].items():
        stuecke = []
        for anfang, ende in zip(grenzen[:-1], grenzen[1:]):
            antwort = json_holen(
                "https://api.brightsky.dev/weather",
                params={"lat": lat, "lon": lon, "date": anfang, "last_date": ende},
            )
            stuecke.append(pd.DataFrame(antwort["weather"])[["timestamp", "temperature"]])
        t = pd.concat(stuecke)
        t["zeit"] = pd.to_datetime(t["timestamp"], utc=True)
        temps.append(t.drop_duplicates("zeit").set_index("zeit")["temperature"].rename(stadt))
    temperatur = pd.concat(temps, axis=1).mean(axis=1).rename("temperatur")

    df = last.join(temperatur, how="inner")
    datenstand = {
        "quelle": "Bundesnetzagentur | SMARD.de (CC BY 4.0), DWD über Bright Sky",
        "von": EINSTELLUNGEN["daten_von"],
        "bis": EINSTELLUNGEN["daten_bis"],
        "stunden": len(df),
        "sha256": pruefsumme(df),
    }
    os.makedirs(os.path.dirname(datastore), exist_ok=True)
    df.to_parquet(datastore)
    return pd.read_parquet(datastore), datenstand


# AUFGABE A4.2: mindestens zwei Tests für vorbereiten in team/tests/ (Vorlage team/vorlage/test_pipeline.py)
# AUFGABE A4.4: Zusatz, auf eigenem Branch hier eine Zeile kaputt machen: wird team-test rot?
def vorbereiten(daten):
    """Merkmale aus Uhrzeit, Kalender, Temperatur und früherer Last. Die letzten Wochen sind Test."""
    df = daten.copy()
    lokal = df.index.tz_convert("Europe/Berlin")
    df["stunde"] = lokal.hour
    df["wochentag"] = lokal.day_of_week
    df["monat"] = lokal.month
    df["last_vor_2_tagen"] = df["last_mwh"].shift(48)
    df["last_vor_1_woche"] = df["last_mwh"].shift(168)
    df = df.dropna()

    grenze = df.index.max() - pd.DateOffset(weeks=EINSTELLUNGEN["test_wochen"])
    train, test = df[df.index <= grenze], df[df.index > grenze]
    return {
        "X_train": train[MERKMALE],
        "X_test": test[MERKMALE],
        "y_train": train["last_mwh"],
        "y_test": test["last_mwh"],
    }


# | Nr. | Schritt      | Eingang                                 | Ausgang       | Pakete | Dauer etwa     |
# | --- | ---          | ---                                     | ---           | ---    | ---            |
# | ??  | trainieren() | Split data (teile.pkl), model parametrs | Object: model | n/a    | ??? ~ Sekunden |
def trainieren(teile, **parameter):
    """Trainiert ein Modell. parameter überschreibt einzelne Einstellungen, etwa bei der Suche."""
    modell = HistGradientBoostingRegressor(
        learning_rate=EINSTELLUNGEN["learning_rate"],
        max_iter=EINSTELLUNGEN["max_iter"],
        random_state=EINSTELLUNGEN["seed"],
    )
    modell.set_params(**parameter)
    modell.fit(teile["X_train"], teile["y_train"])
    return modell


# | Nr. | Schritt                   | Eingang                                      | Ausgang                                                                                   | Pakete | Dauer etwa |
# |-----|---------------------      |----------------------------------------------|-------------------------------------------------------------------------------------------|--------|------------|
# | 3   | validierung(teile, daten) | teile: X_train, y_train                      | Dictionary: X_train, y_train, X_test, y_test (Trainings- und Validierungsdaten)           | pandas | Sekunden   |


def validierung(teile, daten):
    """Validierung für die Suche: die letzten Wochen der Trainingsdaten, zeitlich wie der Test.
    Nicht zufällige Stunden, sonst kennt das Modell den Tag davor und danach. Der Testteil bleibt unberührt."""
    X, y = teile["X_train"], teile["y_train"]
    grenze = X.index.max() - pd.DateOffset(weeks=EINSTELLUNGEN["test_wochen"])
    return {
        "X_train": X[X.index <= grenze],
        "y_train": y[y.index <= grenze],
        "X_test": X[X.index > grenze],
        "y_test": y[y.index > grenze],
    }


# | Nr. | Schritt                 | Eingang                                                              | Ausgang                                                                                 | Pakete
# |-----|------------------       |----------------------------------------------------------------------|-----------------------------------------------------------------------------------------|------------------------| Dauer etwa     |
# | 4   | bewerten(modell, teile) | modell: trained HistGradientBoostingRegressor; teile: X_test, y_test | Dictionary: modell_mape, naiv_mape, modell_rmse_mwh, naiv_rmse_mwh (Evaluation metrics) | scikit-learn, pandas   | ????Sekunden   |


def bewerten(modell, teile):
    """MAPE und RMSE für Modell und naive Prognose (Last vor einer Woche zur selben Stunde)."""
    y = teile["y_test"]
    pred = modell.predict(teile["X_test"])
    naiv = teile["X_test"]["last_vor_1_woche"]
    return {
        "modell_mape": mean_absolute_percentage_error(y, pred),
        "naiv_mape": mean_absolute_percentage_error(y, naiv),
        "modell_rmse_mwh": root_mean_squared_error(y, pred),
        "naiv_rmse_mwh": root_mean_squared_error(y, naiv),
    }


# | Nr. | Schritt                         | Eingang                                      | Ausgang                                                        | Pakete             | Dauer etwa |
# |-----|---------------------------------|----------------------------------------------|----------------------------------------------------------------|--------------------|------------|
# | 5   | speichern(modell, metadaten, ziel="models") | modell: trained HistGradientBoostingRegressor; metadaten: dict; ziel: Speicherverzeichnis | Dateien: models/modell.pkl (gespeichertes Modell), models/modell.json (Metadaten) | os, pickle, json   | Sekunden   |


def speichern(modell, metadaten, ziel="models"):
    """Speichert Modell und Metadaten nebeneinander im Ordner models."""
    os.makedirs(ziel, exist_ok=True)
    with open(os.path.join(ziel, "modell.pkl"), "wb") as f:
        pickle.dump(modell, f)
    with open(os.path.join(ziel, "modell.json"), "w", encoding="utf-8") as f:
        json.dump(metadaten, f, indent=2, ensure_ascii=False)


# DVC-Stufen: jede liest und schreibt nur die Dateien aus dvc.yaml
# | Nr. | Schritt | Eingang   | Ausgang                      | Pakete | Dauer etwa      |
# | --- | ---     | ---       | ---                          | ---    | ---             |
# | 2   | holen() | No Inputs | Action: displays information | n/a    | Same as laden() |
# | 2   | holen() | No Inputs | Action: calls laden()        | n/a    | Same as laden() |
def holen():
    """DVC-Stufe holen: Rohdaten für den Zeitraum aus params.yaml nach ROH."""
    _, datenstand = laden()
    print(f"Rohdaten: {datenstand['stunden']} Stunden nach {datastore}")


# | Nr. | Schritt              | Eingang                  | Ausgang                  | Pakete             | Dauer etwa |
# |-----|----------------------|--------------------------|--------------------------|--------------------|------------|
# | 7   | stufe_vorbereiten()  | File: daten/roh.parquet  | File: daten/teile.pkl    | pandas, pickle, os | ? Sekunden   |
def stufe_vorbereiten():
    """DVC-Stufe vorbereiten: Merkmale und Zeitsplit aus den Rohdaten, Ergebnis nach TEILE."""
    teile = vorbereiten(pd.read_parquet(ROH))
    os.makedirs(os.path.dirname(TEILE), exist_ok=True)
    with open(TEILE, "wb") as f:
        pickle.dump(teile, f)
    print(f"Vorbereitet: {len(teile['X_train'])} Trainings- und {len(teile['X_test'])} Testzeilen")


# | Nr. | Schritt             | Eingang                 | Ausgang                                             | Pakete                       | Dauer etwa |
# |-----|---------------------|-------------------------|-----------------------------------------------------|------------------------------|------------|
# | 8  | stufe_trainieren()  | File: daten/teile.pkl   | Files: models/dvc-modell.pkl, metriken.json          | scikit-learn, pickle, json, os | ??? Minuten |


def stufe_trainieren():
    """DVC-Stufe trainieren: Modell aus TEILE mit den Einstellungen aus params.yaml, Kennzahlen nach METRIKEN."""
    with open(TEILE, "rb") as f:
        teile = pickle.load(f)
    modell = trainieren(teile)
    kennzahlen = bewerten(modell, teile)
    os.makedirs(os.path.dirname(MODELL_DVC), exist_ok=True)
    with open(MODELL_DVC, "wb") as f:
        pickle.dump(modell, f)
    with open(METRIKEN, "w", encoding="utf-8") as f:
        json.dump({name: round(float(wert), 4) for name, wert in kennzahlen.items()}, f, indent=2)
    print(
        f"learning_rate={EINSTELLUNGEN['learning_rate']}, max_iter={EINSTELLUNGEN['max_iter']}: {ZIEL} {kennzahlen[ZIEL]:.4f}"
    )


# | Nr. | Schritt       | Eingang                         | Ausgang              | Pakete | Dauer etwa |
# |-----|---------------|-------------------------------- |----------------------|--------|------------|
# | 6   | dvc_md5(pfad) | pfad: DVC output path; dvc.lock | String: MD5 checksum | yaml   | ?? Sekunden   |
def dvc_md5(pfad):
    """Prüfsumme einer DVC-Ausgabe, aus dvc.lock gelesen."""
    with open("dvc.lock", encoding="utf-8") as f:
        lock = yaml.safe_load(f)
    for stufe in lock["stages"].values():
        for ausgabe in stufe.get("outs", []):
            if ausgabe["path"] == pfad:
                return ausgabe["md5"]
    raise KeyError(f"{pfad} steht nicht in dvc.lock. Erst dvc repro.")


# | Nr. | Schritt         | Eingang                              | Ausgang                                                  | Pakete                          | Dauer etwa |
# |-----|-----------------|--------------------------------------|---------------------------------------------------       |---------------------------      |------------|
# | 9  | protokoll        | autor                                | MLflow Run: tags, parameters, metrics, dvc.lock artifact | subprocess, yaml, mlflow, json  | Sekunden |


def protokoll(autor):
    """NEU an Tag 10: den committeten und gepushten Stand als Lauf in MLflow festhalten."""
    if subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip():
        print("Es gibt Änderungen ohne Commit. Erst git add und git commit, dann protokollieren.")
        return
    if subprocess.run(["dvc", "status", "--cloud", "--quiet"]).returncode != 0:
        print("Im Remote fehlen Daten. Erst dvc push, dann protokollieren.")
        return
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    daten_md5 = dvc_md5(ROH)
    with open(METRIKEN, encoding="utf-8") as f:
        kennzahlen = json.load(f)
    parameter = {"learning_rate": EINSTELLUNGEN["learning_rate"], "max_iter": EINSTELLUNGEN["max_iter"]}
    mlflow.set_experiment(EXPERIMENT)
    with mlflow.start_run(run_name=f"{datetime.now():%Y-%m-%d} dvc {commit[:7]}"):
        mlflow.set_tags(
            {
                "team": TEAM,
                "autor": autor,
                "zweck": "dvc",
                "code": __version__,
                "git_commit": commit,
                "daten_md5": daten_md5,
            }
        )
        mlflow.log_params(parameter)
        mlflow.log_metrics(kennzahlen)
        mlflow.log_artifact("dvc.lock")
    print(f"Lauf protokolliert: Commit {commit[:7]}, Daten {daten_md5[:8]}")


# | Nr. | Schritt         | Eingang               | Ausgang                             | Pakete                 | Dauer etwa           |
# | --- | ---             | ---                   | ---                                 | ---                    | ---                  |
# | 1   | main            | Parameter: suche      | Oblect: mlflow.ActiveRun            | mlflow.skleran, mlflow | SUM(Dauer Step 1-n)  |
# |     |                 | Parameter: freigabe   | function Call: holen()              |                        |                      |
# |     |                 | Parameter: autor      | function Call: stufe_vorbereiten()  |                        |                      |
# |     |                 | Parameter: config     | function Call: stufe_trainieren()   |                        |                      |
# |     |                 | Parameter: holen      | function Call: protokoll()          |                        |                      |
# |     |                 | Parameter: stufe      | function Call: freigabe()           |                        |                      |
# |     |                 | Parameter: protokoll  | function Call: suche()              |                        |                      |
# |     |                 |                       | function Call: lauf()               |                        |                      |
# |     |Next UP: holen() |                       |                                     |                        |                      |
def main():
    parser = argparse.ArgumentParser(
        description="Team-Pipeline: ein Lauf, eine Hyperparameter-Suche oder eine DVC-Stufe."
    )
    parser.add_argument("--suche", action="store_true", help="Suche mit einem Kindlauf pro Kombination aus RASTER")
    parser.add_argument("--freigabe", action="store_true", help="champion und challenger vergleichen")
    parser.add_argument(
        "--autor", default=os.environ.get("AUTOR", "unbekannt"), help="Kürzel der Person, die den Lauf startet"
    )
    parser.add_argument("--config", default=DEFAULT_CONFIG_FILE, help="Datei mit den Einstellungen")
    parser.add_argument("--holen", action="store_true", help="DVC-Stufe holen: Rohdaten laden")
    parser.add_argument("--stufe", choices=["vorbereiten", "trainieren"], help="eine DVC-Stufe ausführen")
    parser.add_argument("--protokoll", action="store_true", help="den committeten Stand in MLflow festhalten")
    args = parser.parse_args()
    EINSTELLUNGEN.update(einstellungen_lesen(args.config))

    if args.holen:
        holen()
        return
    if args.stufe == "vorbereiten":
        stufe_vorbereiten()
        return
    if args.stufe == "trainieren":
        stufe_trainieren()
        return
    if args.protokoll:
        protokoll(args.autor)
        return
    if args.freigabe:
        freigabe()
        return

    zweck = "suche" if args.suche else "einzellauf"
    mlflow.set_experiment(EXPERIMENT)
    # Autologging, das Modell loggen wir weiter selbst
    mlflow.sklearn.autolog(log_models=False)
    # Laufname und Pflicht-Tags nach unserer Konvention
    with mlflow.start_run(run_name=f"{datetime.now():%Y-%m-%d} {zweck}"):
        mlflow.set_tags({"team": TEAM, "autor": args.autor, "zweck": zweck})
        if args.suche:
            suche()
        else:
            lauf()


# | Nr. | Schritt | Eingang                         | Ausgang                                              | Pakete                         | Dauer etwa |
# |-----|---------|---------------------------------|------------------------------------------------------|--------------------------------|------------|
# | 10  | suche() | Data, RASTER, MLflow active run | Best hyperparameters and logged metrics; return: None | itertools, mlflow, pandas, scikit-learn | Minuten |


def suche():
    """Hyperparameter-Suche. Elternlauf mit einem Kindlauf pro Kombination."""
    daten, datenstand = laden()
    print("Datenstand:", datenstand)
    mlflow.set_tags({"code": __version__, "daten_sha256": datenstand["sha256"]})
    teile = vorbereiten(daten)
    val = validierung(teile, daten)
    ergebnisse = []
    for werte in itertools.product(*RASTER.values()):
        parameter = dict(zip(RASTER, werte))
        name = ", ".join(f"{k}={v}" for k, v in parameter.items())
        with mlflow.start_run(run_name=name, nested=True):
            mlflow.set_tags({"team": TEAM, "zweck": "suche"})
            modell = trainieren(val, **parameter)
            kennzahlen = bewerten(modell, val)
            mlflow.log_metrics({"val_" + k: float(v) for k, v in kennzahlen.items()})
        print(f"{name}: {ZIEL} Validierung {kennzahlen[ZIEL]:.4f}")
        ergebnisse.append((kennzahlen[ZIEL], parameter))
    bester_wert, beste = min(ergebnisse, key=lambda e: e[0])
    print("Beste Kombination:", beste)
    # die beste Kombination auf allen Trainingsdaten, erst jetzt kommt der Testteil dran
    modell = trainieren(teile, **beste)
    kennzahlen = bewerten(modell, teile)
    for name, wert in kennzahlen.items():
        print(f"{name}: {wert:.4f}")
    mlflow.log_metrics({k: float(v) for k, v in kennzahlen.items()})
    mlflow.log_metric("val_" + ZIEL, bester_wert)


# | Nr. | Schritt | Eingang                       | Ausgang                                                | Pakete                              | Dauer etwa |
# |-----|---------|-------------------------------|--------------------------------------------------------|-------------------------------------|------------|
# | 11  | lauf()  | Configuration, data, PARAMETER | Saved model, metadata, registered model; return: None | mlflow, sklearn, json, pickle, platform | ?? Minuten |
def lauf():
    daten, datenstand = laden()
    print("Datenstand:", datenstand)
    mlflow.log_params(EINSTELLUNGEN)
    mlflow.set_tags({"code": __version__, "daten_sha256": datenstand["sha256"]})
    teile = vorbereiten(daten)
    modell = trainieren(teile, **PARAMETER)
    kennzahlen = bewerten(modell, teile)
    for name, wert in kennzahlen.items():
        print(f"{name}: {wert:.4f}")
    mlflow.log_metrics({name: float(wert) for name, wert in kennzahlen.items()})

    metadaten = {
        "erstellt": datetime.now(UTC).isoformat(timespec="seconds"),
        "code": __version__,
        "daten": datenstand,
        "einstellungen": EINSTELLUNGEN,
        "parameter": PARAMETER,
        "kennzahlen": {name: round(float(wert), 4) for name, wert in kennzahlen.items()},
        "umgebung": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit-learn": sklearn.__version__,
            "prozessor": platform.machine(),
        },
    }
    speichern(modell, metadaten)
    print("Gespeichert: models/modell.pkl und models/modell.json")
    # Metadaten und Modell als Artefakte in MLflow
    mlflow.log_dict(metadaten, "metadaten.json")
    # gleich registrieren, jeder Einzellauf wird eine neue Version
    info = mlflow.sklearn.log_model(
        modell, name="modell", serialization_format="cloudpickle", registered_model_name=MODELL
    )
    als_challenger(info.registered_model_version, metadaten)


# | Nr. | Schritt                         | Eingang                   | Ausgang                                             | Pakete | Dauer etwa |
# |-----|---------------------------------|---------------------------|-----------------------------------------------------|--------|------------|
# | 12  | als_challenger(version, metadaten) | version, metadaten: dict | Updates model version, tags and challenger alias  | mlflow | Sekunden |


def als_challenger(version, metadaten):
    """Neue Version beschreiben und als challenger markieren."""
    client = MlflowClient()
    parameter = metadaten["parameter"] or "Standard"
    client.update_model_version(
        MODELL, version, description=f"Parameter {parameter}. {ZIEL} auf dem Test: {metadaten['kennzahlen'][ZIEL]}"
    )
    client.set_model_version_tag(MODELL, version, "code", metadaten["code"])
    client.set_model_version_tag(MODELL, version, "daten_sha256", metadaten["daten"]["sha256"])
    client.set_registered_model_alias(MODELL, "challenger", version)
    print(f"Version {version} von {MODELL} ist jetzt challenger")


# | Nr. | Schritt   | Eingang                         | Ausgang                                           | Pakete                  | Dauer etwa |
# |-----|-----------|---------------------------------|---------------------------------------------------|-------------------------|------------|
# | 13  | freigabe()| Champion and challenger versions | aktualisiert Vergleichsergebnisse: MAPE, Freigabeentscheidung (bestanden/nicht bestanden); MLflow-Tags an Challenger-Version | mlflow, scikit-learn, pandas | Minuten |


def freigabe():
    """champion und challenger auf demselben Testteil bewerten.
    Das Ergebnis kommt als Tags an den challenger. Den Alias champion setzt ein Mensch in der Oberfläche."""
    client = MlflowClient()
    versionen = {}
    for alias in ["champion", "challenger"]:
        try:
            versionen[alias] = client.get_model_version_by_alias(MODELL, alias)
        except MlflowException:
            print(f"Keine Version von {MODELL} hat den Alias {alias}. Erst den Alias vergeben, dann prüfen.")
            return
    if versionen["champion"].version == versionen["challenger"].version:
        print("champion und challenger sind dieselbe Version. Es gibt nichts zu vergleichen.")
        return
    daten, datenstand = laden()
    teile = vorbereiten(daten)
    werte = {}
    for alias, v in versionen.items():
        modell = mlflow.sklearn.load_model(f"models:/{MODELL}@{alias}")
        werte[alias] = bewerten(modell, teile)
        daten_gleich = (
            "gleiche Daten" if v.tags.get("daten_sha256") == datenstand["sha256"] else "beim Training andere Daten"
        )
        print(f"{alias:<10} Version {v.version}: {ZIEL} {werte[alias][ZIEL]:.4f} ({daten_gleich})")
    neu, alt, einfach = werte["challenger"][ZIEL], werte["champion"][ZIEL], werte["challenger"][VERGLEICH]
    if KLEINER_IST_BESSER:
        grenze = alt * (1 - MINDESTENS_BESSER)
        kriterien = {"besser als champion": neu <= grenze, f"besser als {VERGLEICH}": neu < einfach}
    else:
        grenze = alt * (1 + MINDESTENS_BESSER)
        kriterien = {"besser als champion": neu >= grenze, f"besser als {VERGLEICH}": neu > einfach}
    print(f"Grenze für den challenger: {grenze:.4f}, {VERGLEICH}: {einfach:.4f}")
    for name, ok in kriterien.items():
        print(f"  {name}: {'ja' if ok else 'nein'}")
    ergebnis = "bestanden" if all(kriterien.values()) else "nicht bestanden"
    print("Ergebnis:", ergebnis)
    v = versionen["challenger"].version
    client.set_model_version_tag(MODELL, v, "pruefung_" + ZIEL, f"{neu:.4f}")
    client.set_model_version_tag(MODELL, v, "pruefung_champion_" + ZIEL, f"{alt:.4f}")
    client.set_model_version_tag(MODELL, v, "pruefung_ergebnis", ergebnis)
    print(f"Tags an Version {v} geschrieben. Den Alias champion setzt ein Mensch in der Oberfläche.")


if __name__ == "__main__":
    main()
