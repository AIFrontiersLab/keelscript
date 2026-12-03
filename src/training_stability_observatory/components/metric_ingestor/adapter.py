"""Port and registry adapter for Metric Ingestor.

Interface from the architecture specification: ``Pushes JSON payloads to a local buffer, then flushes to Kafka/Redis Stream every N steps.``
"""

from __future__ import annotations

from typing import Protocol

from training_stability_observatory.components.metric_ingestor.config import CONFIG
from training_stability_observatory.components.metric_ingestor.service import MetricIngestorService
from training_stability_observatory.domain.models import PipelineContext

ROLE = CONFIG.role


class MetricIngestorPort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> MetricIngestorService:
    return MetricIngestorService(services)
