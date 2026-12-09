# AUFGABE A2.1: im Wurzelordner nach taxi/tests/ kopieren (taxi/DE/MITMACHTUTORIUM.md)
"""Tests für das Bereinigen, mit erfundenen Fahrten statt der echten Daten."""

import pandas as pd

from fahrtdauer.daten import bereinigen


def fahrten(minuten):
    """Fahrten mit der angegebenen Dauer in Minuten, alle am selben Morgen gestartet."""
    start = pd.Timestamp("2024-02-01 08:00")
    n = len(minuten)
    return pd.DataFrame(
        {
            "lpep_pickup_datetime": [start] * n,
            "lpep_dropoff_datetime": start + pd.to_timedelta(minuten, unit="min"),
            "PULocationID": [74] * n,
            "DOLocationID": [42] * n,
            "trip_distance": [1.5] * n,
            "passenger_count": [1.0] * n,
            "fare_amount": [8.6] * n,
            "total_amount": [11.0] * n,
        }
    )


def test_dauer_in_minuten():
    df = bereinigen(fahrten([12.5]))
    assert df["duration"].tolist() == [12.5]


def test_nur_fahrten_von_1_bis_60_minuten():
    df = bereinigen(fahrten([0.5, 1, 30, 60, 61]))
    assert df["duration"].tolist() == [1.0, 30.0, 60.0]


def test_fahrten_mit_luecken_fallen_weg():
    df = fahrten([10, 20])
    df.loc[0, "passenger_count"] = None
    assert len(bereinigen(df)) == 1
