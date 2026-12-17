from pathlib import Path
from datetime import timedelta
import pendulum
from airflow.sdk import Param, dag, task


ORDNER = Path("/opt/airflow/daten/team")
MELDUNGEN = Path("/opt/airflow/daten/meldungen.txt")


def bei_fehler(context):
    ti = context["ti"]

    zeile = (
        f"{pendulum.now('Europe/Berlin'):%Y-%m-%d %H:%M} "
        f"FEHLER {ti.dag_id}.{ti.task_id}, "
        f"Lauf {ti.run_id}, Versuch {ti.try_number}: "
        f"{context.get('exception')}"
    )

    with open(MELDUNGEN, "a") as f:
        f.write(zeile + "\n")

    print("Meldung geschrieben:", zeile)


# Backfill (Trockenlauf, 01.11. bis 30.11.2026): 29 Läufe, einer pro Tag.
# Alle Läufe laden dieselben Daten, weil von und bis fest in params stehen
# und nicht aus dem Datum des Laufs berechnet werden.


@dag(
    dag_id="team_datenabzug",
    schedule="0 3 * * *",  # täglich um 03:00 Uhr
    start_date=pendulum.datetime(2026, 12, 1, tz="Europe/Berlin"),
    catchup=False,
    default_args={
        "retries": 3,
        "retry_delay": timedelta(minutes=1),
        "retry_exponential_backoff": True,
        "on_failure_callback": bei_fehler,
    },
    params={
        "von": Param("2024-11-04", type="string"),
        "bis": Param("2026-11-02", type="string"),
        "mindestens": Param(15000, type="integer"),
    },
    tags=["team", "strombedarf"],
)
def team_datenabzug():

    @task
    def laden(params=None) -> dict:
        """Lädt Netzlast von SMARD und Temperatur von Bright Sky."""

        import hashlib
        import time

        import pandas as pd
        import requests

        SMARD = "https://www.smard.de/app/chart_data/410/DE"

        staedte = {
            "Hamburg": [53.55, 9.99],
            "Berlin": [52.52, 13.40],
            "Köln": [50.94, 6.96],
            "Frankfurt": [50.11, 8.68],
            "München": [48.14, 11.58],
        }

        # Parameter aus Airflow lesen
        von = params["von"]
        bis = params["bis"]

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

        # 3. Temperatur laden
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

        if df.empty:
            raise ValueError("Keine gemeinsamen Netzlast- und Wetterdaten gefunden.")

        # 5. Metadaten
        datenstand = {
            "quelle": ("Bundesnetzagentur | SMARD.de (CC BY 4.0), DWD über Bright Sky"),
            "von": von,
            "bis": bis,
            "stunden": len(df),
            "sha256": pruefsumme(df),
        }

        # 6. Daten als Parquet speichern
        ORDNER.mkdir(parents=True, exist_ok=True)

        ziel = ORDNER / "daten.parquet"

        df.to_parquet(ziel)

        # 7. Informationen zurückgeben (XCom)
        print(f"Rohdaten: {len(df)} Stunden geladen")
        print(f"SHA-256: {datenstand['sha256']}")

        return {
            "pfad": str(ziel),
            "zeilen": len(df),
            "sha256": datenstand["sha256"],
        }

    @task(retries=0)  # überschreibt retries=3, eine fehlgeschlagene Prüfung wird nicht wiederholt
    def pruefen(ergebnis: dict, params=None) -> dict:
        import pandas as pd

        df = pd.read_parquet(ergebnis["pfad"])
        fehler = []
        if len(df) < params["mindestens"]:
            fehler.append(f"nur {len(df)} Zeilen, verlangt sind mindestens {params['mindestens']}")
        # weitere Prüfungen für eure Daten, etwa fehlende Werte oder ein Wertebereich
        if df.isna().any().any():
            fehler.append("es gibt fehlende Werte")
        if fehler:
            raise ValueError("Daten nicht in Ordnung: " + "; ".join(fehler))
        print(f"Daten in Ordnung: {len(df)} Zeilen")
        return ergebnis

    @task
    def melden(ergebnis: dict):
        """Schreibt eine Zeile ins Log."""

        print(f"Fertig: {ergebnis['zeilen']} Zeilen in {ergebnis['pfad']}")

    melden(pruefen(laden()))


team_datenabzug()
