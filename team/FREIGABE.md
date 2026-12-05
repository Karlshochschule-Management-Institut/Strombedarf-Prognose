# Freigabekriterien Team ...

Diese Datei liegt neben `pipeline.py`. Wir legen die Kriterien fest, bevor wir
die Zahlen sehen.

## Modell in der Registry

- Name: `...`
- Kennzahl, nach der wir entscheiden: `...` (besser ist: kleiner / größer)
- Version 2 bekommt diese Einstellung, die wir noch nie gerechnet haben: `...`
- Festgelegt um (Uhrzeit, bevor Version 2 läuft): ...

## Ein challenger wird nur champion, wenn

| Nr. | Kriterium                                                            | Grenze           | Wie geprüft                                       |
| --- | -------------------------------------------------------------------- | ---------------- | ------------------------------------------------- |
| 1   | Besser als der champion, auf denselben Testdaten                     | mindestens ... % | Kennzahlen beider Versionen in MLflow vergleichen |
| 2   | Besser als die einfache Prognose                                     | ...              | Kennzahl der einfachen Prognose im selben Lauf    |
| 3   | Herkunft dokumentiert: Tags `code` und `daten_sha256` an der Version | vorhanden        | Blick in die Registry                             |
| 4   | ...                                                                  | ...              | ...                                               |

Ideen für weitere Kriterien: Modellgröße, Dauer einer Vorhersage, keine Klasse
deutlich schlechter als beim champion, Daten nicht älter als ...

## Wer entscheidet

- Den Vergleich macht: ...
- Den Alias setzt eine zweite Person, nicht die, die trainiert hat: ...
- Die Entscheidung steht in einem Satz in der Beschreibung der Version.

## Rollback

- Wann: ...
- Wie: Alias `champion` zurück auf die vorige Version. Die vorige Version ist:
  ...

## Protokoll

| Datum | challenger | champion  | Ergebnis der Prüfung | Entscheidung, wer |
| ----- | ---------- | --------- | -------------------- | ----------------- |
|       | Version 2  | Version 1 |                      |                   |
