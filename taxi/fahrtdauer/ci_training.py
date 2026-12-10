"""Training in GitHub Actions: Daten laden, Modell trainieren, als Kandidat ablegen.

Aufruf: python -m fahrtdauer.ci_training --monat 2024-02 --ziel kandidat
Varianten: python -m fahrtdauer.ci_training --monat 2024-02 --baeume 10 --tiefe 10
Schreibt:  kandidat/modell.pkl und kandidat/modell.json (dasselbe Format wie für vorhersage.py)
"""

import argparse
import json
import os
import pickle

import yaml

from fahrtdauer import __version__
from fahrtdauer.daten import bereinigen, laden
from fahrtdauer.merkmale import merkmale
from fahrtdauer.training import aufteilen, modell_bauen, rmse


def main():
    with open("params.yaml", encoding="utf-8") as f:
        einstellungen = yaml.safe_load(f)["trainieren"]
    parser = argparse.ArgumentParser(description="Trainiert einen Kandidaten für die Freigabe.")
    parser.add_argument("--monat", required=True, help="Trainingsmonat, zum Beispiel 2024-02")
    parser.add_argument("--ziel", default="kandidat", help="Ordner für Modell und Metadaten")
    parser.add_argument("--baeume", type=int, default=einstellungen["n_estimators"], help="Anzahl der Bäume")
    parser.add_argument("--tiefe", type=int, default=einstellungen["max_depth"], help="maximale Tiefe der Bäume")
    args = parser.parse_args()
    einstellungen = dict(einstellungen, n_estimators=args.baeume, max_depth=args.tiefe)

    df, datenstand = laden(args.monat)
    df = bereinigen(df)
    X = merkmale(df)
    y = df["duration"].values
    X_train, X_test, y_train, y_test = aufteilen(X, y, einstellungen)
    modell = modell_bauen(einstellungen)
    modell.fit(X_train, y_train)
    ergebnis = rmse(modell, X_test, y_test)

    os.makedirs(args.ziel, exist_ok=True)
    with open(os.path.join(args.ziel, "modell.pkl"), "wb") as f:
        pickle.dump(modell, f)
    metadaten = {
        "daten": {"monat": args.monat, "fahrten": len(df), "sha256": datenstand["sha256"]},
        "einstellungen": einstellungen,
        "rmse_minuten": round(ergebnis, 4),
        "code": __version__,
        # GitHub Actions setzt diese Variablen in jedem Lauf. Lokal steht dort "lokal".
        "commit": os.environ.get("GITHUB_SHA", "lokal")[:7],
        "lauf": os.environ.get("GITHUB_RUN_ID", "lokal"),
        "lauf_nummer": os.environ.get("GITHUB_RUN_NUMBER", "lokal"),
    }
    with open(os.path.join(args.ziel, "modell.json"), "w", encoding="utf-8") as f:
        json.dump(metadaten, f, indent=2)
    print(
        f"Daten {args.monat}: {len(df)} Fahrten, {args.baeume} Bäume, Tiefe {args.tiefe}: RMSE {ergebnis:.4f} Minuten"
    )


if __name__ == "__main__":
    main()
