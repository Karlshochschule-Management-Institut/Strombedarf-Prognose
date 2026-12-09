# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09
"""Tests für die DVC-Seite von team/pipeline.py: Einstellungen, die drei Stufen, protokoll und main.

Laufen ohne Internet, ohne DVC und ohne MLflow-Server (siehe conftest.py). git und dvc ruft
protokoll() über subprocess auf; die Tests ersetzen subprocess.run durch eine Attrappe.
"""

import json
import pickle
import types
from pathlib import Path

import pytest
import yaml

TEAM = Path(__file__).resolve().parents[1]


# --- Einstellungen aus params.yaml ------------------------------------------------------------


def test_einstellungen_lesen_macht_trainieren_flach(pipeline, tmp_path):
    datei = tmp_path / "params.yaml"
    datei.write_text("seed: 7\ntest_wochen: 4\ntrainieren:\n  learning_rate: 0.2\n  max_iter: 50\n", encoding="utf-8")
    assert pipeline.einstellungen_lesen(datei) == {"seed": 7, "test_wochen": 4, "learning_rate": 0.2, "max_iter": 50}


def test_einstellungen_lesen_ohne_datei_gibt_leeres_dict(pipeline, tmp_path, capsys):
    assert pipeline.einstellungen_lesen(tmp_path / "fehlt.yaml") == {}
    assert "es gelten die Standardwerte" in capsys.readouterr().out


def test_params_yaml_im_repo_passt_zu_den_standardwerten(pipeline):
    # Jeder Schlüssel aus params.yaml muss in EINSTELLUNGEN vorkommen, sonst liest ihn niemand
    eingelesen = pipeline.einstellungen_lesen(TEAM / "params.yaml")
    assert set(eingelesen) <= set(pipeline.EINSTELLUNGEN)


# --- Die drei DVC-Stufen ----------------------------------------------------------------------


def test_stufen_holen_vorbereiten_trainieren_hintereinander(pipeline, tmp_path, capsys):
    pipeline.holen()
    assert (tmp_path / pipeline.ROH).exists()

    pipeline.stufe_vorbereiten()
    with open(tmp_path / pipeline.TEILE, "rb") as f:
        teile = pickle.load(f)
    assert set(teile) == {"X_train", "X_test", "y_train", "y_test"}

    pipeline.stufe_trainieren()
    assert (tmp_path / pipeline.MODELL_DVC).exists()
    kennzahlen = json.loads((tmp_path / pipeline.METRIKEN).read_text(encoding="utf-8"))
    assert pipeline.ZIEL in kennzahlen
    # auf vier Stellen gerundet, damit dvc metrics diff lesbar bleibt
    assert all(round(wert, 4) == wert for wert in kennzahlen.values())

    ausgabe = capsys.readouterr().out
    assert "Rohdaten:" in ausgabe and "Vorbereitet:" in ausgabe and "learning_rate=" in ausgabe


def test_dvc_yaml_passt_zu_den_dateien_in_pipeline(pipeline):
    with open(TEAM / "dvc.yaml", encoding="utf-8") as f:
        stufen = yaml.safe_load(f)["stages"]
    assert list(stufen) == ["holen", "vorbereiten", "trainieren"]
    assert stufen["holen"]["outs"] == [pipeline.ROH]
    assert stufen["vorbereiten"]["outs"] == [pipeline.TEILE]
    assert stufen["trainieren"]["outs"] == [pipeline.MODELL_DVC]
    assert list(stufen["trainieren"]["metrics"][0]) == [pipeline.METRIKEN]
    # jede Stufe braucht die Ausgabe der vorigen
    assert pipeline.ROH in stufen["vorbereiten"]["deps"]
    assert pipeline.TEILE in stufen["trainieren"]["deps"]


# --- dvc_md5 und protokoll --------------------------------------------------------------------


def lock_schreiben(ordner, md5="a" * 32):
    (ordner / "dvc.lock").write_text(
        yaml.safe_dump({"stages": {"holen": {"outs": [{"path": "daten/roh.parquet", "md5": md5}]}}}),
        encoding="utf-8",
    )


def test_dvc_md5_liest_die_pruefsumme_aus_dvc_lock(pipeline, tmp_path):
    lock_schreiben(tmp_path, md5="b" * 32)
    assert pipeline.dvc_md5(pipeline.ROH) == "b" * 32


def test_dvc_md5_ohne_eintrag_sagt_was_zu_tun_ist(pipeline, tmp_path):
    lock_schreiben(tmp_path)
    with pytest.raises(KeyError, match="Erst dvc repro"):
        pipeline.dvc_md5("gibt/es/nicht.parquet")


