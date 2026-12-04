"""DVC-Stufe trainieren: Modell aus den vorbereiteten Daten, Einstellungen aus params.yaml.

Aufruf: python -m fahrtdauer.stufe_trainieren (startet normalerweise dvc repro)
Liest:     daten/vorbereitet/fahrten.parquet und den Abschnitt trainieren in params.yaml
Schreibt:  models/modell.pkl und metriken.json
"""

import json
import os
import pickle

import pandas as pd
import yaml

from fahrtdauer.merkmale import merkmale
from fahrtdauer.training import aufteilen, modell_bauen, rmse

DATEN = "daten/vorbereitet/fahrten.parquet"
MODELL = "models/modell.pkl"
METRIKEN = "metriken.json"


def main():
    # Die Einstellungen stehen nicht mehr im Code, sondern in params.yaml. So sieht DVC jede Änderung.
    with open("params.yaml", encoding="utf-8") as f:
        einstellungen = yaml.safe_load(f)["trainieren"]
    df = pd.read_parquet(DATEN)
    X = merkmale(df)
    y = df["duration"].values
    X_train, X_test, y_train, y_test = aufteilen(X, y, einstellungen)

    modell = modell_bauen(einstellungen)
    modell.fit(X_train, y_train)
    ergebnis = rmse(modell, X_test, y_test)

    os.makedirs(os.path.dirname(MODELL), exist_ok=True)
    with open(MODELL, "wb") as f:
        pickle.dump(modell, f)
    with open(METRIKEN, "w", encoding="utf-8") as f:
        json.dump({"rmse_minuten": round(ergebnis, 4), "fahrten": len(df)}, f, indent=2)
    print(f"{einstellungen['n_estimators']} Bäume, Tiefe {einstellungen['max_depth']}: RMSE {ergebnis:.4f} Minuten")


if __name__ == "__main__":
    main()
