"""Test für vorhersage.py mit einem einfachen Ersatzmodell, ohne Release und ohne Internet."""

import json
import pickle
import runpy
from pathlib import Path

from sklearn.dummy import DummyRegressor

SKRIPT = Path(__file__).parent.parent / "vorhersage.py"


def test_vorhersage_zeigt_mape_und_last(tmp_path, monkeypatch, capsys):
    ordner = tmp_path / "produktion"
    ordner.mkdir()
    modell = DummyRegressor(strategy="constant", constant=60000).fit([[0]], [60000])
    (ordner / "modell.pkl").write_bytes(pickle.dumps(modell))
    meta = {"code": "0.6.0", "kennzahlen": {"modell_mape": 0.0274}}
    (ordner / "modell.json").write_text(json.dumps(meta), encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    runpy.run_path(str(SKRIPT))

    ausgabe = capsys.readouterr().out
    assert "MAPE 0.0274" in ausgabe
    assert "60000 MWh" in ausgabe
