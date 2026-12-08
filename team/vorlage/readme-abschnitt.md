## Aufbau des Repositorys

| Ordner oder Datei                     | Inhalt                                              | Seit   |
| ------------------------------------- | --------------------------------------------------- | ------ |
| `pipeline.py`                         | Holen, Vorbereiten, Training, Protokoll in MLflow   | Tag 4  |
| `params.yaml`, `dvc.yaml`, `dvc.lock` | Einstellungen und Stufen der DVC-Pipeline           | Tag 9  |
| `daten/`                              | Nur die Marken (`.dvc`), die Daten liegen im Remote | Tag 9  |
| `notebooks/`                          | Erkundung, nicht für den Betrieb                    | Tag 4  |
| `docs/adr/`                           | Entscheidungen als ADR                              | Tag 11 |
| `.github/`                            | Vorlage für Pull Requests, ab Tag 13 die Workflows  | Tag 11 |
| `infra/`                              | Terraform, kommt an Tag 12                          |        |

## So arbeiten wir

1. Neuer Branch von `main`: `kürzel/thema`
2. Git im Terminal von VS Code, mit dem eigenen Namen. Python und DVC im
   Container.
3. Pull Request mit der Vorlage, Reviewer ist die nächste Person in der Reihe
4. Nach dem Approve: Squash and merge, der Branch wird gelöscht
5. Release: Tag `vX.Y.Z` auf GitHub, wenn sich `__version__` ändert
