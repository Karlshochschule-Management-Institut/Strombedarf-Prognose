"""Merkmale für das Modell. Training und Vorhersage nutzen genau diesen Code."""

MERKMALE = ["PULocationID", "DOLocationID", "trip_distance", "passenger_count"]


def merkmale(df):
    """Macht aus einer Tabelle mit Fahrten die Eingaben für das Modell."""
    df = df[MERKMALE].copy()
    # AUFGABE A2.3: Tom spielen, die beiden Zeilen darunter löschen, pushen, taxi-test wird rot; dann git revert
    df["PULocationID"] = df["PULocationID"].astype(str)
    df["DOLocationID"] = df["DOLocationID"].astype(str)
    return df.to_dict(orient="records")
