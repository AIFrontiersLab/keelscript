"""Typed configuration: defaults in code, profiles in TOML, overrides from the environment."""

from training_stability_observatory.config.loader import load_settings
from training_stability_observatory.config.settings import Settings

__all__ = ["Settings", "load_settings"]
