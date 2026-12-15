from kfp import compiler, dsl
from kfp.dsl import Dataset, Input, Metrics, Model, Output

BILD = "python:3.14-slim"
PAKETE = ["pandas==2.3.3", "pyarrow==22.0.0", "requests==2.34.2"]
PAKETE_ML = ["pandas==2.3.3", "pyarrow==22.0.0", "scikit-learn==1.7.2"]


@dsl.component(base_image=BILD, packages_to_install=PAKETE)
def daten_laden(von: str, bis: str, daten: Output[Dataset]) -> int:
    """Lädt Netzlast von SMARD und Temperatur von Bright Sky und gibt die Zahl der Stunden zurück."""

    import hashlib
    import time

    import pandas as pd
    import requests

    # Einstellungen wie in pipeline.py
    SMARD = "https://www.smard.de/app/chart_data/410/DE"

    staedte = {
        "Hamburg": [53.55, 9.99],
        "Berlin": [52.52, 13.40],
        "Köln": [50.94, 6.96],
        "Frankfurt": [50.11, 8.68],
        "München": [48.14, 11.58],
    }

    # JSON von den Schnittstellen holen
    def json_holen(url, params=None, versuche=3):
        for versuch in range(1, versuche + 1):
            antwort = requests.get(url, params=params, timeout=120)
            if antwort.status_code < 500:
                break

            print(f"Serverfehler {antwort.status_code} bei {url}, Versuch {versuch} von {versuche}")
            time.sleep(10 * versuch)

        antwort.raise_for_status()
        return antwort.json()

    # SHA-256-Prüfsumme
    def pruefsumme(df):
        werte = pd.util.hash_pandas_object(df, index=True).values
        return hashlib.sha256(werte.tobytes()).hexdigest()

    # 1. Zeitraum festlegen
    start = pd.Timestamp(von, tz="Europe/Berlin")
    ende = pd.Timestamp(bis, tz="Europe/Berlin")

    # 2. SMARD: Netzlast laden
    pakete = json_holen(f"{SMARD}/index_hour.json")["timestamps"]

    woche_ms = 7 * 24 * 3600 * 1000

    pakete = [ts for ts in pakete if ts + woche_ms > start.value // 10**6 and ts < ende.value // 10**6]

    teile = []

    for ts in pakete:
        serie = json_holen(f"{SMARD}/410_DE_hour_{ts}.json")["series"]

        teile.append(pd.DataFrame(serie, columns=["zeit", "last_mwh"]))

    if not teile:
        raise ValueError(f"Keine SMARD-Daten zwischen {von} und {bis}")

    last = pd.concat(teile)

    last["zeit"] = pd.to_datetime(last["zeit"], unit="ms", utc=True)

    last = last.dropna().drop_duplicates("zeit").set_index("zeit").sort_index()

    last = last[(last.index >= start) & (last.index < ende)]

    # 3. Temperatur laden, in Stücken von 180 Tagen
    starts = pd.date_range(von, bis, freq="180D")

    grenzen = [d.strftime("%Y-%m-%d") for d in starts if d < pd.Timestamp(bis)]

    grenzen.append(bis)

    temps = []

    for stadt, (lat, lon) in staedte.items():
        stuecke = []

        for anfang, ende_stueck in zip(grenzen[:-1], grenzen[1:]):
            antwort = json_holen(
                "https://api.brightsky.dev/weather",
                params={
                    "lat": lat,
                    "lon": lon,
                    "date": anfang,
                    "last_date": ende_stueck,
                },
            )

            stuecke.append(pd.DataFrame(antwort["weather"])[["timestamp", "temperature"]])

        if not stuecke:
            raise ValueError(f"Keine Wetterdaten für {stadt}")

        t = pd.concat(stuecke)

        t["zeit"] = pd.to_datetime(t["timestamp"], utc=True)

        temps.append(t.drop_duplicates("zeit").set_index("zeit")["temperature"].rename(stadt))

    temperatur = pd.concat(temps, axis=1).mean(axis=1).rename("temperatur")

    # 4. Netzlast und Temperatur zusammenführen
    df = last.join(temperatur, how="inner")

    # 5. Metadaten
    datenstand = {
        "quelle": ("Bundesnetzagentur | SMARD.de (CC BY 4.0), DWD über Bright Sky"),
        "von": von,
        "bis": bis,
        "stunden": len(df),
        "sha256": pruefsumme(df),
    }

    # 6. Daten als Kubeflow-Artefakt speichern
    df.to_parquet(daten.path)

    # 7. Metadaten am Artefakt ablegen
    for name, wert in datenstand.items():
        daten.metadata[name] = wert

    print(f"Rohdaten: {len(df)} Stunden geladen")
    print(f"SHA-256: {datenstand['sha256']}")
    return len(df)


@dsl.component(base_image=BILD)
def weiter(zeilen: int, mindestens: int):
    """Die Daten reichen, die Pipeline darf weiterlaufen."""
    print(f"Daten in Ordnung: {zeilen} Zeilen, verlangt sind mindestens {mindestens}")


@dsl.component(base_image=BILD)
def abbrechen(zeilen: int, mindestens: int):
    """Zu wenige Daten: Hier würde ein Team zum Beispiel eine Nachricht schicken."""
    print(f"Zu wenige Daten: {zeilen} Zeilen, verlangt sind mindestens {mindestens}")


@dsl.component(base_image=BILD, packages_to_install=PAKETE_ML)
def vorbereiten(daten: Input[Dataset], test_wochen: int, teile: Output[Dataset]):
    """Merkmale aus Uhrzeit, Kalender, Temperatur und früherer Last. Die letzten Wochen sind Test."""
    import pandas as pd

    df = pd.read_parquet(daten.path)
    lokal = df.index.tz_convert("Europe/Berlin")
    df["stunde"] = lokal.hour
    df["wochentag"] = lokal.day_of_week
    df["monat"] = lokal.month
    df["last_vor_2_tagen"] = df["last_mwh"].shift(48)
    df["last_vor_1_woche"] = df["last_mwh"].shift(168)
    df = df.dropna()
    df["test"] = df.index > df.index.max() - pd.DateOffset(weeks=test_wochen)
    df.to_parquet(teile.path)
    print(f"Vorbereitet: {(~df['test']).sum()} Trainings- und {df['test'].sum()} Testzeilen")


@dsl.component(base_image=BILD, packages_to_install=PAKETE_ML)
def trainieren(
    teile: Input[Dataset],
    learning_rate: float,
    max_iter: int,
    seed: int,
    modell: Output[Model],
    kennzahlen: Output[Metrics],
):
    """Trainiert das Modell, bewertet es auf dem Testteil und legt Modell und Kennzahlen ab."""
    import pickle

    import pandas as pd
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.metrics import mean_absolute_percentage_error, root_mean_squared_error

    merkmale = ["stunde", "wochentag", "monat", "temperatur", "last_vor_2_tagen", "last_vor_1_woche"]
    df = pd.read_parquet(teile.path)
    train, test = df[~df["test"]], df[df["test"]]
    m = HistGradientBoostingRegressor(learning_rate=learning_rate, max_iter=max_iter, random_state=seed)
    m.fit(train[merkmale], train["last_mwh"])
    pred = m.predict(test[merkmale])
    naiv = test["last_vor_1_woche"]
    werte = {
        "modell_mape": mean_absolute_percentage_error(test["last_mwh"], pred),
        "naiv_mape": mean_absolute_percentage_error(test["last_mwh"], naiv),
        "modell_rmse_mwh": root_mean_squared_error(test["last_mwh"], pred),
        "naiv_rmse_mwh": root_mean_squared_error(test["last_mwh"], naiv),
    }
    with open(modell.path, "wb") as f:
        pickle.dump(m, f)
    for name, wert in werte.items():
        kennzahlen.log_metric(name, round(float(wert), 4))
        print(f"{name}: {wert:.4f}")


@dsl.component(base_image=BILD, packages_to_install=PAKETE_ML)
def vorhersagen(teile: Input[Dataset], modell: Input[Model], vorhersage: Output[Dataset]):
    """Sagt die Netzlast für den Testteil voraus und legt Ist, Vorhersage und naive Prognose ab."""
    import pickle

    import pandas as pd

    merkmale = ["stunde", "wochentag", "monat", "temperatur", "last_vor_2_tagen", "last_vor_1_woche"]
    df = pd.read_parquet(teile.path)
    test = df[df["test"]]
    with open(modell.path, "rb") as f:
        m = pickle.load(f)
    ergebnis = pd.DataFrame(
        {
            "ist_mwh": test["last_mwh"],
            "vorhersage_mwh": m.predict(test[merkmale]),
            "naiv_mwh": test["last_vor_1_woche"],
        }
    )
    ergebnis.to_parquet(vorhersage.path)
    print(f"Vorhersage für {len(ergebnis)} Stunden gespeichert")


@dsl.pipeline(
    name="team-pipeline",
    description="Netzlast: laden, nur bei genug Daten vorbereiten, trainieren und vorhersagen",
)
def team_pipeline(
    von: str = "2024-11-04",
    bis: str = "2026-11-02",
    mindestens: int = 17000,
    test_wochen: int = 8,
    learning_rate: float = 0.1,
    max_iter: int = 300,
    seed: int = 42,
):
    geladen = daten_laden(von=von, bis=bis)
    zeilen = geladen.outputs["Output"]
    with dsl.If(zeilen >= mindestens, name="genug-daten"):
        weiter(zeilen=zeilen, mindestens=mindestens)
        vorbereitet = vorbereiten(daten=geladen.outputs["daten"], test_wochen=test_wochen)
        trainiert = trainieren(
            teile=vorbereitet.outputs["teile"], learning_rate=learning_rate, max_iter=max_iter, seed=seed
        )
        vorhersagen(teile=vorbereitet.outputs["teile"], modell=trainiert.outputs["modell"])
    with dsl.Else(name="zu-wenig-daten"):
        abbrechen(zeilen=zeilen, mindestens=mindestens)


if __name__ == "__main__":
    compiler.Compiler().compile(team_pipeline, "team_pipeline.yaml")

    print("team_pipeline.yaml geschrieben")
