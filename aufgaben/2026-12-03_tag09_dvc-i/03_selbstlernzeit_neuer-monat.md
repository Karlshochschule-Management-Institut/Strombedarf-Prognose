# Tag 9 · Donnerstag, 03.12.2026 · Teil 3: Selbstlernzeit 14:30–16:00 – Ein neuer Monat

> Einzelabgabe heute bis **23:59** unter Aufgaben, jede Person für sich.
> Ordner: `taxi/`, in der Shell im Container (siehe `01_vormittag_mitmachen.md`,
> Abschnitt 0).

## Teil 1: Februar-Daten in die Pipeline

- [ ] Rohdaten vom Februar holen (die Datei heißt wieder `fahrten.parquet`):

  ```
  python -m fahrtdauer.holen 2024-02
  ```

- [ ] Fragen, was DVC bemerkt, dann aufnehmen und Pipeline laufen lassen:

  ```
  dvc status
  dvc add daten/roh/fahrten.parquet
  dvc repro
  ```

- [ ] Vergleichen und committen:

  ```
  dvc metrics diff
  git add .
  git commit -m "Taxi: Daten 2024-02"
  git log --oneline
  ```

- [ ] Nur Linux: `exit`, dann im Wurzelordner `sudo chown -R $USER .`

**Selbstkontrolle:** Im Februar bleiben 48646 von 53577 Fahrten. Der RMSE sinkt
von 5.0735 auf 5.0528.

## Teil 2: Was läuft wann neu, im Team-Projekt?

Grundlage: `team/dvc.yaml` aus der Gruppenarbeit. Fünf Änderungen aus dem
Projekt Strombedarf eintragen, z. B. neue Rohdaten, eine Einstellung in
`params.yaml`, eine Änderung an der Bereinigung, die README, ein Kommentar im
Code. Begründung jeweils mit `deps` und `params` aus der `dvc.yaml`.

---

## Abgabe (Vorlage zum Ausfüllen)

### Ausgabe von `dvc metrics diff`

```
<hier einfügen>
```

### Ausgabe von `git log --oneline`

```
<hier einfügen>
```

### Drei Sätze

Was hat sich in der `.dvc`-Datei und in `dvc.lock` geändert, welche Stufen
liefen, und warum?

1. …
2. …
3. …

### Tabelle: Was läuft wann neu?

| Änderung | vorbereiten | trainieren | Warum |
| --- | --- | --- | --- |
| Beispiel: `max_iter` in | nein | ja | `params: trainieren` steht nur |
| `params.yaml` | | | bei `trainieren` |
| 1. | | | |
| 2. | | | |
| 3. | | | |
| 4. | | | |
| 5. | | | |

### KI-Nutzung

Wofür habe ich KI genutzt (falls ja)? Ein Satz: …
