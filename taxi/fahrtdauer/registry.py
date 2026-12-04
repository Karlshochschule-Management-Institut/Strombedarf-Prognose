"""Hilfen für die Model Registry: der Name des Modells und die Beschreibung neuer Versionen."""

from mlflow import MlflowClient

# So heißt das Modell in der Registry. Alle Versionen der Taxi-App stehen unter diesem Namen.
NAME = "taxi-fahrtdauer"


def als_challenger(version, metadaten):
    """Beschreibt eine neue Version und gibt ihr den Alias challenger."""
    client = MlflowClient()
    e = metadaten["einstellungen"]
    monat = metadaten["daten"]["monat"]
    # Die Beschreibung steht in der Oberfläche über der Version
    client.update_model_version(
        NAME,
        version,
        description=f"Daten {monat}, {e['n_estimators']} Bäume, Tiefe {e['max_depth']}. "
        f"RMSE auf dem eigenen Test: {metadaten['rmse_minuten']} Minuten.",
    )
    # Tags an der Version: Datenmonat und Code-Version
    client.set_model_version_tag(NAME, version, "monat", monat)
    client.set_model_version_tag(NAME, version, "code", metadaten["code"])
    # Ein Alias zeigt immer auf genau eine Version. Hatte eine ältere Version challenger, ist er dort weg.
    client.set_registered_model_alias(NAME, "challenger", version)
    print(f"Version {version} von {NAME} ist jetzt challenger")
