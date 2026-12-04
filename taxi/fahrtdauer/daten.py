"""Schritt 1 der Pipeline: Daten laden und bereinigen."""

import hashlib
import io
import urllib.request

import pandas as pd

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_{monat}.parquet"


def laden(monat):
    """Lädt die Fahrten eines Monats. Gibt die Tabelle und den Datenstand zurück."""
    url = URL.format(monat=monat)
    with urllib.request.urlopen(url) as antwort:
        rohdaten = antwort.read()
    df = pd.read_parquet(io.BytesIO(rohdaten))
    datenstand = {
        "monat": monat,
        "url": url,
        "fahrten": len(df),
        "sha256": hashlib.sha256(rohdaten).hexdigest(),
        "md5": hashlib.md5(rohdaten).hexdigest(),
    }
    return df, datenstand


def bereinigen(df):
    """Berechnet die Fahrtdauer und behält Fahrten von 1 bis 60 Minuten ohne Lücken."""
    df = df.copy()
    df["duration"] = (df.lpep_dropoff_datetime - df.lpep_pickup_datetime).dt.total_seconds() / 60
    df = df[(df.duration >= 1) & (df.duration <= 60)]
    cols = [
        "PULocationID",
        "DOLocationID",
        "trip_distance",
        "passenger_count",
        "fare_amount",
        "total_amount",
        "duration",
    ]
    return df[cols].dropna()
