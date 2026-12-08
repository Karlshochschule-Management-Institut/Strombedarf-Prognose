## Was ändert sich?

Ein, zwei Sätze.

## Warum?

Welches Problem löst der Pull Request? Gibt es ein ADR oder eine Absprache dazu?

## Wie geprüft?

- [ ] Läuft: `dvc repro` oder `python pipeline.py`, im Container
- [ ] Kennzahlen vorher und nachher, falls sich Modell, Daten oder Einstellungen
      ändern (Ausgabe von `dvc metrics diff`)

## Checkliste

- [ ] Ein Thema pro Pull Request
- [ ] Keine Zugangsdaten im Code oder in Dateien
- [ ] Daten und Modelle mit DVC, nicht mit Git, und `dvc push` gemacht
- [ ] Einstellungen in `params.yaml`, nicht im Code
- [ ] Seed gesetzt, wo der Zufall mitspielt
- [ ] `__version__` erhöht, wenn sich der Code ändert
