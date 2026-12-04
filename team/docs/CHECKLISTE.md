# Prinzipien-Checkliste für unser Team-Projekt

Name: <Ihr Name>, Team: <Teamname>, Projekt: <Use Case>, Stand: <Datum>

Jede Person füllt die Checkliste einzeln aus, für das Projekt ihres Teams.

Für jede Frage: Stand (ja, teilweise, nein), ein Beleg (Datei, Befehl oder
Stelle im Code) und der nächste Schritt. Die Kurstage in der letzten Spalte
sagen, wann das passende Werkzeug drankommt.

## Versionierung

| Nr. | Frage | Stand | Beleg | Nächster Schritt | Kurstag |
| --- | --- | --- | --- | --- | --- |
| 1 | Hat der Code eine Version, sodass wir sagen | | | | Git: Tag 11 |
| | können, welcher Stand ein Modell erzeugt hat? | | | | |
| 2 | Ist der Datenstand eindeutig festgehalten: | | | | DVC: Tag 9 und 10 |
| | Zeitraum, Abfrage, Prüfsumme? | | | | |
| 3 | Stehen alle Paketversionen fest, auch indirekte wie | | | | Tag 12 |
| | numpy? | | | | |
| 4 | Können wir zu jedem gespeicherten Modell | | | | MLflow: Tag 6 bis 8 |
| | sagen, mit welchen Daten, welchem Code | | | | |
| | und welchen Einstellungen es entstand? | | | | |

## Trennung von Experiment, Pipeline und Deployment

| Nr. | Frage | Stand | Beleg | Nächster Schritt | Kurstag |
| --- | --- | --- | --- | --- | --- |
| 5 | Ist der Code, der regelmäßig läuft, getrennt vom | | | | heute |
| | Notebook zum Ausprobieren? | | | | |
| 6 | Nutzt die Vorhersage denselben Code für die | | | | Tag 21 und 22 |
| | Merkmale wie das Training? | | | | |
| 7 | Stehen alle Einstellungen an einer Stelle statt | | | | heute |
| | verstreut im Code? | | | | |

## Automatisierung

| Nr. | Frage | Stand | Beleg | Nächster Schritt | Kurstag |
| --- | --- | --- | --- | --- | --- |
| 8 | Läuft die ganze Pipeline mit einem Befehl, ohne Klicks | | | | heute |
| | und ohne Zellen einzeln auszuführen? | | | | |
| 9 | Kommt die Pipeline ohne Handgriffe aus, | | | | CI: Tag 13 und 14 |
| | also ohne Dateien von Hand zu kopieren, | | | | |
| | umzubenennen oder zu verschicken? Als Beleg | | | | |
| | die Handgriffe nennen, die es noch gibt. | | | | |
| 10 | Bricht die Pipeline mit einer klaren Meldung ab, wenn | | | | Tag 24 |
| | Daten fehlen oder eine Schnittstelle nicht antwortet? | | | | |

## Dokumentation und Wiederholbarkeit

| Nr. | Frage | Stand | Beleg | Nächster Schritt | Kurstag |
| --- | --- | --- | --- | --- | --- |
| 11 | Hat ein anderes Team unser Ergebnis nur mit der README | | | | heute |
| | nachgebaut? Wie weit lag es daneben? (Falls noch | | | | |
| | unbekannt: eintragen, was ihr selbst beim Nachbau des | | | | |
| | anderen Projekts erlebt habt) | | | | |
| 12 | Beschreibt die README erwartetes Ergebnis, Datenquelle | | | | heute |
| | mit Lizenz und die Grenzen des Modells? | | | | |

## Die größte Lücke aus meiner Sicht

<Drei Sätze: Welche Lücke ist für unser Projekt am gefährlichsten, was passiert,
wenn wir sie nicht schließen, und wann schließen wir sie?>
