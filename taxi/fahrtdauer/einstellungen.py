#!/usr/bin/env python
import os
import yaml

DEFAULT_CONFIG_FILE = "params.yaml"


def einstellungen_lesen(config_file: str | os.PathLike[str] = DEFAULT_CONFIG_FILE) -> dict:
    with open(config_file, "r", encoding="utf-8") as f:
        einstellungen = yaml.safe_load(f)
    if not isinstance(einstellungen, dict):
        raise ValueError(f"{config_file} muss ein YAML-Mapping enthalten")
    return einstellungen
