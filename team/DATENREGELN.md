# Datenregeln Team ...

Diese Datei liegt neben `pipeline.py`. Sie beschreibt, wie unser Team mit Daten,
DVC und MLflow arbeitet, damit niemand Daten verliert oder mit dem falschen
Stand trainiert.

## Wo was liegt

| Was                                         | Wo                                 | Wer pflegt es      |
| ---                                         | ---                                | ---                |
| Rohdaten (`...`)                            | DVC, Remote `s3://dvc/team`        | ...                |
| Code, `dvc.yaml`, `params.yaml`, `dvc.lock` | Git                                | ...                |
| Modelle aus der Pipeline                    | DVC, als outs der Stufe trainieren | ...                |
| Zugangsdaten für das                        | nur in `.dvc/config.local`         | jede Person selbst |
| Remote                                      | auf dem eigenen Rechner            |                    |
| Läufe mit Kennzahlen                        | MLflow, Experiment `...`           | ...                |

## Unser Ablauf nach jeder Änderung

Keine Zugangsdaten in diese Datei. Statt des Passworts steht hier `<passwort>`.

1. `dvc repro`
2. ...
3. ...
4. ...

## Typische Fehler und wie wir sie vermeiden (mindestens drei)

| Nr. | Fehler                                                   | Was dann passiert | So vermeiden wir ihn |
| --- | ---                                                      | ---               | ---                  |
| 1   | `git add .` vor `dvc add`                                | ...               | ...                  |
| 2   | `dvc push` vergessen                                     | ...               | ...                  |
| 3   | Nach `git pull` oder `git checkout` kein `dvc pull` oder | ...               | ...                  |
|     | `dvc checkout`                                           |                   |                      |
| 4   | Zugangsdaten ohne `--local` eingetragen                  | ...               | ...                  |
| 5   | ...                                                      | ...               | ...                  |

## Wie wir einen alten Lauf wiederherstellen

...
