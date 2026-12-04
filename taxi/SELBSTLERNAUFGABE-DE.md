# Tag 9 · Selbstlernaufgabe: Ein neuer Monat

14:30–16:00 · Ordner `taxi/` · [Alle Aufgaben](../TASKS-DE.md) ·
[English](SELBSTLERNAUFGABE-EN.md)

Jede Person einzeln, in der Shell im Container wie im
[Mitmachtutorium](MITMACHTUTORIUM-DE.md).

## A5 · Ein neuer Monat

Nur Befehle, kein Code:

```bash
python -m fahrtdauer.holen 2024-02
dvc status
dvc add daten/roh/fahrten.parquet
dvc repro
dvc metrics diff
git add .
git commit -m "Taxi: Daten 2024-02"
git log --oneline
```

Drei Sätze: Was hat sich in der `.dvc`-Datei und in `dvc.lock` geändert,
welche Stufen liefen, und warum?

Zur Selbstkontrolle: Im Februar bleiben 48646 von 53577 Fahrten, der RMSE sinkt
von 5,0735 auf 5,0528.

## A6 · Was läuft wann neu, im Team-Projekt?

Grundlage: [`../team/dvc.yaml`](../team/dvc.yaml) aus A4. Tabelle mit fünf
Änderungen aus dem Projekt Strombedarf, etwa neue Rohdaten, eine Einstellung
in `params.yaml`, die Bereinigung, die README, ein Kommentar im Code:

| Änderung | vorbereiten | trainieren | Warum |
| --- | --- | --- | --- |
| Beispiel: `max_iter` in | nein | ja | `params: trainieren` steht nur |
| `params.yaml` | | | bei `trainieren` |

## Abgabe

Jede Person bis 23:59 unter *Aufgaben*.

- [ ] A5: Ausgaben von `dvc metrics diff` und `git log --oneline`
- [ ] A5: drei Sätze zu `.dvc`-Datei, `dvc.lock` und den Stufen
- [ ] A6: Tabelle mit fünf Änderungen
- [ ] KI-Nutzung (wofür, falls ja), ein Satz am Ende

Vorher prüfen:

- [ ] `dvc metrics diff` zeigt 5,0735 gegen 5,0528, mit 48646 Fahrten
- [ ] Der letzte Commit ist `Taxi: Daten 2024-02`
- [ ] Jede Zeile der Tabelle ist mit `deps` oder `params` aus
      `team/dvc.yaml` begründet
- [ ] Nur Linux mit Docker: `exit`, dann im Wurzelordner
      `sudo chown -R $USER .`

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
