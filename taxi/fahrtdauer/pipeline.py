import argparse
import hashlib
import json
import os
import pickle
import platform
from datetime import datetime, timezone

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import sklearn

from fahrtdauer import __version__
from fahrtdauer.daten import bereinigen, laden
from fahrtdauer.einstellungen import einstellungen_lesen
from fahrtdauer.merkmale import merkmale
from fahrtdauer.registry import NAME, als_challenger  # für die Model Registry, ab Tag 8
from fahrtdauer.repository import get_last_commit
from fahrtdauer.training import aufteilen, modell_bauen, rmse


def speichern(modell, metadaten, ziel):
    """Speichert Modell und Metadaten nebeneinander."""
    os.makedirs(ziel, exist_ok=True)
    name = f"taxi_pipeline_{metadaten['daten']['monat']}"
    pfad = os.path.join(ziel, name + ".pkl")
    with open(pfad, "wb") as f:
        pickle.dump(modell, f)
    with open(os.path.join(ziel, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(metadaten, f, indent=2, ensure_ascii=False)
    return pfad


def datei_hashes(pfad):
    """MD5 und SHA-256 einer Datei, blockweise gelesen."""
    md5, sha256 = hashlib.md5(), hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            md5.update(block)
            sha256.update(block)
    return md5.hexdigest(), sha256.hexdigest()


def main():
    settings = einstellungen_lesen()

    parser = argparse.ArgumentParser(description="Trainiert das Fahrtdauer-Modell für einen Monat.")
    parser.add_argument("--monat", default=os.environ.get("MONAT", "2024-01"), help="Datenmonat, zum Beispiel 2024-01")
    parser.add_argument("--ziel", default="models", help="Ordner für Modell und Metadaten")
    parser.add_argument("--baeume", type=int, default=settings["trainieren"]["n_estimators"], help="Anzahl der Bäume")
    parser.add_argument(
        "--tiefe", type=int, default=settings["trainieren"]["max_depth"], help="maximale Tiefe der Bäume"
    )
    args = parser.parse_args()

    # Spätere Einträge überschreiben frühere (Dict-Merge mit |)
    einstellungen = dict(settings["trainieren"]) | {"n_estimators": args.baeume, "max_depth": args.tiefe}

    # alle Läufe landen im Experiment taxi-fahrtdauer
    mlflow.set_experiment("taxi-fahrtdauer")
    # Autologging für scikit-learn. Das Modell loggen wir weiter selbst, darum log_models=False
    mlflow.sklearn.autolog(log_models=False)
    with mlflow.start_run(run_name=f"{args.monat}, {args.baeume} Bäume, Tiefe {args.tiefe}"):
        lauf(args, einstellungen)


def lauf(args, einstellungen):
    """Ein Trainingslauf: laden, bereinigen, Merkmale, trainieren, bewerten, speichern."""
    df, datenstand = laden(args.monat)
    print(f"Daten {args.monat}: {datenstand['fahrten']} Fahrten")
    # Einstellungen und Herkunft festhalten
    mlflow.log_params(einstellungen | {"monat": args.monat})

    # Clean data
    df = bereinigen(df)

    # Pick Data
    X = merkmale(df)

    # Define target we want to predict
    y = df["duration"].values

    # Split data into:
    # Training Data, Testing Data, Training Target and Testing Targets
    X_train, X_test, y_train, y_test = aufteilen(X, y, einstellungen)

    # Create a new model
    modell = modell_bauen(einstellungen)

    # Train the model
    modell.fit(X_train, y_train)

    # Test the model
    ergebnis = rmse(modell, X_test, y_test)

    # Print a first result
    print(f"RMSE: {ergebnis:.4f} Minuten")

    # Log our result
    mlflow.log_metric("rmse_minuten", ergebnis)

    metadaten = {
        "erstellt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "code": __version__,
        "daten": datenstand,
        "einstellungen": einstellungen,
        "rmse_minuten": round(ergebnis, 4),
        "umgebung": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit-learn": sklearn.__version__,
            "prozessor": platform.machine(),
        },
    }

    pfad = speichern(modell, metadaten, args.ziel)
    print(f"Modell und Metadaten gespeichert: {pfad}")
    mlflow.log_metric("modell_mb", os.path.getsize(pfad) / 1_000_000)
    modell_md5, modell_sha256 = datei_hashes(pfad)

    mlflow.set_tags(
        {
            "zweck": "dvc",
            "code": __version__,
            "git_commit": get_last_commit(),
            "daten_md5": datenstand["md5"],
            "daten_sha256": datenstand["sha256"],
            "modell_md5": modell_md5,
            "modell_sha256": modell_sha256,
        }
    )

    # Metadaten und Modell als Artefakte in MLflow
    mlflow.log_dict(metadaten, "metadaten.json")
    # Das Modell gleich registrieren. Jeder Lauf wird eine neue Version von taxi-fahrtdauer
    info = mlflow.sklearn.log_model(
        modell, name="modell", serialization_format="cloudpickle", registered_model_name=NAME
    )
    # Beschreibung, Tags und Alias challenger für die neue Version
    als_challenger(info.registered_model_version, metadaten)


if __name__ == "__main__":
    main()
