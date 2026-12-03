"""Training Stability Observatory: governed reference service.

Training Stability Observatory architecture

Public entry points:

* ``build_container`` - wire the full object graph from settings.
* ``run`` - execute a single request and return the outcome as a dict.
"""

from training_stability_observatory.application.pipeline import run
from training_stability_observatory.container import build_container
from training_stability_observatory.version import __version__

__all__ = ["__version__", "build_container", "run"]
