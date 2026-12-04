# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04
"""Gemeinsame Hilfen für die Tests der Team-Pipeline: MLflow-Ersatz und erfundene Strom- und Wetterdaten.

Die Tests laufen ohne Internet und ohne MLflow-Server. Statt mlflow steht ein Ersatz in
sys.modules, der sich jeden Aufruf merkt, mit einer kleinen Registry (MlflowClient).
SMARD und Bright Sky ersetzt die Funktion api_ersatz. So laufen die Tests vor und nach den Aufgaben.
"""

import importlib
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Ordner team/ in den Suchpfad, damit "import pipeline" klappt
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Kurzer fester Zeitraum für die Tests: 30 Wochen, davon 8 Test und 8 Validierung
VON, BIS = "2026-04-06", "2026-11-02"


class MlflowException(Exception):
    pass


class RegistryErsatz:
    """Der Teil von MlflowClient, den als_challenger() und freigabe() brauchen."""

    def __init__(self):
        self.versionen = {}  # Version -> SimpleNamespace(version, tags)
        self.aliase = {}  # Alias -> Version
        self.beschreibungen = {}

    def update_model_version(self, name, version, description):
        self.beschreibungen[str(version)] = description

    def set_model_version_tag(self, name, version, key, value):
        self.versionen.setdefault(str(version), types.SimpleNamespace(version=str(version), tags={}))
        self.versionen[str(version)].tags[key] = value

    def set_registered_model_alias(self, name, alias, version):
        self.aliase[alias] = str(version)

    def get_model_version_by_alias(self, name, alias):
        if alias not in self.aliase:
            raise MlflowException(f"Registered model alias {alias} not found.")
        return self.versionen[self.aliase[alias]]


class _Lauf:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class MlflowErsatz(types.ModuleType):
    """Merkt sich alle Aufrufe statt sie an einen Server zu schicken."""

    def __init__(self):
        super().__init__("mlflow")
        self.aufrufe = []
        self.sklearn = types.ModuleType("mlflow.sklearn")
        self.sklearn.log_model = self._log_model
        self.sklearn.autolog = self._merken("sklearn.autolog")
        self.sklearn.load_model = self._load_model
        self.exceptions = types.ModuleType("mlflow.exceptions")
        self.exceptions.MlflowException = MlflowException
        self.registry = RegistryErsatz()
        self.MlflowClient = lambda: self.registry
        self.modelle = {}  # Version -> Modell

    def _log_model(self, modell, **kwargs):
        self.aufrufe.append(("sklearn.log_model", (modell,), kwargs))
        version = str(len(self.modelle) + 1)
        self.modelle[version] = modell
        self.registry.versionen[version] = types.SimpleNamespace(version=version, tags={})
        return types.SimpleNamespace(registered_model_version=version)

    def _load_model(self, uri):
        """models:/<Name>@<Alias>"""
        self.aufrufe.append(("sklearn.load_model", (uri,), {}))
        return self.modelle[self.registry.aliase[uri.split("@")[1]]]

    def _merken(self, name):
        def aufruf(*args, **kwargs):
            self.aufrufe.append((name, args, kwargs))

        return aufruf

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return self._merken(name)

    def start_run(self, *args, **kwargs):
        self.aufrufe.append(("start_run", args, kwargs))
        return _Lauf()

    def laeufe(self):
        """Alle start_run-Aufrufe als (run_name, nested)."""
        return [(kw.get("run_name"), kw.get("nested", False)) for name, _, kw in self.aufrufe if name == "start_run"]

    def namen(self):
        return [name for name, _, _ in self.aufrufe]


def api_ersatz(url, params=None, versuche=3):
    """Antwortet wie SMARD und Bright Sky, mit erfundenen Werten für den Zeitraum VON bis BIS."""
    zeiten = pd.date_range(VON, BIS, freq="h", tz="Europe/Berlin", inclusive="left")
    rng = np.random.default_rng(len(url))
    if url.endswith("index_hour.json"):
        return {"timestamps": [int(zeiten[0].value // 10**6)]}
    if "smard" in url:
        last = 50000 + 8000 * np.sin(2 * np.pi * zeiten.hour / 24) + rng.normal(0, 500, len(zeiten))
        return {"series": [[int(z.value // 10**6), float(w)] for z, w in zip(zeiten, last)]}
    temperatur = 12 + 6 * np.sin(2 * np.pi * zeiten.hour / 24) + rng.normal(0, 1, len(zeiten))
    return {"weather": [{"timestamp": z.isoformat(), "temperature": float(t)} for z, t in zip(zeiten, temperatur)]}


@pytest.fixture
def mlflow_ersatz(monkeypatch):
    ersatz = MlflowErsatz()
    monkeypatch.setitem(sys.modules, "mlflow", ersatz)
    monkeypatch.setitem(sys.modules, "mlflow.sklearn", ersatz.sklearn)
    monkeypatch.setitem(sys.modules, "mlflow.exceptions", ersatz.exceptions)
    monkeypatch.delitem(sys.modules, "pipeline", raising=False)
    return ersatz


@pytest.fixture
def pipeline(mlflow_ersatz, tmp_path, monkeypatch):
    """Die Team-Pipeline mit MLflow-Ersatz, erfundenen Daten und leerem Arbeitsordner."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    modul = importlib.import_module("pipeline")
    monkeypatch.setitem(modul.EINSTELLUNGEN, "daten_von", VON)
    monkeypatch.setitem(modul.EINSTELLUNGEN, "daten_bis", BIS)
    monkeypatch.setattr(modul, "json_holen_original", modul.json_holen, raising=False)
    monkeypatch.setattr(modul, "json_holen", api_ersatz)
    monkeypatch.setattr(modul, "datastore", modul.DEFAULT_DATA_PATH)
    return modul
