"""Tests für die Freigabe-Regel in team/freigabe_ci.py."""

import importlib
import sys

import pytest


@pytest.fixture
def freigabe(pipeline, monkeypatch):
    """freigabe_ci neu laden, damit es die Test-Pipeline benutzt."""
    monkeypatch.delitem(sys.modules, "freigabe_ci", raising=False)
    return importlib.import_module("freigabe_ci")


def test_kleiner_ist_besser(freigabe, pipeline, monkeypatch):
    monkeypatch.setattr(pipeline, "KLEINER_IST_BESSER", True)
    monkeypatch.setattr(pipeline, "MINDESTENS_BESSER", 0.02)
    assert freigabe.besser(97, 100)  # 3 % besser: reicht
    assert not freigabe.besser(99, 100)  # 1 % besser: reicht nicht


def test_genau_an_der_grenze(freigabe, pipeline, monkeypatch):
    monkeypatch.setattr(pipeline, "KLEINER_IST_BESSER", True)
    monkeypatch.setattr(pipeline, "MINDESTENS_BESSER", 0.02)
    assert freigabe.besser(98, 100)  # genau 2 % besser: reicht


def test_ohne_modelldatei_kein_modell(freigabe, tmp_path):
    assert freigabe.laden_modell(str(tmp_path)) is None


def test_parameter_aus_params_yaml(freigabe, tmp_path):
    (tmp_path / "params.yaml").write_text("trainieren:\n  max_iter: 50\n", encoding="utf-8")
    assert freigabe.parameter() == {"max_iter": 50}
