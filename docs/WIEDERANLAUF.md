# Wiederanlaufstrategie: Strombedarf-Prognose

Stand: 18.12.2026 | Team: Achabarek

## Die Pipeline in einem Satz

Am Anfang jeden Tag um 03:00 Uhr wird die Strombedarf-Pipeline automatisch durch
einen zeitgesteuerten Airflow-DAG gestartet. Airflow steuert und koordiniert die
einzelnen Tasks: den Datenabzug aus SMARD und Bright Sky, die Datenaufbereitung
und -validierung sowie das Modelltraining. Erst nach erfolgreicher Datenprüfung
werden die Daten mit DVC versioniert und für das Training verwendet. MLflow
erfasst die Trainingsparameter, Bewertungsmetriken und trainierten Modelle.
Anschließend wird das neue Modell mit dem aktuellen Champion verglichen und bei
ausreichender Modellqualität zur Freigabe vorgeschlagen.
## Schritt für Schritt


| Schritt                     | Was kann schiefgehen?                                                                                              | Was passiert automatisch?                                                                                                                                                                                                                    | Idempotent?                                                                                                                                | So startet ihr neu                                                                                       | Wer erfährt davon, wer entscheidet?                                                                             |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **Daten holen**             | SMARD oder Bright Sky nicht erreichbar, Timeout, Serverfehler, keine gemeinsamen Netzlast- und Wetterdaten.        | `json_holen()` wiederholt bei Serverfehlern 3-mal (10, 20, 30 s). Dann Airflow: 3 Retries, 1 Minute Pause, exponentiell. Danach schreibt `bei_fehler` eine FEHLER-Zeile in `meldungen.txt`.                                                  | **Ja.** `daten.parquet` wird bei jedem Lauf überschrieben, `von`/`bis` sind fest, `drop_duplicates("zeit")` entfernt doppelte Zeitstempel. | Task in Airflow mit Clear neu starten. Anderen Zeitraum: Trigger mit `von` und `bis`.                    | FEHLER-Zeile in `meldungen.txt` und Airflow-Log. Ich prüfe die Datenquelle und entscheide über den Neustart.    |
| **Daten prüfen**            | Weniger als 15000 Zeilen oder fehlende Werte.                                                                      | `ValueError`, `retries=0`. Die nachfolgenden Tasks bekommen `upstream_failed`.                                                                                                                                                               | **Ja.** Die Prüfung liest nur. Dieselben Daten ergeben dasselbe Ergebnis.                                                                  | Ursache im Airflow-Log prüfen, dann Daten holen mit Clear neu starten. Danach läuft der Prüftask erneut. | FEHLER-Zeile in `meldungen.txt` und Airflow-Log. Ich entscheide, ob die Daten neu geladen werden.               |
| **Daten veröffentlichen**   | kein eigener Schritt                                                                                               |                                                                                                                                                                                                                                              |                                                                                                                                            |                                                                                                          |                                                                                                                 |
| **Trainieren**              | Trainingsdaten fehlen, die Aufbereitung schlägt fehl oder das Training bricht ab.                                  | Nichts in Airflow. Das Training läuft über DVC oder den GitHub-Workflow training.yml, der von Hand gestartet wird. Schlägt er fehl, wird der Job rot. Der Seed 42 steht in params.yaml.                                                      | Nein. `lauf()` registriert bei jedem Lauf eine neue Modellversion in MLflow.                                                               | `dvc repro` oder `python pipeline.py --stufe trainieren`, nach Holen und Vorbereiten.                    | Der rote Job in GitHub Actions zeigt den Fehler. Ich entscheide, ob neu trainiert wird.                         |
| **Registrieren und prüfen** | MLflow ist nicht erreichbar, die Registrierung schlägt fehl, oder der Challenger ist nicht besser als der Champion | als_challenger() setzt den Alias challenger. freigabe() vergleicht Challenger und Champion auf denselben Testdaten und schreibt das Ergebnis als Tags an den Challenger. Er muss mindestens 1 % besser sein und die naive Prognose schlagen. | Prüfung: Ja, beliebig oft wiederholbar. Registrierung: Nein, jeder Lauf legt eine neue Version an.                                         | `python pipeline.py --freigabe` erneut ausführen.                                                        | Das Ergebnis steht in den pruefung-Tags in MLflow, und im CI wird der Job rot. Ich entscheide über die Freigabe |
| **Freigeben (champion)**    | Ein falsches Modell wird freigegeben, oder der Freigabe-Workflow schlägt fehl.                                     | Nichts. Eine Person setzt den Alias champion in MLflow oder startet den Workflow freigabe.yml in GitHub. Der erstellt ein Release modell-N als latest, nur aus Läufen auf main.                                                              | Ja, wiederholbar. Derselbe Lauf ergibt dasselbe Release modell-N. Ein zweiter Start für denselben Lauf bricht ab.                          | Den Alias in MLflow erneut setzen oder den Workflow erneut starten.                                      | Ich bin die Person, die freigibt, sieht das Ergebnis in MLflow oder GitHub                                      |