def befehle_ersetzen(pipeline, monkeypatch, *, git_status="", dvc_rc=0):
    """Ersetzt subprocess.run: git status, dvc status und git rev-parse antworten wie gewünscht."""
    aufrufe = []

    def run(befehl, **kwargs):
        aufrufe.append(befehl)
        if befehl[:2] == ["git", "status"]:
            return types.SimpleNamespace(returncode=0, stdout=git_status)
        if befehl[:2] == ["dvc", "status"]:
            return types.SimpleNamespace(returncode=dvc_rc, stdout="")
        if befehl[:2] == ["git", "rev-parse"]:
            return types.SimpleNamespace(returncode=0, stdout="c0ffee" + "0" * 34 + "\n")
        raise AssertionError(f"unerwarteter Befehl: {befehl}")

    monkeypatch.setattr(pipeline.subprocess, "run", run)
    return aufrufe


def test_protokoll_bricht_ab_wenn_etwas_nicht_committet_ist(pipeline, mlflow_ersatz, monkeypatch, capsys):
    aufrufe = befehle_ersetzen(pipeline, monkeypatch, git_status=" M pipeline.py")
    pipeline.protokoll("ab")
    assert "Erst git add und git commit" in capsys.readouterr().out
    assert aufrufe == [["git", "status", "--porcelain"]]  # dvc wird gar nicht erst gefragt
    assert mlflow_ersatz.laeufe() == []


def test_protokoll_bricht_ab_wenn_im_remote_daten_fehlen(pipeline, mlflow_ersatz, monkeypatch, capsys):
    befehle_ersetzen(pipeline, monkeypatch, dvc_rc=1)
    pipeline.protokoll("ab")
    assert "Erst dvc push" in capsys.readouterr().out
    assert mlflow_ersatz.laeufe() == []


def test_protokoll_haelt_commit_daten_und_kennzahlen_fest(pipeline, mlflow_ersatz, monkeypatch, tmp_path, capsys):
    befehle_ersetzen(pipeline, monkeypatch)
    lock_schreiben(tmp_path, md5="d" * 32)
    (tmp_path / pipeline.METRIKEN).write_text(json.dumps({"modell_mape": 0.025}), encoding="utf-8")

    pipeline.protokoll("ab")

    assert len(mlflow_ersatz.laeufe()) == 1
    tags = [args[0] for name, args, _ in mlflow_ersatz.aufrufe if name == "set_tags"][0]
    assert tags["autor"] == "ab" and tags["zweck"] == "dvc" and tags["team"] == pipeline.TEAM
    assert tags["git_commit"].startswith("c0ffee") and tags["daten_md5"] == "d" * 32
    assert ("log_metrics", ({"modell_mape": 0.025},), {}) in mlflow_ersatz.aufrufe
    assert ("log_artifact", ("dvc.lock",), {}) in mlflow_ersatz.aufrufe
    assert "Lauf protokolliert: Commit c0ffee0, Daten dddddddd" in capsys.readouterr().out


# --- main: welcher Schalter startet was -------------------------------------------------------


@pytest.mark.parametrize(
    ("argumente", "funktion"),
    [
        (["--holen"], "holen"),
        (["--stufe", "vorbereiten"], "stufe_vorbereiten"),
        (["--stufe", "trainieren"], "stufe_trainieren"),
        (["--protokoll"], "protokoll"),
    ],
)
def test_main_startet_die_richtige_stufe(pipeline, mlflow_ersatz, monkeypatch, argumente, funktion):
    gestartet = []
    for name in ["holen", "stufe_vorbereiten", "stufe_trainieren", "protokoll", "freigabe", "lauf", "suche"]:
        monkeypatch.setattr(pipeline, name, lambda *a, name=name: gestartet.append(name))
    monkeypatch.setattr("sys.argv", ["pipeline.py", *argumente])
    pipeline.main()
    assert gestartet == [funktion]
    assert mlflow_ersatz.laeufe() == []  # DVC-Stufen starten keinen MLflow-Lauf


def test_main_liest_die_angegebene_config(pipeline, monkeypatch, tmp_path):
    (tmp_path / "andere.yaml").write_text("trainieren:\n  max_iter: 42\n", encoding="utf-8")
    monkeypatch.setattr(pipeline, "holen", lambda: None)
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--config", "andere.yaml", "--holen"])
    pipeline.main()
    assert pipeline.EINSTELLUNGEN["max_iter"] == 42
