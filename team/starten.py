"""Vorlage: eine Kubeflow-Pipeline per Skript starten (statt in der Oberfläche zu klicken).

Aufruf (wie im Kurs über kfp.sh, oder direkt mit Python, wenn kfp installiert ist):
    ./kfp.sh starten.py taxi_pipeline.yaml
    ./kfp.sh starten.py taxi_pipeline.yaml baeume=10 tiefe=10
    ./kfp.sh starten.py taxi_pipeline.yaml grenze=5.06

Regeln für Parameter: immer Name=Wert, OHNE Leerzeichen um das Gleichheitszeichen.
"""

import os
import sys

import kfp

# 1) Wo läuft Kubeflow?
#    Im Kurs: über den Tunnel von port-forward auf localhost:8080.
#    In echten Projekten: eine feste Adresse der Firma, z. B. https://kubeflow.firma.de
#    Man kann die Adresse auch von außen setzen: KFP_HOST=http://... ./kfp.sh starten.py ...
HOST = os.environ.get("KFP_HOST", "http://localhost:8080")

# 2) In welche Sammelmappe (Experiment) sollen die Läufe?
EXPERIMENT = "taxi-pipeline"

# 3) Cache benutzen? None = so, wie es in der Pipeline steht (meist an).
#    False = jeder Schritt rechnet wirklich neu.
CACHE = None


def wert_umwandeln(text: str):
    """Macht aus dem Text der Befehlszeile eine Zahl, wenn es eine ist.

    "10"   -> 10      (ganze Zahl, int)
    "5.06" -> 5.06    (Kommazahl, float)
    "2024-01" -> "2024-01" (bleibt Text, str)
    """
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return text


def parameter_lesen(argumente: list[str]) -> dict:
    """Liest Parameter wie baeume=10 tiefe=10 aus der Befehlszeile."""
    parameter = {}
    for arg in argumente:
        if "=" not in arg:
            sys.exit(f"Fehler: '{arg}' hat kein '='. Erwartet wird Name=Wert, ohne Leerzeichen.")
        name, wert = arg.split("=", 1)
        if not name or not wert:
            sys.exit(f"Fehler: '{arg}' ist unvollständig. Erwartet wird Name=Wert.")
        parameter[name] = wert_umwandeln(wert)
    return parameter


def main():
    # Erstes Argument: der übersetzte Bauplan (YAML), danach die Parameter
    if len(sys.argv) < 2:
        sys.exit("Aufruf: starten.py <pipeline.yaml> [name=wert ...]")

    yaml_datei = sys.argv[1]
    if not os.path.exists(yaml_datei):
        sys.exit(f"Fehler: {yaml_datei} gibt es nicht. Zuerst übersetzen: ./kfp.sh <pipeline>.py")

    parameter = parameter_lesen(sys.argv[2:])

    # Name des Laufs: Pipeline-Name plus Parameter, damit man ihn in der Oberfläche wiederfindet
    lauf_name = "taxi-pipeline"
    if parameter:
        lauf_name += " " + " ".join(f"{k}={v}" for k, v in parameter.items())

    # Verbindung zu Kubeflow aufbauen
    client = kfp.Client(host=HOST)

    # Bauplan hochladen und Lauf starten (legt das Experiment an, falls es fehlt)
    lauf = client.create_run_from_pipeline_package(
        yaml_datei,
        arguments=parameter,
        run_name=lauf_name,
        experiment_name=EXPERIMENT,
        enable_caching=CACHE,
    )

    print(f"Lauf gestartet: {lauf_name}")
    print(f"Kennung: {lauf.run_id}")
    print("In der Oberfläche: links Runs, oben in der Liste")


if __name__ == "__main__":
    main()
