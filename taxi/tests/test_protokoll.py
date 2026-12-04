# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04
"""Tests für protokoll.py (Tag 10): den Stand von Git und DVC als Lauf in MLflow festhalten.

Laufen ohne Git, DVC und MLflow-Server: subprocess.run und mlflow sind ersetzt,
die Dateien der Pipeline liegen erfunden in einem leeren Ordner.
"""

import hashlib
import importlib
import json
import types

import pytest

COMMIT = "abc1234def5678abc1234def5678abc1234def56"


@pytest.fixture
def stand(tmp_path, monkeypatch):
    """Ordner wie /work nach dvc repro: .dvc-Datei, dvc.lock, params.yaml, metriken.json, Rohdaten."""
    monkeypatch.chdir(tmp_path)
    roh = tmp_path / "daten/roh"
    roh.mkdir(parents=True)
    (roh / "fahrten.parquet").write_bytes(b"erfundene Rohdaten")
    (roh / "fahrten.parquet.dvc").write_text(
        "outs:\n- md5: 8d7c4dbf00000000000000000000000a\n  size: 18\n  path: fahrten.parquet\n", encoding="utf-8"
    )
    (tmp_path / "dvc.lock").write_text(
        "schema: '2.0'\nstages:\n  trainieren:\n    cmd: python -m fahrtdauer.stufe_trainieren\n"
        "    outs:\n    - path: metriken.json\n      md5: 1111aaaa\n"
        "    - path: models/modell.pkl\n      md5: 2222bbbb\n",
        encoding="utf-8",
    )
    (tmp_path / "params.yaml").write_text(
        "trainieren:\n  test_size: 0.2\n  seed: 42\n  n_estimators: 30\n  max_depth: 15\n", encoding="utf-8"
    )
    (tmp_path / "metriken.json").write_text(json.dumps({"rmse_minuten": 5.0738, "fahrten": 48646}), encoding="utf-8")
    return tmp_path


def _befehle(monkeypatch, modul, offen="", cloud=0):
    """Ersetzt subprocess.run: git status, dvc status --cloud, git rev-parse."""
    aufgerufen = []

    def run(teile, capture_output=False, text=False):
        aufgerufen.append(teile)
        if teile[:2] == ["git", "status"]:
            return types.SimpleNamespace(returncode=0, stdout=offen)
        if teile[:2] == ["dvc", "status"]:
            return types.SimpleNamespace(returncode=cloud, stdout="")
        if teile[:2] == ["git", "rev-parse"]:
            return types.SimpleNamespace(returncode=0, stdout=COMMIT + "\n")
        raise AssertionError(teile)

    monkeypatch.setattr(modul.subprocess, "run", run)
    return aufgerufen


def test_verweigert_bei_aenderungen_ohne_commit(mlflow_ersatz, stand, monkeypatch, capsys):
    protokoll = importlib.import_module("fahrtdauer.protokoll")
    _befehle(monkeypatch, protokoll, offen=" M params.yaml")
    protokoll.main()
    assert "Es gibt Änderungen ohne Commit." in capsys.readouterr().out
    assert mlflow_ersatz.laeufe() == []


def test_verweigert_wenn_daten_im_remote_fehlen(mlflow_ersatz, stand, monkeypatch, capsys):
    protokoll = importlib.import_module("fahrtdauer.protokoll")
    aufgerufen = _befehle(monkeypatch, protokoll, cloud=1)
    protokoll.main()
    assert "Im Remote fehlen Daten. Erst dvc push" in capsys.readouterr().out
    assert ["dvc", "status", "--cloud", "--quiet"] in aufgerufen
    assert mlflow_ersatz.laeufe() == []


def test_protokolliert_commit_daten_und_modell(mlflow_ersatz, stand, monkeypatch, capsys):
    protokoll = importlib.import_module("fahrtdauer.protokoll")
    _befehle(monkeypatch, protokoll)
    protokoll.main()
    assert capsys.readouterr().out.strip() == "Lauf protokolliert: Commit abc1234, Daten 8d7c4dbf, RMSE 5.0738"

    [(name, _)] = mlflow_ersatz.laeufe()
    assert name.endswith(" dvc abc1234")
    tags = next(args[0] for n, args, _ in mlflow_ersatz.aufrufe if n == "set_tags")
    assert tags["zweck"] == "dvc"
    assert tags["git_commit"] == COMMIT
    assert tags["daten_md5"] == "8d7c4dbf00000000000000000000000a"
    assert tags["daten_sha256"] == hashlib.sha256(b"erfundene Rohdaten").hexdigest()
    assert tags["modell_md5"] == "2222bbbb"  # das out models/modell.pkl, nicht metriken.json
    assert tags["code"] == protokoll.__version__
    assert mlflow_ersatz.metriken() == {"rmse_minuten": 5.0738, "fahrten": 48646}
    assert ("set_experiment", ("taxi-fahrtdauer",), {}) in mlflow_ersatz.aufrufe
    assert ("log_artifact", ("dvc.lock",), {}) in mlflow_ersatz.aufrufe
    params = next(args[0] for n, args, _ in mlflow_ersatz.aufrufe if n == "log_params")
    assert params["max_depth"] == 15


def test_befehl_gibt_rueckgabewert_und_ausgabe(mlflow_ersatz):
    protokoll = importlib.import_module("fahrtdauer.protokoll")
    code, ausgabe = protokoll.befehl("python", "-c", "print(' hallo ')")
    assert (code, ausgabe) == (0, "hallo")
