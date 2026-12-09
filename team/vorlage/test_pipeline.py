# AUFGABE A4.2: eine Person kopiert diese Datei nach team/tests/test_vorlage.py, die andere legt team/tests/test_vorbereiten.py an
"""Tests für pipeline.py Ihres Team-Projekts. Kommt nach tests/test_pipeline.py.

Regeln: keine Daten aus dem Netz, keine Dateien aus daten/, jeder Test in unter einer Sekunde.
Bauen Sie sich stattdessen ein paar erfundene Zeilen, so wie sie laden() zurückgibt.
"""

import pandas as pd

from pipeline import pruefsumme  # später auch: from pipeline import vorbereiten


def test_pruefsumme_gleich_bei_gleichen_daten():
    a = pd.DataFrame({"wert": [1, 2, 3]})
    b = pd.DataFrame({"wert": [1, 2, 3]})
    assert pruefsumme(a) == pruefsumme(b)


def test_pruefsumme_anders_bei_anderen_daten():
    a = pd.DataFrame({"wert": [1, 2, 3]})
    b = pd.DataFrame({"wert": [1, 2, 4]})
    assert pruefsumme(a) != pruefsumme(b)


# Ideen für vorbereiten(), je nach Projekt:
# Strombedarf: Liegt der Test zeitlich nach dem Training? Fehlen nach dem Verschieben (shift) keine Werte?
# GitHub-Issues: Entfernt ohne_vorlage() die Überschriften und Ankreuzfelder? Kommt jede Klasse im Test vor?
# Predictive Maintenance: Hat der letzte Zyklus jeder Einheit Restlebensdauer 0? Wird bei der Obergrenze gekappt?
