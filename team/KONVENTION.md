# MLflow-Konvention Team ...

Stand: ... | Beschlossen von: ...

Diese Regeln gelten für jeden Lauf, den jemand aus unserem Team nach MLflow
schreibt.

## Experimente

| Regel                      | Unser Beschluss | Beispiel                                   |
| -------------------------- | --------------- | ------------------------------------------ |
| Name des Experiments       |                 | `team-strombedarf`                         |
| Wann ein neues Experiment? |                 | neue Fragestellung, nicht neue Einstellung |

## Läufe

| Regel                              | Unser Beschluss | Beispiel                           |
| ---------------------------------- | --------------- | ---------------------------------- |
| Aufbau des Laufnamens              |                 | `2026-12-01 suche`                 |
| Name der Kindläufe bei einer Suche |                 | `learning_rate=0.1, max_iter=300`  |
| Welche Pflicht-Tags tragen         |                 | `team` und `zweck`, der Rest steht |
| Kindläufe?                         |                 | im Elternlauf                      |

## Pflicht-Tags

| Tag            | Bedeutung                                                                                                 | Beispiel                      |
| -------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------- |
| `team`         |                                                                                                           | `strombedarf`                 |
| `autor`        | Kürzel der Person, die den Lauf startet. Im Container steht in `mlflow.user` sonst nur `root` oder `kurs` |                               |
| `zweck`        |                                                                                                           | `einzellauf`, `suche`, `test` |
| `code`         | Version aus `__version__`                                                                                 | `0.3.0`                       |
| `daten_sha256` | Prüfsumme der Daten                                                                                       |                               |
| ...            |                                                                                                           |                               |

## Kennzahlen

| Regel                              | Unser Beschluss | Beispiel                                                               |
| ---------------------------------- | --------------- | ---------------------------------------------------------------------- |
| Einheit im Namen                   |                 | `modell_rmse_mwh`                                                      |
| Vorsilbe für Validierung           |                 | `val_modell_mape`                                                      |
| Woran wir den besten Lauf erkennen |                 | kleinster `val_modell_mape`, der Test nur für die gewählte Kombination |

## Autologging

| Frage                                 | Unser Beschluss |
| ------------------------------------- | --------------- |
| Autologging an oder aus?              |                 |
| Was loggen wir trotzdem selbst?       |                 |
| Modell durch Autologging oder selbst? |                 |

## Aufräumen

| Frage                                           | Unser Beschluss |
| ----------------------------------------------- | --------------- |
| Wer darf Läufe löschen?                         |                 |
| Was passiert mit abgebrochenen Läufen (Failed)? |                 |
