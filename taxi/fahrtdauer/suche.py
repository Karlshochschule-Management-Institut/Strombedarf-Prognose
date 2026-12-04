"""Hyperparameter-Suche: ein Elternlauf, darunter ein Kindlauf pro Kombination.

Aufruf: python -m fahrtdauer.suche --monat 2024-01

Die Daten werden in drei Teile geteilt:
  Training (60 %)    damit lernt jede Kombination
  Validierung (20 %) damit vergleichen wir die Kombinationen
  Test (20 %)        fassen wir erst ganz am Ende an, für die beste Kombination
Der Testteil ist derselbe wie in pipeline.py. So ist das Ergebnis mit den Einzelläufen vergleichbar.
"""

import argparse
import itertools
import os

import mlflow
import mlflow.sklearn
from sklearn.model_selection import train_test_split

from fahrtdauer import __version__
from fahrtdauer.daten import bereinigen, laden
from fahrtdauer.merkmale import merkmale
from fahrtdauer.pipeline import EINSTELLUNGEN
from fahrtdauer.training import aufteilen, modell_bauen, rmse

# Das Raster: jede Anzahl Bäume mit jeder Tiefe, also 3 mal 3 = 9 Kombinationen
RASTER = {"n_estimators": [10, 30, 60], "max_depth": [10, 15, 20]}


def main():
    parser = argparse.ArgumentParser(description="Sucht die beste Kombination aus Bäumen und Tiefe.")
    parser.add_argument("--monat", default=os.environ.get("MONAT", "2024-01"), help="Datenmonat, zum Beispiel 2024-01")
    args = parser.parse_args()

    df, datenstand = laden(args.monat)
    print(f"Daten {args.monat}: {datenstand['fahrten']} Fahrten")
    df = bereinigen(df)
    X = merkmale(df)
    y = df["duration"].values
    # derselbe Testteil wie in pipeline.py, der Rest wird noch einmal geteilt
    X_rest, X_test, y_rest, y_test = aufteilen(X, y, EINSTELLUNGEN)
    X_train, X_val, y_train, y_val = train_test_split(
        X_rest, y_rest, test_size=0.25, random_state=EINSTELLUNGEN["seed"]
    )

    mlflow.set_experiment("taxi-fahrtdauer")
    mlflow.sklearn.autolog(log_models=False)
    # der Elternlauf, er hält die ganze Suche zusammen
    with mlflow.start_run(run_name=f"suche {args.monat}"):
        mlflow.set_tags({"zweck": "suche", "code": __version__, "daten_sha256": datenstand["sha256"]})
        mlflow.log_param("monat", args.monat)
        ergebnisse = []
        for baeume, tiefe in itertools.product(RASTER["n_estimators"], RASTER["max_depth"]):
            einstellungen = dict(EINSTELLUNGEN, n_estimators=baeume, max_depth=tiefe)
            # ein Kindlauf pro Kombination, nested=True hängt ihn unter den Elternlauf
            with mlflow.start_run(run_name=f"{baeume} Bäume, Tiefe {tiefe}", nested=True):
                mlflow.set_tag("zweck", "suche")
                mlflow.log_params(einstellungen)
                modell = modell_bauen(einstellungen)
                modell.fit(X_train, y_train)
                wert = rmse(modell, X_val, y_val)
                mlflow.log_metric("val_rmse_minuten", wert)
            print(f"{baeume:>3} Bäume, Tiefe {tiefe}: RMSE Validierung {wert:.4f}")
            ergebnisse.append((wert, baeume, tiefe))

        bester_wert, baeume, tiefe = min(ergebnisse)
        print(f"Beste Kombination: {baeume} Bäume, Tiefe {tiefe}")
        # Die beste Kombination noch einmal auf Training und Validierung zusammen lernen,
        # erst jetzt kommt der Testteil dran. Autolog schreibt ihre Einstellungen in den Elternlauf.
        modell = modell_bauen(dict(EINSTELLUNGEN, n_estimators=baeume, max_depth=tiefe))
        modell.fit(X_rest, y_rest)
        test = rmse(modell, X_test, y_test)
        mlflow.log_metric("val_rmse_minuten", bester_wert)
        mlflow.log_metric("rmse_minuten", test)
        print(f"RMSE Test: {test:.4f} Minuten")


if __name__ == "__main__":
    main()
