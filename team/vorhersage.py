"""Vorhersage der Netzlast für eine Beispielstunde."""

import json
import pickle

import pandas as pd

import pipeline

BEISPIEL = {
    "stunde": 12,
    "wochentag": 0,
    "monat": 11,
    "temperatur": 8.0,
    "last_vor_2_tagen": 55000,
    "last_vor_1_woche": 56000,
}

with open("produktion/modell.pkl", "rb") as f:
    modell = pickle.load(f)
with open("produktion/modell.json", encoding="utf-8") as f:
    meta = json.load(f)

X = pd.DataFrame([BEISPIEL])[pipeline.MERKMALE]
last = modell.predict(X)[0]
print(f"Modell: Code {meta['code']}, MAPE {meta['kennzahlen']['modell_mape']}")
print(f"Vorhergesagte Last: {last:.0f} MWh")
