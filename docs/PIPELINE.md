# Unsere Pipeline für Kubeflow

Projekt: Strombedarf

## Schritte

| Nr. | Schritt               | Eingang                                                                                   | Ausgang                                                                                                                             | Pakete                                  | Dauer etwa          |
| --- | --------------------- | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- | ------------------- |
| 1   | main                  | Parameter: suche, freigabe, autor, config, holen, stufe, protokoll                        | Oblect: mlflow.ActiveRun; function Call: holen(), stufe_vorbereiten(), stufe_trainieren(), protokoll(), freigabe(), suche(), lauf() | mlflow.skleran, mlflow                  | SUM(Dauer Step 1-n) |
| 2   | einstellungen_lesen() | config_file: params.yaml                                                                  | Dictionary: Einstellungen                                                                                                           | os, yaml                                | Sekunden            |
| 3   | holen()               | No Inputs                                                                                 | Action: calls laden(); Action: displays information                                                                                 | n/a                                     | Same as laden()     |
| 4   | laden()               | daten Quelle, SMARD                                                                       | Tuple (pd.DataFrame, dict)                                                                                                          | pandas, requests                        | ????Sekunden        |
| 5   | json_holen()          | url, params, versuche                                                                     | JSON (dict)                                                                                                                         | requests, time                          | Sekunden            |
| 6   | pruefsumme()          | df: pd.DataFrame                                                                          | String: SHA256 checksum                                                                                                             | pandas, hashlib                         | Sekunden            |
| 7   | vorbereiten()         | daten: pd.DataFrame                                                                       | Dictionary: X_train, X_test, y_train, y_test                                                                                        | pandas                                  | ? Sekunden          |
| 8   | stufe_vorbereiten()   | File: daten/roh.parquet                                                                   | File: daten/teile.pkl                                                                                                               | pandas, pickle, os                      | ? Sekunden          |
| 9   | trainieren()          | Split data (teile.pkl), model parametrs                                                   | Object: model                                                                                                                       | n/a                                     | ??? ~ Sekunden      |
| 10  | validierung()         | teile: X_train, y_train                                                                   | Dictionary: X_train, y_train, X_test, y_test (Trainings- und Validierungsdaten)                                                     | pandas                                  | Sekunden            |
| 11  | bewerten()            | modell: trained HistGradientBoostingRegressor; teile: X_test, y_test                      | Dictionary: modell_mape, naiv_mape, modell_rmse_mwh, naiv_rmse_mwh (Evaluation metrics)                                             | scikit-learn, pandas                    | ????Sekunden        |
| 12  | stufe_trainieren()    | File: daten/teile.pkl                                                                     | Files: models/dvc-modell.pkl, metriken.json                                                                                         | scikit-learn, pickle, json, os          | ??? Minuten         |
| 13  | speichern()           | modell: trained HistGradientBoostingRegressor; metadaten: dict; ziel: Speicherverzeichnis | Dateien: models/modell.pkl (gespeichertes Modell), models/modell.json (Metadaten)                                                   | os, pickle, json                        | Sekunden            |
| 14  | dvc_md5(pfad)         | pfad: DVC output path; dvc.lock                                                           | String: MD5 checksum                                                                                                                | yaml                                    | ?? Sekunden         |
| 15  | protokoll             | autor                                                                                     | MLflow Run: tags, parameters, metrics, dvc.lock artifact                                                                            | subprocess, yaml, mlflow, json          | Sekunden            |
| 16  | suche()               | Data, RASTER, MLflow active run                                                           | Best hyperparameters and logged metrics; return: None                                                                               | itertools, mlflow, pandas, scikit-learn | Minuten             |
| 17  | lauf()                | Configuration, data, PARAMETER                                                            | Saved model, metadata, registered model; return: None                                                                               | mlflow, sklearn, json, pickle, platform | ?? Minuten          |
| 18  | als_challenger()      | version, metadaten: dict                                                                  | Updates model version, tags and challenger alias                                                                                    | mlflow                                  | Sekunden            |
| 19  | freigabe()            | Champion and challenger versions                                                          | aktualisiert Vergleichsergebnisse: MAPE, Freigabeentscheidung (bestanden/nicht bestanden); MLflow-Tags an Challenger-Version        | mlflow, scikit-learn, pandas            | Minuten             |

## Ablauf

```
[Daten laden] --Rohdaten--> [vorbereiten] --Teile--> [trainieren] --Modell--> [bewerten]
```

## Parameter der ganzen Pipeline

| Parameter     | Standardwert                              | Wofür                            |
| ------------- | ----------------------------------------- | -------------------------------- |
| daten_von     | 2024-11-04                                | Beginn des Zeitraums             |
| daten_bis     | 2026-11-02                                | Ende des Zeitraums               |
| staedte       | Hamburg, Berlin, Köln, Frankfurt, München | Orte für die mittlere Temperatur |
| test_wochen   | 8                                         | letzte Wochen als Testteil       |
| learning_rate | 0.1                                       | Lernrate des Modells             |
| max_iter      | 100                                       | Anzahl Boosting-Runden           |
| seed          | 42                                        | wiederholbare Läufe              |

## Offene Fragen

Wo liegen die Daten, wenn die Pipeline im Cluster läuft? Lokal schreibt laden
nach daten/roh.parquet.
Erreicht der Cluster SMARD und Bright Sky? Welche Adresse hat MLflow im Cluster?
Welche Methoden werden
eigene Kubeflow-Schritte, und welche bleiben Hilfsfunktionen? Wie lange dauern
die Schritte wirklich?
validierung(teile) wird in suche mit zwei Argumenten aufgerufen.
