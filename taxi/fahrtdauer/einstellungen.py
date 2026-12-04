#!/usr/bin/env python

import yaml
import os

DEFAULT_EINSTELLUNGEN = {"test_size": 0.2, "seed": 42, "n_estimators": 30, "max_depth": 20}
DEFAULT_CONFIG_FILE = "params.yaml"
def einstellungen_lesen(config_file: str | os.PathLike[str] = DEFAULT_CONFIG_FILE):
    print(f"thisisourconfigfile: {config_file}")
    with open(config_file, "r", encoding="utf-8") as f:
      return yaml.safe_load(f)
