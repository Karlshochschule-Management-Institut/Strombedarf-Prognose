# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-03
"""Gemeinsame Hilfen für die Tests: kleines Beispiel-Datenset und ein MLflow-Ersatz.

Die Tests laufen ohne Internet und ohne MLflow-Server. Statt mlflow steht ein Ersatz in
sys.modules, der sich jeden Aufruf merkt, mit einer kleinen Registry (MlflowClient).
So laufen die Tests vor und nach den Aufgaben.
"""

import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Ordner taxi/ in den Suchpfad, damit "import fahrtdauer" klappt
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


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
        self.modelle = {}  # Version -> Modell, für load_model

    def _log_model(self, *args, **kwargs):
        self.aufrufe.append(("sklearn.log_model", args, kwargs))
        version = None
        if kwargs.get("registered_model_name"):
            version = str(len(self.modelle) + 1)
            self.modelle[version] = args[0]
            self.registry.versionen[version] = types.SimpleNamespace(version=version, tags={})
        return types.SimpleNamespace(registered_model_version=version)

    def _load_model(self, uri):
        """models:/<Name>@<Alias> oder models:/<Name>/<Version>."""
        self.aufrufe.append(("sklearn.load_model", (uri,), {}))
        rest = uri.split("/", 1)[1]
        version = self.registry.aliase[rest.split("@")[1]] if "@" in rest else rest.split("/")[1]
        return self.modelle[version]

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

    def metriken(self):
        werte = {}
        for name, args, kwargs in self.aufrufe:
            if name == "log_metric":
                werte[args[0]] = args[1]
            if name == "log_metrics":
                werte.update(args[0])
        return werte


class MlflowException(Exception):
    pass


class RegistryErsatz:
    """Der Teil von MlflowClient, den registry.py und freigabe.py brauchen."""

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


@pytest.fixture
def mlflow_ersatz(monkeypatch):
    ersatz = MlflowErsatz()
    monkeypatch.setitem(sys.modules, "mlflow", ersatz)
    monkeypatch.setitem(sys.modules, "mlflow.sklearn", ersatz.sklearn)
    monkeypatch.setitem(sys.modules, "mlflow.exceptions", ersatz.exceptions)
    for modul in [m for m in sys.modules if m.startswith("fahrtdauer")]:
        monkeypatch.delitem(sys.modules, modul)
    return ersatz


@pytest.fixture
def fahrten():
    """300 erfundene Fahrten im Format der Green-Taxi-Daten, darunter einige ungültige."""
    rng = np.random.default_rng(0)
    n = 300
    start = pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, 30 * 24 * 60, n), unit="min")
    distanz = rng.uniform(0.3, 12, n)
    dauer = 3 + 4 * distanz + rng.normal(0, 2, n)
    dauer[:5] = [0.5, 70, 120, -3, 0.2]  # unter 1 oder über 60 Minuten: fliegen raus
    df = pd.DataFrame(
        {
            "lpep_pickup_datetime": start,
            "lpep_dropoff_datetime": start + pd.to_timedelta(dauer, unit="min"),
            "PULocationID": rng.integers(1, 20, n),
            "DOLocationID": rng.integers(1, 20, n),
            "trip_distance": distanz,
            "passenger_count": rng.integers(1, 4, n).astype(float),
            "fare_amount": 3 + 2.5 * distanz,
            "total_amount": 5 + 2.5 * distanz,
        }
    )
    df.loc[5, "passenger_count"] = np.nan  # Lücke: fliegt raus
    return df
