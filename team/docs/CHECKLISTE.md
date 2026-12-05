# Prinzipien-Checkliste für unser Team-Projekt

Name: <Ihr Name>, Team: <Teamname>, Projekt: <Use Case>, Stand: <Datum>

Jede Person füllt die Checkliste einzeln aus, für das Projekt ihres Teams.

Für jede Frage: Stand (ja, teilweise, nein), ein Beleg (Datei, Befehl oder
Stelle im Code) und der nächste Schritt. Die Kurstage in der letzten Spalte
sagen, wann das passende Werkzeug drankommt.

## Versionierung

| Nr. | Frage                                                                                                                  | Stand | Beleg | Nächster Schritt | Kurstag             |
| --- | ---------------------------------------------------------------------------------------------------------------------- | ----- | ----- | ---------------- | ------------------- |
| 1   | Hat der Code eine Version, sodass wir sagen können, welcher Stand ein Modell erzeugt hat?                              |       |       |                  | Git: Tag 11         |
| 2   | Ist der Datenstand eindeutig festgehalten: Zeitraum, Abfrage, Prüfsumme?                                               |       |       |                  | DVC: Tag 9 und 10   |
| 3   | Stehen alle Paketversionen fest, auch indirekte wie numpy?                                                             |       |       |                  | Tag 12              |
| 4   | Können wir zu jedem gespeicherten Modell sagen, mit welchen Daten, welchem Code und welchen Einstellungen es entstand? |       |       |                  | MLflow: Tag 6 bis 8 |

## Trennung von Experiment, Pipeline und Deployment

| Nr. | Frage                                                                       | Stand | Beleg | Nächster Schritt | Kurstag       |
| --- | --------------------------------------------------------------------------- | ----- | ----- | ---------------- | ------------- |
| 5   | Ist der Code, der regelmäßig läuft, getrennt vom Notebook zum Ausprobieren? |       |       |                  | heute         |
| 6   | Nutzt die Vorhersage denselben Code für die Merkmale wie das Training?      |       |       |                  | Tag 21 und 22 |
| 7   | Stehen alle Einstellungen an einer Stelle statt verstreut im Code?          |       |       |                  | heute         |

## Automatisierung

| Nr. | Frage                                                                                                                                                                | Stand | Beleg | Nächster Schritt | Kurstag           |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----- | ----- | ---------------- | ----------------- |
| 8   | Läuft die ganze Pipeline mit einem Befehl, ohne Klicks und ohne Zellen einzeln auszuführen?                                                                          |       |       |                  | heute             |
| 9   | Kommt die Pipeline ohne Handgriffe aus, also ohne Dateien von Hand zu kopieren, umzubenennen oder zu verschicken? Als Beleg die Handgriffe nennen, die es noch gibt. |       |       |                  | CI: Tag 13 und 14 |
| 10  | Bricht die Pipeline mit einer klaren Meldung ab, wenn Daten fehlen oder eine Schnittstelle nicht antwortet?                                                          |       |       |                  | Tag 24            |

## Dokumentation und Wiederholbarkeit

| Nr. | Frage                                                                                                                                                                                       | Stand | Beleg | Nächster Schritt | Kurstag |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----- | ----- | ---------------- | ------- |
| 11  | Hat ein anderes Team unser Ergebnis nur mit der README nachgebaut? Wie weit lag es daneben? (Falls noch unbekannt: eintragen, was ihr selbst beim Nachbau des anderen Projekts erlebt habt) |       |       |                  | heute   |
| 12  | Beschreibt die README erwartetes Ergebnis, Datenquelle mit Lizenz und die Grenzen des Modells?                                                                                              |       |       |                  | heute   |

## Die größte Lücke aus meiner Sicht

<Drei Sätze: Welche Lücke ist für unser Projekt am gefährlichsten, was passiert,
wenn wir sie nicht schließen, und wann schließen wir sie?>
