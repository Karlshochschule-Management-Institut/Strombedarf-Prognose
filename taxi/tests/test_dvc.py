# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-03
"""Tests für die DVC-Stufen (Tag 9): holen, stufe_vorbereiten, stufe_trainieren, Vorlagen.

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


def _vorlagen():
    text = "".join(
        (TAXI / "vorlagen" / name).read_text(encoding="utf-8") for name in ["1-vorbereiten.yaml", "2-trainieren.yaml"]
    )
    return yaml.safe_load(text)


def test_vorlagen_ergeben_zwei_stufen_in_reihenfolge():
    stufen = _vorlagen()["stages"]
    assert list(stufen) == ["vorbereiten", "trainieren"]
    assert stufen["vorbereiten"]["outs"][0] in stufen["trainieren"]["deps"]  # trainieren nach vorbereiten
    assert stufen["trainieren"]["params"] == ["trainieren"]
    for stufe in stufen.values():
        modul = stufe["cmd"].removeprefix("python -m ").replace(".", "/") + ".py"
        assert (TAXI / modul).exists()
        assert modul in stufe["deps"]  # Code geändert: Stufe läuft neu
        code = [d for d in stufe["deps"] if d.startswith("fahrtdauer/")]
        assert all((TAXI / d).exists() for d in code)


def test_dvc_yaml_wie_die_vorlagen():
    dvc_yaml = TAXI / "dvc.yaml"
    if not dvc_yaml.exists():
        pytest.skip("A2 noch offen: dvc.yaml fehlt")
    with open(dvc_yaml, encoding="utf-8") as f:
        assert yaml.safe_load(f) == _vorlagen()


def test_nachholen_ist_die_pipeline_aus_den_vorlagen():
    """vorlagen/dvc-nachholen.yaml (Tag 10, ohne Stand von Tag 9) ist die Pipeline aus A2 von Tag 9."""
    with open(TAXI / "vorlagen" / "dvc-nachholen.yaml", encoding="utf-8") as f:
        assert yaml.safe_load(f) == _vorlagen()


def test_keine_zweite_dvc_yaml_in_den_vorlagen():
    """DVC liest jede dvc.yaml im Projekt als Pipeline, auch in vorlagen/."""
    assert not (TAXI / "vorlagen" / "dvc.yaml").exists()
