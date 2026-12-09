# Strombedarf-Prognose

Sagt den Stromverbrauch (Netzlast) in Deutschland für jede Stunde vorher. Nutzer
wären zum Beispiel Netzbetreiber, die Kraftwerke einplanen.

## Daten

- Quelle: Bundesnetzagentur | SMARD.de, Netzlast stündlich (Lizenz CC BY 4.0),
  und Deutscher Wetterdienst, Lufttemperatur über die Bright-Sky-API (Mittel aus
  Hamburg, Berlin, Köln, Frankfurt und München)
- Zeitraum: 04.11.2024 bis 01.11.2026, fest eingetragen in EINSTELLUNGEN
- Umfang: 17.471 Stunden
- Prüfsumme: `5326ae6c`

## Voraussetzungen

- Docker (Docker Desktop, unter Linux auch die Docker Engine)
- MLflow läuft (Ordner `lab6/mlflow`, `docker compose up -d`). Jeder Lauf
  erscheint unter http://localhost:5050.
- Internet: rund 100 Abrufe bei SMARD und 25 bei Bright Sky, ein Lauf dauert
  etwa 2 bis 3 Minuten

## Reproduzieren

Im Ordner mit diesem README. Die Befehle sind unter macOS, Linux und in der
Windows-PowerShell gleich. Statt `kuerzel` tragen Sie Ihr eigenes Kürzel ein, es
landet im Tag `autor`.

```
docker build -t team-strom:0.3 .
docker run --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 -e AUTOR=kuerzel --mount "type=bind,src=.,target=/work" team-strom:0.3 python pipeline.py
```

Ab Tag 7 mit Hyperparameter-Suche, ein Elternlauf mit einem Kindlauf pro
Kombination aus `RASTER`:

```
docker run --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 -e AUTOR=kuerzel --mount "type=bind,src=.,target=/work" team-strom:0.3 python pipeline.py --suche
```

Die Suche dauerte im Test gut zweieinhalb Minuten, das meiste davon ist das
Laden der Daten. Die Validierung liegt höher als der Test, weil sie die acht
Wochen davor abdeckt, also Sommer und Ferienzeit.

Ab Tag 8 wird jeder Einzellauf eine neue Version von `strombedarf-last` in der
Model Registry, mit dem Alias `challenger`. Die erste Version macht man in der
Oberfläche von Hand zum `champion`. Für die zweite Version trägt man in
`PARAMETER` die beste Kombination der Suche ein und startet einen Einzellauf.
Dann die Prüfung, sie vergleicht champion und challenger auf demselben Testteil
und schreibt das Ergebnis als Tags an den challenger:

```
docker run --rm --add-host=host.docker.internal:host-gateway -e MLFLOW_TRACKING_URI=http://host.docker.internal:5050 -e AUTOR=kuerzel --mount "type=bind,src=.,target=/work" team-strom:0.3 python pipeline.py --freigabe
```

Kriterium: modell_mape, kleiner ist besser, mindestens 1 % besser als der
champion und besser als naiv_mape. Die Kriterien stehen in `FREIGABE.md`. Den
Alias `champion` setzt danach ein Mensch in der Oberfläche.

<!-- AUFGABE Tag 12 A4.2: hier den Abschnitt „Ab Tag 12 mit Lockfile und .env“ ergänzen (team/DE/GRUPPENAUFGABE.md) -->

## Erwartetes Ergebnis

| Kennzahl                                                              | Wert                                                                                                        |
| --------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| MAPE Modell                                                           | 0.0251                                                                                                      |
| MAPE naiv (Last vor einer Woche)                                      | 0.0335                                                                                                      |
| RMSE Modell                                                           | 1734 MWh                                                                                                    |
| RMSE naiv                                                             | 2229 MWh                                                                                                    |
| Suche, beste Kombination                                              | learning_rate=0.1, max_iter=300, Validierung MAPE 0.0329                                                    |
| Suche, MAPE Modell auf dem Test                                       | 0.0250                                                                                                      |
| Freigabe, Version 2 (learning_rate=0.1, max_iter=300) gegen Version 1 | MAPE 0.0250 gegen 0.0251, Grenze 0.0249: nicht bestanden, Version 1 bleibt champion. Getestet am 20.11.2026 |

Modell und Metadaten liegen danach in `models/modell.pkl` und
`models/modell.json`.

## Aufbau

| Datei              | Aufgabe                                                                                    |
| ------------------ | ------------------------------------------------------------------------------------------ |
| `pipeline.py`      | Laden, vorbereiten, trainieren, bewerten, speichern. Einstellungen oben in `EINSTELLUNGEN` |
| `requirements.txt` | Paketversionen                                                                             |
| `Dockerfile`       | Entwicklungs-Image von Tag 4, hier nur zum Ausführen genutzt                               |

## Grenzen und bekannte Abweichungen

- Nur Kalender, Temperatur und frühere Last. Feiertage, Ferien und Wind- oder
  Solarstrom fehlen.
- Die Wetterdaten fragt die Pipeline jedes Mal neu ab. Bright Sky lieferte im
  Test für denselben Zeitraum leicht andere Temperaturen, je nachdem ob man zwei
  Jahre am Stück oder in Stücken abfragt. Dann ändert sich die Prüfsumme und der
  MAPE in der dritten Stelle.
- SMARD kann jüngere Werte nachträglich korrigieren.

## Team

<Namen>
