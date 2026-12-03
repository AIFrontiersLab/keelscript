"""Metric Ingestor.

A lightweight Python agent running on each training node. It hooks into the training loop via callbacks to capture loss, gradient norms, and learning rates at every step.
"""

from training_stability_observatory.components.metric_ingestor.adapter import ROLE, build
from training_stability_observatory.components.metric_ingestor.config import CONFIG, MetricIngestorConfig
from training_stability_observatory.components.metric_ingestor.errors import MetricIngestorError
from training_stability_observatory.components.metric_ingestor.service import MetricIngestorService

__all__ = ["CONFIG", "ROLE", "build", "MetricIngestorConfig", "MetricIngestorError", "MetricIngestorService"]
