"""Protokolliert den aktuellen Stand der DVC-Pipeline als Lauf in MLflow.

Aufruf: python -m fahrtdauer.protokoll   (nach git commit und dvc push)
Der Lauf bekommt die Kennung des Git-Commits und die Prüfsummen von Daten und Modell.
Mit dieser Kennung holt man später genau diesen Stand zurück: git checkout <commit>, dann dvc pull.
"""

import hashlib
import json
import subprocess
from datetime import datetime

import mlflow
import yaml

from fahrtdauer import __version__


def befehl(*teile):
    """Führt einen Befehl aus und gibt Rückgabewert und Ausgabe zurück."""
    ergebnis = subprocess.run(list(teile), capture_output=True, text=True)
    return ergebnis.returncode, ergebnis.stdout.strip()


def main():
    # 1. Alles committet? Sonst zeigt die Kennung im Lauf nicht auf den Stand, der die Zahlen erzeugt hat.
    _, offen = befehl("git", "status", "--porcelain")
    if offen:
        print("Es gibt Änderungen ohne Commit. Erst git add und git commit, dann protokollieren.")
        return
    # 2. Alles im Remote? Sonst kann niemand sonst die Daten zu diesem Commit holen.
    code, _ = befehl("dvc", "status", "--cloud", "--quiet")
    if code != 0:
        print("Im Remote fehlen Daten. Erst dvc push, dann protokollieren.")
        return

    _, commit = befehl("git", "rev-parse", "HEAD")
    with open("daten/roh/fahrten.parquet.dvc", encoding="utf-8") as f:
        daten = yaml.safe_load(f)["outs"][0]
    with open("dvc.lock", encoding="utf-8") as f:
        lock = yaml.safe_load(f)
    modell = next(o for o in lock["stages"]["trainieren"]["outs"] if o["path"] == "models/modell.pkl")
    with open("params.yaml", encoding="utf-8") as f:
        einstellungen = yaml.safe_load(f)["trainieren"]
    with open("metriken.json", encoding="utf-8") as f:
        metriken = json.load(f)
    with open("daten/roh/fahrten.parquet", "rb") as f:
        sha256 = hashlib.sha256(f.read()).hexdigest()  # dieselbe Prüfsumme wie in den Läufen von Tag 6 bis 8

    mlflow.set_experiment("taxi-fahrtdauer")
    with mlflow.start_run(run_name=f"{datetime.now():%Y-%m-%d} dvc {commit[:7]}"):
        mlflow.log_params(einstellungen)
        mlflow.log_metrics(metriken)
        mlflow.set_tags(
            {
                "zweck": "dvc",
                "code": __version__,
                "git_commit": commit,
                "daten_md5": daten["md5"],
                "daten_sha256": sha256,
                "modell_md5": modell["md5"],
            }
        )
        mlflow.log_artifact("dvc.lock")
    print(f"Lauf protokolliert: Commit {commit[:7]}, Daten {daten['md5'][:8]}, RMSE {metriken['rmse_minuten']}")


if __name__ == "__main__":
    main()
