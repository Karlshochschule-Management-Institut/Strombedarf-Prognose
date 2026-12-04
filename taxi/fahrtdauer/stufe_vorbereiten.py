"""DVC-Stufe vorbereiten: bereinigt die Rohdaten.

Aufruf: python -m fahrtdauer.stufe_vorbereiten (startet normalerweise dvc repro)
Liest:     daten/roh/fahrten.parquet
Schreibt:  daten/vorbereitet/fahrten.parquet
"""

import os

import pandas as pd

from fahrtdauer.daten import bereinigen

ROH = "daten/roh/fahrten.parquet"
ZIEL = "daten/vorbereitet/fahrten.parquet"


def main():
    df = pd.read_parquet(ROH)
    sauber = bereinigen(df)
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    sauber.to_parquet(ZIEL)
    print(f"Vorbereitet: {len(sauber)} von {len(df)} Fahrten")


if __name__ == "__main__":
    main()
