# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-03, updated 2026-12-04
"""Tests für die DVC-Stufen (ab Tag 9): holen, stufe_vorbereiten, stufe_trainieren, dvc.yaml.

Laufen ohne Internet und ohne DVC: Die Stufen sind normale Python-Module, die Tests
rufen sie in einem leeren Ordner auf, so wie dvc repro es tut.
"""

import importlib
import json
import pickle
from pathlib import Path

import pandas as pd
import pytest
import yaml

TAXI = Path(__file__).resolve().parents[1]


@pytest.fixture
def ordner(tmp_path, monkeypatch):
    """Leerer Arbeitsordner mit params.yaml, wie /work im Container."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "params.yaml").write_text(
        "trainieren:\n  test_size: 0.2\n  seed: 42\n  n_estimators: 3\n  max_depth: 4\n", encoding="utf-8"
    )
    return tmp_path


def test_holen_legt_den_monat_unter_festem_namen_ab(ordner, fahrten, monkeypatch, capsys):
    holen = importlib.import_module("fahrtdauer.holen")
    geholt = []

    def urlretrieve_ersatz(url, ziel):
        geholt.append(url)
        fahrten.to_parquet(ziel)

    monkeypatch.setattr(holen.urllib.request, "urlretrieve", urlretrieve_ersatz)
    monkeypatch.setattr("sys.argv", ["holen", "2024-02"])
    holen.main()
    assert geholt == [holen.URL.format(monat="2024-02")]
    assert (ordner / "daten/roh/fahrten.parquet").exists()
    assert capsys.readouterr().out.startswith(f"Rohdaten 2024-02: {len(fahrten)} Fahrten")


def test_stufen_vorbereiten_und_trainieren(ordner, fahrten, capsys):
    from fahrtdauer import stufe_trainieren, stufe_vorbereiten

    (ordner / "daten/roh").mkdir(parents=True)
    fahrten.to_parquet(ordner / "daten/roh/fahrten.parquet")

    stufe_vorbereiten.main()
    assert f"Vorbereitet: {len(fahrten) - 6} von {len(fahrten)} Fahrten" in capsys.readouterr().out
    assert len(pd.read_parquet(ordner / "daten/vorbereitet/fahrten.parquet")) == len(fahrten) - 6

    stufe_trainieren.main()
    assert "3 Bäume, Tiefe 4: RMSE" in capsys.readouterr().out
    metriken = json.loads((ordner / "metriken.json").read_text(encoding="utf-8"))
    assert set(metriken) == {"rmse_minuten", "fahrten"}
    assert metriken["fahrten"] == len(fahrten) - 6
    with open(ordner / "models/modell.pkl", "rb") as f:
        assert pickle.load(f).get_params()["randomforestregressor__n_estimators"] == 3


def test_params_yaml_hat_alle_einstellungen():
    with open(TAXI / "params.yaml", encoding="utf-8") as f:
        einstellungen = yaml.safe_load(f)["trainieren"]
    assert einstellungen == {"test_size": 0.2, "seed": 42, "n_estimators": 30, "max_depth": 20}


def dvc_stufen():
    with open(TAXI / "dvc.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["stages"]


def test_dvc_yaml_drei_stufen_in_reihenfolge():
    # Seit dem 04.12. (Team) lädt die Stufe holen die Rohdaten, vorher lagen sie schon im Ordner
    stufen = dvc_stufen()
    assert list(stufen) == ["holen", "vorbereiten", "trainieren"]
    assert stufen["holen"]["outs"] == ["daten/roh/fahrten.parquet"]
    assert stufen["holen"]["outs"][0] in stufen["vorbereiten"]["deps"]  # vorbereiten nach holen
    assert stufen["holen"]["params"] == ["monat"]
    assert stufen["vorbereiten"]["outs"][0] in stufen["trainieren"]["deps"]  # trainieren nach vorbereiten
    assert stufen["trainieren"]["params"] == ["trainieren"]
    assert stufen["trainieren"]["outs"] == ["models/modell.pkl"]  # protokoll.py liest dieses out aus dvc.lock
    for stufe in stufen.values():
        modul = stufe["cmd"].removeprefix("python -m ").replace(".", "/") + ".py"
        assert (TAXI / modul).exists()
        assert modul in stufe["deps"]  # Code geändert: Stufe läuft neu
        code = [d for d in stufe["deps"] if d.startswith("fahrtdauer/")]
        assert all((TAXI / d).exists() for d in code)


@pytest.mark.xfail(strict=True, reason="holen hängt von monat ab, bekommt ihn aber nicht: lädt immer 2024-01")
def test_holen_bekommt_den_monat_aus_params_yaml():
    # params: [monat] heißt nur: DVC startet holen neu, wenn monat sich ändert. Den Wert muss
    # der Befehl selbst bekommen, etwa mit python -m fahrtdauer.holen ${monat} (vars: params.yaml).
    # strict=True: Wird der Fehler behoben, schlägt dieser Test an, dann xfail entfernen.
    assert "${monat}" in dvc_stufen()["holen"]["cmd"]
