# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04
"""Tests für team/pipeline.py: Laden, Merkmale, Training, Suche, Registry und Freigabe.

Laufen ohne Internet und ohne MLflow-Server (siehe conftest.py) und prüfen nur Funktionen,
die es schon gibt. Offene Aufgaben (# AUFGABE) ändern daran nichts.
"""

import json
import pickle
import types

import pandas as pd
import pytest


@pytest.fixture
def daten(pipeline):
    df, datenstand = pipeline.laden()
    return df, datenstand


def test_pruefsumme_gleich_fuer_gleiche_daten(pipeline):
    df = pd.DataFrame({"a": [1, 2, 3]})
    assert pipeline.pruefsumme(df) == pipeline.pruefsumme(df.copy())
    assert pipeline.pruefsumme(df) != pipeline.pruefsumme(df.assign(a=[1, 2, 4]))


def test_json_holen_versucht_es_bei_serverfehlern_erneut(pipeline, monkeypatch):
    antworten = iter([503, 502, 200])
    aufrufe = []

    def get(url, params=None, timeout=None):
        code = next(antworten)
        aufrufe.append(code)
        return types.SimpleNamespace(status_code=code, raise_for_status=lambda: None, json=lambda: {"ok": True})

    monkeypatch.setattr(pipeline.requests, "get", get)
    monkeypatch.setattr(pipeline.time, "sleep", lambda s: None)
    original = pipeline.json_holen_original  # im Fixture durch api_ersatz ersetzt
    assert original("https://example.invalid") == {"ok": True}
    assert aufrufe == [503, 502, 200]


def test_laden_verbindet_last_und_temperatur(daten, pipeline, tmp_path):
    df, datenstand = daten
    assert list(df.columns) == ["last_mwh", "temperatur"]
    assert datenstand["stunden"] == len(df) > 4000
    assert datenstand["sha256"] == pipeline.pruefsumme(df)
    assert (tmp_path / pipeline.DEFAULT_DATA_PATH).exists()


def test_vorbereiten_teilt_zeitlich(daten, pipeline):
    teile = pipeline.vorbereiten(daten[0])
    assert list(teile["X_train"].columns) == pipeline.MERKMALE
    assert teile["X_train"].index.max() < teile["X_test"].index.min()
    assert len(teile["X_test"]) == pytest.approx(8 * 7 * 24, abs=2)
    assert not teile["X_train"].isna().any().any()


def test_validierung_liegt_vor_dem_test(daten, pipeline):
    teile = pipeline.vorbereiten(daten[0])
    val = pipeline.validierung(teile, daten[0])
    assert val["X_train"].index.max() < val["X_test"].index.min()
    assert val["X_test"].index.max() < teile["X_test"].index.min()


def test_training_schlaegt_die_naive_prognose(daten, pipeline):
    teile = pipeline.vorbereiten(daten[0])
    modell = pipeline.trainieren(teile, max_iter=50)
    kennzahlen = pipeline.bewerten(modell, teile)
    assert set(kennzahlen) == {"modell_mape", "naiv_mape", "modell_rmse_mwh", "naiv_rmse_mwh"}
    assert kennzahlen["modell_mape"] < kennzahlen["naiv_mape"]


def test_speichern_legt_modell_und_metadaten_ab(pipeline, tmp_path):
    pipeline.speichern({"modell": 1}, {"code": "x"}, ziel=str(tmp_path / "m"))
    with open(tmp_path / "m/modell.pkl", "rb") as f:
        assert pickle.load(f) == {"modell": 1}
    assert json.loads((tmp_path / "m/modell.json").read_text(encoding="utf-8")) == {"code": "x"}


def test_main_einzellauf_registriert_challenger(pipeline, mlflow_ersatz, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--autor", "abc"])
    pipeline.main()
    assert mlflow_ersatz.laeufe()[0][0].endswith(" einzellauf")
    tags = next(args[0] for n, args, _ in mlflow_ersatz.aufrufe if n == "set_tags")
    assert tags == {"team": pipeline.TEAM, "autor": "abc", "zweck": "einzellauf"}
    assert "sklearn.log_model" in mlflow_ersatz.namen()
    assert mlflow_ersatz.registry.aliase == {"challenger": "1"}
    assert (tmp_path / "models/modell.pkl").exists()
    assert "ist jetzt challenger" in capsys.readouterr().out


def test_main_suche_hat_einen_kindlauf_pro_kombination(pipeline, mlflow_ersatz, monkeypatch, capsys):
    monkeypatch.setattr(pipeline, "RASTER", {"max_iter": [20, 40]})
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--suche"])
    pipeline.main()
    laeufe = mlflow_ersatz.laeufe()
    assert laeufe[0][0].endswith(" suche") and not laeufe[0][1]
    assert [name for name, nested in laeufe if nested] == ["max_iter=20", "max_iter=40"]
    assert "Beste Kombination:" in capsys.readouterr().out


def _zwei_versionen(pipeline, mlflow_ersatz, monkeypatch):
    monkeypatch.setattr("sys.argv", ["pipeline.py"])
    pipeline.main()
    monkeypatch.setattr(pipeline, "PARAMETER", {"max_iter": 300})
    pipeline.main()
    mlflow_ersatz.registry.aliase["champion"] = "1"


def test_freigabe_schreibt_ergebnis_an_den_challenger(pipeline, mlflow_ersatz, monkeypatch, capsys):
    _zwei_versionen(pipeline, mlflow_ersatz, monkeypatch)
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--freigabe"])
    pipeline.main()
    tags = mlflow_ersatz.registry.versionen["2"].tags
    assert tags["pruefung_ergebnis"] in {"bestanden", "nicht bestanden"}
    assert "pruefung_" + pipeline.ZIEL in tags
    assert "Ergebnis:" in capsys.readouterr().out


def test_freigabe_ohne_champion_oder_mit_derselben_version(pipeline, mlflow_ersatz, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--freigabe"])
    pipeline.main()
    assert "Keine Version" in capsys.readouterr().out
    mlflow_ersatz.registry.versionen["1"] = types.SimpleNamespace(version="1", tags={})
    mlflow_ersatz.registry.aliase.update({"champion": "1", "challenger": "1"})
    pipeline.main()
    assert "dieselbe Version" in capsys.readouterr().out


def test_freigabe_wenn_groesser_besser_ist(pipeline, mlflow_ersatz, monkeypatch, capsys):
    _zwei_versionen(pipeline, mlflow_ersatz, monkeypatch)
    monkeypatch.setattr(pipeline, "KLEINER_IST_BESSER", False)
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--freigabe"])
    pipeline.main()
    assert "Grenze für den challenger" in capsys.readouterr().out