## Drei Fälle

**1. Die Datenquelle ist zwei Tage nicht erreichbar.** Was passiert am ersten
Tag, was am dritten? Fehlt danach ein Monat, und wie holt ihr ihn nach?
Am ersten Tag (03:00 Uhr) wiederholt `json_holen()` Serverfehler 3-mal (10, 20,
30 s). Danach wiederholt Airflow den Task `laden` bis zu 3-mal mit wachsender
Pause (1 Minute, exponentiell). Nach etwa zehn Minuten gilt der Task als
gescheitert, `bei_fehler` schreibt eine FEHLER-Zeile in `meldungen.txt`,
`pruefen` und `melden` bekommen `upstream_failed`. Am zweiten und dritten Tag
startet der Zeitplan jeden Tag um 03:00 einen neuen Lauf, der es von selbst
wieder versucht. Es fehlt danach kein Zeitraum, weil jeder Lauf dieselben Daten
(`von` bis `bis`) lädt und `daten.parquet` überschreibt. Nachholen ist deshalb
nur ein neuer Lauf: abwarten oder in Airflow Trigger. Der Neustart ist gefahrlos
wiederholbar. Beim Backfill `--max-active-runs 1` verwenden, weil alle Läufe in
dieselbe Datei schreiben.

**2. Das neue Modell ist schlechter als der champion.** Was passiert
automatisch, was nicht? Wo sieht man es?
Das Training registriert das Modell in MLflow, `als_challenger()` setzt den
Alias `challenger`, und `freigabe()` vergleicht challenger und champion auf
demselben Testteil. Das Ergebnis steht als Tags `pruefung_…` an der Version des
challengers. Der challenger muss mindestens 1 % besser sein als der champion und
besser als die naive Prognose. In GitHub Actions wird der Job `pruefen` rot,
wenn die Prüfung nicht bestanden ist, und dann wird kein Artefakt `pruefung`
hochgeladen. Nicht automatisch: Der champion wird nie ersetzt. Er bleibt aktiv.
Man sieht es in den MLflow-Tags und am roten Job in Actions.
**3. Das Modell in der App liefert plötzlich unsinnige Vorhersagen.** Wie kommt
ihr in wenigen Minuten auf das vorherige Modell zurück? Woher wisst ihr, welches
das war?
In MLflow wird der Alias `champion` auf die vorherige Version zurückgesetzt.
Welche das war, steht in der Versionsliste der Model registry. Im
Freigabe-Workflow in GitHub ist der champion das Release mit dem Etikett
"Latest". Für den Rollback wird das vorherige Release als Latest markiert. Es
gibt keine App. Die Vorhersagen laufen nachts als Batch, und der nächste
Batch-Lauf nutzt wieder das vorherige Modell.

## Was nie automatisch passieren darf

- **Den Champion setzen.** Eine Person setzt den Alias, weil ein geprüftes
  Modell nachts trotzdem versagen kann.
- **Freigabe von einem anderen Branch als main.** Das Modell würde sonst nicht
  zum Code auf main passen.
