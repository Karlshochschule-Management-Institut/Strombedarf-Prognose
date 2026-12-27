# Features unseres Projekts

## Entity

- Name in Feast: region
- Schlüsselspalte: region_id
- Was ist das in unserem Projekt? Deutschland

## Features

| Feature            | Bedeutung                                                                                           | Berechnet aus                        | Zeitstempel: wann ist der Wert bekannt?                                                                 | ttl                                                          |
| ------------------ | --------------------------------------------------------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| `stunde`           | Stunde des Tages (lokale Zeit)                                                                      | Zielzeitstempel H, `lokal.hour`      | Immer bekannt, sobald H bekannt ist                                                                     | keine nötig, weil dieses Feature nicht mit der Zeit veraltet |
| `wochentag`        | Wochentag, 0 = Montag                                                                               | Zielzeitstempel H, `lokal.dayofweek` | Immer bekannt, sobald H bekannt ist                                                                     | keine nötig                                                  |
| `monat`            | Monat des Jahres                                                                                    | Zielzeitstempel H, `lokal.month`     | Immer bekannt, sobald H bekannt ist                                                                     | keine nötig                                                  |
| `temperatur`       | Mittlere Lufttemperatur aus Hamburg, Berlin, Köln, Frankfurt, München, Messwert einer vollen Stunde | DWD über Bright Sky                  | Ende der Stunde, auf die sich der Messwert bezieht. Zur Zielstunde H gilt also der Wert der Stunde H-1. | 2 h                                                          |
| `last_vor_2_tagen` | Netzlast in MWh, 48 Stunden vor der Zielstunde                                                      | SMARD, Netzlast, `shift(48)`         | Anfang der Zielstunde H. Der Quellwert (Stunde H-48 h) ist schon ab H-47 h bekannt                      | 1 h                                                          |
| `last_vor_1_woche` | Netzlast in MWh, 168 Stunden vor der Zielstunde                                                     | SMARD, Netzlast, `shift(168)`        | Anfang der Zielstunde `H`. Der Quellwert (Stunde `H-168 h`) ist ab `H-167 h` bekannt.                   | `1 h`                                                        |


## Leakage-Check

Für jedes Feature ein Satz: Könnte es Information enthalten, die es zum
Vorhersagezeitpunkt noch nicht gibt? Wie verhindern wir das?

- stunde: Kein Leakage
- wochentag: Kein Leakage
- monat: Kein Leakage
- temperatur: Potenzielles Leakage, wenn tatsächliche zukünftige
  Temperaturmessungen verwendet werden.
- last_vor_2_tagen: Kein Leakage
- last_vor_1_woche: Kein Leakage

Das können wir verhindern, indem wir sicherstellen, dass historische Lastdaten
nicht aus der Zukunft stammen
## Test mit get_historical_features

```
region_id           event_timestamp  last_vor_2_tagen  last_vor_1_woche  temperatur_vorstunde
       DE 2024-11-20 08:00:00+00:00          70623.50           67271.0                  2.30
       DE 2025-01-15 18:00:00+00:00          73320.50           70094.5                  3.36
       DE 2024-12-01 12:00:00+00:00          63907.75           55028.0                  1.72
```

## Offene Fragen für Tag 22

- Welcher TTL-Wert ist angemessen?
- Welche Funktionen sollten im Online-Store verfügbar sein?
- Wie verhindere ich eine (Training-Serving Skew)?

**Konsistenz** 

## Konsistenz

Zeitpunkt: `JETZT = datetime(2026, 11, 2, 12, 30, tzinfo=timezone.utc)`, 1
Region (`DE`).

Der neueste Wert in Redis gehört zu 2026-11-01 22:00 und ist damit 14,5 Stunden
alt.

|                                | ohne ttl-Prüfung | mit ttl-Prüfung |
| ------------------------------ | ---------------- | --------------- |
| gleich                         | 0                | 0               |
| online ein Wert, Training leer | 1                | 0               |
| beide leer                     | 0                | 1               |
| sonst verschieden              | 0                | 0               |

Ohne Prüfung liefert Redis alte Werte (`last_vor_2_tagen` 48361.22,
`last_vor_1_woche` 45077.94,
`temperatur_vorstunde` 6.92), obwohl das Training dafür "Not a Number" (`NaN`)
sieht. Mit ttl-Prüfung
sind beide Seiten leer und stimmen überein.

Wenn kein gültiger Wert da ist, nutzt unsere Vorhersage den zuletzt bekannten
Wert, solange er nicht älter als 24 Stunden ist, und kennzeichnet ihn als
veraltet; ist er älter, liefert sie keine Prognose und meldet, dass Merkmale
fehlen.