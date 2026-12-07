"""Pipeline Strombedarf: Netzlast in Deutschland für jede Stunde vorhersagen.

Aufruf im Team-Image von Tag 4 (im Ordner mit dieser Datei):
docker run --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 --mount "type=bind,src=.,target=/work" team-dev:0.2 python pipeline.py
"""

# AUFGABE Tag 9 A4.2: hier import yaml ergänzen
from datetime import UTC, datetime
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_percentage_error, root_mean_squared_error

import argparse
import hashlib
import itertools
import json
import mlflow
import mlflow.sklearn
import numpy as np
import os
import pandas as pd
import pickle
import platform
import requests
import sklearn
import time
import yaml

__version__ = "0.5.0"  # AUFGABE Tag 9 A4.2: auf "0.5.0" setzen. AUFGABE Tag 10 A4.2: danach auf "0.6.0". AUFGABE A6 (Thema 2): nach den ruff-Befunden auf "0.6.1"
EXPERIMENT = "team-strombedarf"
TEAM = "strombedarf"  # Konvention: Pflicht-Tag team
# NEU an Tag 7: Raster für die Hyperparameter-Suche, jede Kombination wird ein Kindlauf
RASTER = {"learning_rate": [0.05, 0.1, 0.2], "max_iter": [100, 300]}
ZIEL = "modell_mape"  # nach dieser Kennzahl wählt die Suche, kleiner ist besser
# NEU an Tag 8: Name in der Model Registry, Einstellungen des Modells für den Einzellauf, Freigabekriterium
MODELL = "strombedarf-last"
PARAMETER = {}  # für die zweite Version: die beste Kombination aus der Suche von Tag 7
KLEINER_IST_BESSER = True
VERGLEICH = "naiv_mape"  # die einfache Prognose, die der challenger schlagen muss
MINDESTENS_BESSER = 0.01  # der challenger muss um mindestens 1 % besser sein als der champion, siehe FREIGABE.md
DEFAULT_DATA_PATH = f"data/{MODELL}.parquet"
DEFAULT_CONFIG_FILE = "params.yaml"
datastore = ""
EINSTELLUNGEN = ""

# Alle Einstellungen an einer Stelle. Fester Zeitraum statt „die letzten 104 Wochen“.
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
    df.to_parquet(datastore)
    return pd.read_parquet(datastore), datenstand


def vorbereiten(daten):
    """Merkmale aus Uhrzeit, Kalender, Temperatur und früherer Last. Die letzten Wochen sind Test."""
    df = daten.copy()
    lokal = df.index.tz_convert("Europe/Berlin")
    df["stunde"] = lokal.hour
    df["wochentag"] = lokal.dayofweek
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

