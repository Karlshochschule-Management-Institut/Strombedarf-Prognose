# AUFGABE A2.1: im Wurzelordner nach taxi/tests/ kopieren (taxi/DE/MITMACHTUTORIUM.md)
"""Tests für die Merkmale. Sie brauchen keine Daten aus dem Netz und laufen in Sekunden."""

import pandas as pd

from fahrtdauer.merkmale import MERKMALE, merkmale


def zwei_fahrten():
    """Zwei erfundene Fahrten, so wie sie nach dem Bereinigen aussehen."""
    return pd.DataFrame(
        {
            "PULocationID": [74, 75],
            "DOLocationID": [42, 166],
            "trip_distance": [1.5, 3.2],
            "passenger_count": [1.0, 2.0],
            "fare_amount": [8.6, 15.0],
            "duration": [9.0, 17.5],
        }
    )


def test_vier_merkmale_je_fahrt():
    zeilen = merkmale(zwei_fahrten())
    assert len(zeilen) == 2
    assert sorted(zeilen[0]) == sorted(MERKMALE)


def test_orte_sind_text():
    # Orte sind Kategorien. Als Zahl hielte das Modell Ort 75 für "mehr" als Ort 74,
    # und ein Modell, das mit Text trainiert wurde, würde die Orte gar nicht mehr erkennen.
    zeile = merkmale(zwei_fahrten())[0]
    assert zeile["PULocationID"] == "74"
    assert zeile["DOLocationID"] == "42"


def test_kein_fahrpreis_und_keine_dauer():
    # Fahrpreis und Dauer stehen erst nach der Fahrt fest (Data Leakage, Tag 2)
    zeile = merkmale(zwei_fahrten())[0]
    assert "fare_amount" not in zeile
    assert "duration" not in zeile


def test_eingabe_bleibt_unveraendert():
    df = zwei_fahrten()
    merkmale(df)
    assert df["PULocationID"].tolist() == [74, 75]
