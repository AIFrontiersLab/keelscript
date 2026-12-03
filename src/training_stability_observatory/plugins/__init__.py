"""Extension points: stage factories and lifecycle hooks."""

from training_stability_observatory.plugins.hooks import HookManager
from training_stability_observatory.plugins.registry import StageRegistry

__all__ = ["HookManager", "StageRegistry"]
