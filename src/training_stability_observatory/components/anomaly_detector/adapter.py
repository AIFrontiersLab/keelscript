"""Port and registry adapter for Anomaly Detector.

Interface from the architecture specification: ``REST API for rule configuration. Pushes alerts to the Alert Router.``
"""

from __future__ import annotations

from typing import Protocol

from training_stability_observatory.components.anomaly_detector.config import CONFIG
from training_stability_observatory.components.anomaly_detector.service import AnomalyDetectorService
from training_stability_observatory.domain.models import PipelineContext

ROLE = CONFIG.role


class AnomalyDetectorPort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> AnomalyDetectorService:
    return AnomalyDetectorService(services)
