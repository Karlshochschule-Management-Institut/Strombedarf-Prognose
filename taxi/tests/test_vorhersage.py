# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09
"""Tests für fahrtdauer/vorhersage.py: Modell und Metadaten laden, eine Fahrt vorhersagen.

Laufen ohne Internet, ohne MLflow und ohne trainierte Modelle aus models/: Jeder Test legt
sich in einem leeren Ordner (tmp_path) eine .pkl und die passende .json selbst an.
"""

import json
import pickle

import pandas as pd
import pytest

from fahrtdauer import vorhersage
from fahrtdauer.daten import bereinigen
from fahrtdauer.merkmale import MERKMALE, merkmale
from fahrtdauer.training import modell_bauen

METADATEN = {"code": "0.11.0", "daten": {"monat": "2024-01"}, "rmse_minuten": 5.0735}


class ModellAttrappe:
    """Steht für das echte Modell: sagt immer dieselbe Dauer voraus und merkt sich jede Eingabe.

    Die Eingaben stehen in der Klasse, nicht im Objekt: vorhersage.main() lädt eine Kopie aus
    der .pkl-Datei, und nur über die Klasse sieht der Test, was diese Kopie bekommen hat.
    """

    eingaben = []

    def __init__(self, dauer):
        self.dauer = dauer

    def predict(self, X):
        ModellAttrappe.eingaben.append(X)
        return [self.dauer]


@pytest.fixture(autouse=True)
def eingaben_leeren():
    ModellAttrappe.eingaben.clear()


def ablegen(ordner, modell, metadaten=METADATEN, name="taxi_pipeline_2024-01"):
    """Legt Modell und Metadaten nebeneinander ab, so wie pipeline.speichern() es tut."""
    ordner.mkdir(parents=True, exist_ok=True)
    pfad = ordner / f"{name}.pkl"
    with open(pfad, "wb") as f:
        pickle.dump(modell, f)
    (ordner / f"{name}.json").write_text(json.dumps(metadaten), encoding="utf-8")
    return pfad


def starten(monkeypatch, *argumente):
    """Ruft vorhersage.main() auf wie python -m fahrtdauer.vorhersage <argumente>."""
    monkeypatch.setattr("sys.argv", ["vorhersage", *argumente])
    vorhersage.main()


def test_beispielfahrt_hat_genau_die_merkmale():
    # Bekommt das Modell ein neues Merkmal, muss auch die Beispielfahrt es haben
    assert set(vorhersage.NEUE_FAHRT) == set(MERKMALE)


def test_ausgabe_mit_metadaten_und_gerundeter_dauer(tmp_path, monkeypatch, capsys):
    pfad = ablegen(tmp_path, ModellAttrappe(12.345))
    starten(monkeypatch, "--modell", str(pfad))
    assert capsys.readouterr().out == (
        "Modell: Daten 2024-01, Code 0.11.0, RMSE 5.0735\nVorhergesagte Fahrtdauer: 12.3 Minuten\n"
    )


def test_modell_bekommt_die_merkmale_der_beispielfahrt(tmp_path, monkeypatch):
    starten(monkeypatch, "--modell", str(ablegen(tmp_path, ModellAttrappe(10.0))))
    # Genau ein Aufruf, eine Zeile, Orte als Text wie im Training (merkmale.py)
    assert ModellAttrappe.eingaben == [
        [{"PULocationID": "74", "DOLocationID": "75", "trip_distance": 2.5, "passenger_count": 1}]
    ]


def test_ohne_argument_liest_es_aus_models(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    ablegen(tmp_path / "models", ModellAttrappe(7.0))
    starten(monkeypatch)
    assert "Vorhergesagte Fahrtdauer: 7.0 Minuten" in capsys.readouterr().out


def test_metadaten_kommen_aus_der_json_neben_dem_modell(tmp_path, monkeypatch, capsys):
    februar = METADATEN | {"daten": {"monat": "2024-02"}, "rmse_minuten": 5.0528}
    pfad = ablegen(tmp_path / "anderswo", ModellAttrappe(9.0), februar, name="taxi_pipeline_2024-02")
    starten(monkeypatch, "--modell", str(pfad))
    assert "Modell: Daten 2024-02, Code 0.11.0, RMSE 5.0528" in capsys.readouterr().out


def test_ohne_metadaten_bricht_es_vor_der_vorhersage_ab(tmp_path, monkeypatch, capsys):
    pfad = ablegen(tmp_path, ModellAttrappe(9.0))
    pfad.with_suffix(".json").unlink()
    with pytest.raises(FileNotFoundError):
        starten(monkeypatch, "--modell", str(pfad))
    assert ModellAttrappe.eingaben == []
    assert capsys.readouterr().out == ""


def test_ohne_modell_bricht_es_ab(tmp_path, monkeypatch):
    with pytest.raises(FileNotFoundError):
        starten(monkeypatch, "--modell", str(tmp_path / "gibt_es_nicht.pkl"))


def test_mit_echtem_modell_aus_dem_training(tmp_path, monkeypatch, capsys, fahrten):
    # Ein kleines echtes Modell, gebaut wie in der Pipeline: bereinigen, merkmale, modell_bauen
    df = bereinigen(fahrten)
    modell = modell_bauen({"n_estimators": 5, "max_depth": 4, "seed": 42})
    modell.fit(merkmale(df), df["duration"])
    starten(monkeypatch, "--modell", str(ablegen(tmp_path, modell)))

    zeile = capsys.readouterr().out.splitlines()[1]
    dauer = float(zeile.removeprefix("Vorhergesagte Fahrtdauer: ").removesuffix(" Minuten"))
    erwartet = modell.predict(merkmale(pd.DataFrame([vorhersage.NEUE_FAHRT])))[0]
    assert dauer == round(erwartet, 1)
    # Ein Random Forest mittelt Dauern aus dem Training, er kann nichts außerhalb vorhersagen
    assert df["duration"].min() <= dauer <= df["duration"].max()
