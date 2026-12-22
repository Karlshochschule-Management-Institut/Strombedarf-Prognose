# Zwischenstand: Strombedarf-Prognose

Stand: 18.12.2026| Team: Achabarek

## Unser Use Case
Das Modell sagt den stündlichen Strombedarf (Netzlast) in Deutschland anhand von
Temperaturdaten voraus.
Die Vorhersagen laufen nachts als Batch, damit Stadtwerke oder Netzbetreiber die
Stromerzeugung für den nächsten Tag planen können.


## Was schon läuft

| Baustein                                                    | Seit Tag | Wo zu finden                                          |
| ----------------------------------------------------------- | -------- | ----------------------------------------------------- |
| DVC-Pipeline: holen, vorbereiten, trainieren                | 9        | `team/dvc.yaml`, `team/params.yaml`                   |
| Training und Bewertung mit MLflow                           | 9        | `team/pipeline.py`                                    |
| Registrierung als challenger und Prüfung gegen den champion | 9        | `team/pipeline.py` (`als_challenger()`, `freigabe()`) |
| GitHub-Workflows für Training und Freigabe                  | 14       | `.github/workflows/training.yml`, `freigabe.yml`      |
| Kubeflow-Pipeline                                           | 16       | `team/team_pipeline.py`                               |
| Datenabzug als Airflow-DAG                                  | 18       | `airflow/team_dag.py`                                 |
| Retries, Datenprüfung, Fehlermeldung in `meldungen.txt`     | 19       | `airflow/team_dag.py`                                 |

## Unsere Pipeline

Daten holen -> Daten prüfen -> trainieren -> registrieren (challenger) -> prüfen
gegen champion -> freigeben (Achabarek)

Airflow (täglich 03:00 Uhr):  Daten holen -> Daten prüfen -> melden

DVC und GitHub Actions (von Hand gestartet): trainieren -> registrieren
(challenger) -> prüfen gegen champion

Achabarek:  freigeben (champion setzen)

## Was noch fehlt, und was wir als Nächstes angehen

- `daten_von` und `daten_bis` aus dem Datum des Laufs berechnen, damit neue
  Daten dazukommen.
- Einen Veröffentlichungsschritt einbauen: Daten erst nach der Prüfung in den
  Zielordner legen.
- Training und Registrierung in den Airflow-DAG aufnehmen


## Ein Risiko für das Abschlussprojekt

Concept Drift: Der Zusammenhang zwischen Temperatur und Netzlast kann sich mit
der Zeit ändern, zum Beispiel durch neue Verbraucher oder Wetterlagen. Das
Modell würde dann schlechter, ohne dass ein Task rot wird. Dagegen trainiere ich
regelmäßig mit neueren Daten neu (dafür muss der Zeitraum aus dem Datum des
Laufs berechnet werden) und prüfen jedes neue Modell gegen den champion und die
naive Prognose. Den champion ersetzt nur eine Person, die die Prüfergebnisse
gesehen hat
