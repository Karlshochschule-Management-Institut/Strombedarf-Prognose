"""Lädt die Rohdaten eines Monats nach daten/roh/fahrten.parquet.

Aufruf: python -m fahrtdauer.holen 2024-01
Der Dateiname bleibt immer gleich. Welcher Monat drin steckt, merkt sich DVC über die Prüfsumme.
"""

import os
import sys
import urllib.request

import pandas as pd

from fahrtdauer.daten import URL

ZIEL = "daten/roh/fahrten.parquet"


def main():
    monat = sys.argv[1] if len(sys.argv) > 1 else "2024-01"
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    urllib.request.urlretrieve(URL.format(monat=monat), ZIEL)
    fahrten = len(pd.read_parquet(ZIEL))
    print(f"Rohdaten {monat}: {fahrten} Fahrten, {os.path.getsize(ZIEL) / 1_000_000:.1f} MB, gespeichert in {ZIEL}")


if __name__ == "__main__":
    main()
