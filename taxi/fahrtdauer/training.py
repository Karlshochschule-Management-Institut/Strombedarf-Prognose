"""Schritt 2 der Pipeline: aufteilen, Modell bauen, bewerten."""

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
# CACHE CHECK


def aufteilen(X, y, einstellungen):
    """Teilt in Training und Test, immer gleich dank Seed."""
    return train_test_split(X, y, test_size=einstellungen["test_size"], random_state=einstellungen["seed"])


def modell_bauen(einstellungen):
    """Vorverarbeitung und Modell als eine Pipeline."""
    return make_pipeline(
        DictVectorizer(),
        RandomForestRegressor(
            n_estimators=einstellungen["n_estimators"],
            max_depth=einstellungen["max_depth"],
            n_jobs=-1,
            random_state=einstellungen["seed"],
        ),
    )


def rmse(modell, X, y):
    """Mittlerer Fehler in Minuten."""
    return float(np.sqrt(mean_squared_error(y, modell.predict(X))))