def einstellungen_lesen(config_file):
    print(f"thisisourconfigfile: {config_file}")
    with open(config_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    print(data)


def trainieren(teile, **parameter):
    """Trainiert ein Modell. parameter überschreibt einzelne Einstellungen, etwa bei der Suche."""
    # AUFGABE Tag 9 A4.2: Damit die Werte aus params.yaml ankommen, learning_rate und max_iter aus EINSTELLUNGEN lesen,
    # z. B. .
    # Hinweis: Ohne DVC-Stufe stehen die beiden Werte nicht in EINSTELLUNGEN, sie brauchen dort dann einen Standardwert.

    modell = HistGradientBoostingRegressor(learning_rate=EINSTELLUNGEN["learning_rate"], max_iter=..., random_state=EINSTELLUNGEN["seed"])
    modell.set_params(**parameter)
    modell.fit(teile["X_train"], teile["y_train"])
    return modell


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


def speichern(modell, metadaten, ziel="models"):
    """Speichert Modell und Metadaten nebeneinander im Ordner models."""
    os.makedirs(ziel, exist_ok=True)
    with open(os.path.join(ziel, "modell.pkl"), "wb") as f:
        pickle.dump(modell, f)
    with open(os.path.join(ziel, "modell.json"), "w", encoding="utf-8") as f:
        json.dump(metadaten, f, indent=2, ensure_ascii=False)


# AUFGABE Tag 9 A4.2: vor main() die Konstanten ROH und TEILE und die drei Funktionen
# holen(), stufe_vorbereiten() und stufe_trainieren() einfügen. Code: Branch lab09, team/vorlage/ANLEITUNG.md, Abschnitt 2.
# holen() legt die Rohdaten in daten/roh.parquet ab, stufe_vorbereiten() schreibt daten/teile.pkl,
# stufe_trainieren() liest params.yaml und schreibt models/dvc-modell.pkl und metriken.json.

# AUFGABE Tag 10 A4.2: vor main() die Funktion protokoll(autor) einfügen (Code: Branch lab10, team/vorlage/ANLEITUNG.md, Abschnitt 2).
# Sie hält den committeten und gepushten Stand als Lauf in MLflow fest (Tags git_commit, daten_md5).


def main():
    parser = argparse.ArgumentParser(description="Team-Pipeline: ein Lauf oder eine Hyperparameter-Suche.")
    parser.add_argument("--suche", action="store_true", help="Suche mit einem Kindlauf pro Kombination aus RASTER")
    parser.add_argument("--config", action="store_true", help="Suche mit einem Kindlauf pro Kombination aus RASTER")
    parser.add_argument("--freigabe", action="store_true", help="NEU an Tag 8: champion und challenger vergleichen")
    parser.add_argument(
        "--autor", default=os.environ.get("AUTOR", "unbekannt"), help="Kürzel der Person, die den Lauf startet"
    )
    parser.add_argument("--datastore", action="store_true", default=DEFAULT_DATA_PATH, help="Data Storage Location")
    # AUFGABE Tag 9 A4.2: hier die Optionen --holen und --stufe {vorbereiten,trainieren} ergänzen (Branch lab09: team/vorlage/ANLEITUNG.md)
    # AUFGABE Tag 10 A4.2: hier die Option --protokoll ergänzen (action="store_true")
    args = parser.parse_args()
    # AUFGABE Tag 10 A4.2: hier bei --protokoll protokoll(args.autor) aufrufen und return
    global datastore
    print(DEFAULT_CONFIG_FILE) #debug
    DEFAULT_DATA_PATH

    if not args.datastore:
        datastore = DEFAULT_DATA_PATH
    else:
        datastore = args.datastore

    if not args.config:
        EINSTELLUNGEN = einstellungen_lesen(DEFAULT_CONFIG_FILE)
    else:
        EINSTELLUNGEN = einstellungen_lesen(args.config)


    # AUFGABE Tag 9 A4.2: hier je nach --holen bzw. --stufe holen(), stufe_vorbereiten() oder stufe_trainieren() aufrufen und return
    if args.freigabe:
        freigabe()
        return
    zweck = "suche" if args.suche else "einzellauf"
    mlflow.set_experiment(EXPERIMENT)
    # NEU an Tag 7: Autologging, das Modell loggen wir weiter selbst
    mlflow.sklearn.autolog(log_models=False)
    # NEU an Tag 7: Laufname und Pflicht-Tags nach unserer Konvention
    with mlflow.start_run(run_name=f"{datetime.now():%Y-%m-%d} {zweck}"):
        mlflow.set_tags({"team": TEAM, "autor": args.autor, "zweck": zweck})
        if args.suche:
            suche()
        else:
            lauf()


def suche():
    """NEU an Tag 7: Hyperparameter-Suche. Elternlauf mit einem Kindlauf pro Kombination."""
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
    # NEU an Tag 8: gleich registrieren, jeder Einzellauf wird eine neue Version
    info = mlflow.sklearn.log_model(
        modell, name="modell", serialization_format="cloudpickle", registered_model_name=MODELL
    )
    als_challenger(info.registered_model_version, metadaten)


def als_challenger(version, metadaten):
    """NEU an Tag 8: neue Version beschreiben und als challenger markieren."""
    client = MlflowClient()
    parameter = metadaten["parameter"] or "Standard"
    client.update_model_version(
        MODELL, version, description=f"Parameter {parameter}. {ZIEL} auf dem Test: {metadaten['kennzahlen'][ZIEL]}"
    )
    client.set_model_version_tag(MODELL, version, "code", metadaten["code"])
    client.set_model_version_tag(MODELL, version, "daten_sha256", metadaten["daten"]["sha256"])
    client.set_registered_model_alias(MODELL, "challenger", version)
    print(f"Version {version} von {MODELL} ist jetzt challenger")


def freigabe():
    """NEU an Tag 8: champion und challenger auf demselben Testteil bewerten.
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
