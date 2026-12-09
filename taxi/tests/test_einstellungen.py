# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09
"""Tests für fahrtdauer/einstellungen.py: params.yaml lesen und prüfen."""

from pathlib import Path

import pytest

from fahrtdauer.einstellungen import einstellungen_lesen

TAXI = Path(__file__).resolve().parents[1]


def test_liest_params_yaml_im_aktuellen_ordner(tmp_path, monkeypatch):
    # dvc repro startet die Stufen im Ordner taxi/, dort liegt params.yaml
    monkeypatch.chdir(tmp_path)
    (tmp_path / "params.yaml").write_text("monat: 2024-03\ntrainieren:\n  seed: 7\n", encoding="utf-8")
    assert einstellungen_lesen() == {"monat": "2024-03", "trainieren": {"seed": 7}}


def test_liest_eine_angegebene_datei(tmp_path):
    datei = tmp_path / "andere.yaml"
    datei.write_text("seed: 42\n", encoding="utf-8")
    assert einstellungen_lesen(datei) == {"seed": 42}


@pytest.mark.parametrize("inhalt", ["", "- eins\n- zwei\n", "nur ein Satz\n"])
def test_ohne_mapping_klare_fehlermeldung(tmp_path, inhalt):
    # Leere Datei, Liste oder Text statt Schlüssel: lieber gleich abbrechen als später mit KeyError
    datei = tmp_path / "params.yaml"
    datei.write_text(inhalt, encoding="utf-8")
    with pytest.raises(ValueError, match="YAML-Mapping"):
        einstellungen_lesen(datei)


def test_fehlende_datei(tmp_path):
    with pytest.raises(FileNotFoundError):
        einstellungen_lesen(tmp_path / "gibt_es_nicht.yaml")


def test_params_yaml_im_repo_hat_monat_und_training():
    einstellungen = einstellungen_lesen(TAXI / "params.yaml")
    assert set(einstellungen) == {"monat", "trainieren"}
    assert isinstance(einstellungen["monat"], str)  # nicht als Datum gelesen: 2024-02 bleibt Text
