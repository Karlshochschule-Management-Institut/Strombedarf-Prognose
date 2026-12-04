"""Vorhersage für eine neue Fahrt. Braucht nur das Modell und den Merkmal-Code.

Aufruf: python -m fahrtdauer.vorhersage --modell models/taxi_pipeline_2024-01.pkl
"""

import argparse
import json
import pickle

import pandas as pd

from fahrtdauer.merkmale import merkmale

# Die Fahrt aus dem kurzen Test von Tag 2
NEUE_FAHRT = {"PULocationID": 74, "DOLocationID": 75, "trip_distance": 2.5, "passenger_count": 1}


def main():
    parser = argparse.ArgumentParser(description="Sagt die Dauer einer Beispielfahrt vorher.")
    parser.add_argument("--modell", default="models/taxi_pipeline_2024-01.pkl", help="Pfad zur .pkl-Datei")
    args = parser.parse_args()

    with open(args.modell, "rb") as f:
        modell = pickle.load(f)
    with open(args.modell.replace(".pkl", ".json"), encoding="utf-8") as f:
        metadaten = json.load(f)

    X = merkmale(pd.DataFrame([NEUE_FAHRT]))
    dauer = modell.predict(X)[0]
    print(f"Modell: Daten {metadaten['daten']['monat']}, Code {metadaten['code']}, RMSE {metadaten['rmse_minuten']}")
    print(f"Vorhergesagte Fahrtdauer: {dauer:.1f} Minuten")


if __name__ == "__main__":
    main()
