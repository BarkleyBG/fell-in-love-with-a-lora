"""Load pipeline.yaml and merge CLI argument overrides."""

import argparse
from pathlib import Path
from typing import Optional

import yaml

from src.utils.paths import project_root


def load_config(config_path: Optional[Path] = None) -> dict:
    """Load pipeline.yaml from the project config/ directory."""
    if config_path is None:
        config_path = project_root() / "config" / "pipeline.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def merge_cli_args(config: dict, args: argparse.Namespace) -> dict:
    """Overlay non-None argparse values onto config using dot-path keys.

    For example, an argparse dest of "source_url" maps to config["source"]["url"]
    if you define the arg with dest="source.url" and we split on ".".
    Simple flat overrides (no dots) are set at the top level.
    """
    for key, value in vars(args).items():
        if value is None:
            continue
        parts = key.split(".")
        target = config
        for part in parts[:-1]:
            target = target.setdefault(part, {})
        target[parts[-1]] = value
    return config
