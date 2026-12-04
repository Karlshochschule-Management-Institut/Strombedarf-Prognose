"""Freigabe-Prüfung: champion und challenger auf denselben neuen Daten vergleichen.

Aufruf: python -m fahrtdauer.freigabe --monat 2024-03

Beide Modelle kennen diese Daten nicht. Nur so sind die zwei Zahlen vergleichbar.
Die Prüfung entscheidet nicht selbst: Sie schreibt ihr Ergebnis als Tags an die Version
des challengers. Den Alias champion setzt danach ein Mensch in der Oberfläche.
"""

import argparse
import os

import mlflow.sklearn
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException

from fahrtdauer.daten import bereinigen, laden
from fahrtdauer.merkmale import merkmale
from fahrtdauer.registry import NAME
from fahrtdauer.training import rmse

# Unser Kriterium: Der challenger muss auf den Prüfdaten mindestens 0,5 % besser sein als der champion.
MINDESTENS_BESSER = 0.005


def main():
    parser = argparse.ArgumentParser(description="Vergleicht champion und challenger auf einem neuen Monat.")
    parser.add_argument("--monat", default=os.environ.get("MONAT", "2024-03"), help="Prüfmonat, zum Beispiel 2024-03")
    args = parser.parse_args()
    client = MlflowClient()

    # Welche Versionen tragen gerade die beiden Aliase?
    versionen = {}
    for alias in ["champion", "challenger"]:
        try:
            versionen[alias] = client.get_model_version_by_alias(NAME, alias)
        except MlflowException:
            print(f"Keine Version von {NAME} hat den Alias {alias}. Erst den Alias vergeben, dann prüfen.")
            return
    if versionen["champion"].version == versionen["challenger"].version:
        print("champion und challenger sind dieselbe Version. Es gibt nichts zu vergleichen.")
        return

    df, datenstand = laden(args.monat)
    df = bereinigen(df)
    X = merkmale(df)
    y = df["duration"].values
    print(f"Prüfdaten {args.monat}: {len(y)} Fahrten")

    werte = {}
    for alias in ["champion", "challenger"]:
        # models:/<Name>@<Alias> lädt die Version, auf die der Alias gerade zeigt
        modell = mlflow.sklearn.load_model(f"models:/{NAME}@{alias}")
        werte[alias] = rmse(modell, X, y)
        v = versionen[alias]
        print(f"{alias:<10} Version {v.version}, Daten {v.tags.get('monat', '?')}: RMSE {werte[alias]:.4f} Minuten")

    grenze = werte["champion"] * (1 - MINDESTENS_BESSER)
    bestanden = werte["challenger"] <= grenze
    ergebnis = "bestanden" if bestanden else "nicht bestanden"
    print(f"Kriterium: challenger höchstens {grenze:.4f} Minuten, also mindestens {MINDESTENS_BESSER:.1%} besser")
    print(f"Ergebnis: {ergebnis}")

    # Das Ergebnis als Tags an die Version des challengers
    v = versionen["challenger"].version
    client.set_model_version_tag(NAME, v, "pruefung_monat", args.monat)
    client.set_model_version_tag(NAME, v, "pruefung_rmse_minuten", f"{werte['challenger']:.4f}")
    client.set_model_version_tag(NAME, v, "pruefung_champion_rmse_minuten", f"{werte['champion']:.4f}")
    client.set_model_version_tag(NAME, v, "pruefung_ergebnis", ergebnis)
    print(f"Tags an Version {v} geschrieben. Den Alias champion setzt ein Mensch in der Oberfläche.")


if __name__ == "__main__":
    main()
