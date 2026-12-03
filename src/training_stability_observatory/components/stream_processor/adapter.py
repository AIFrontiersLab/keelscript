"""Port and registry adapter for Stream Processor.

Interface from the architecture specification: ``Kafka Consumer Group. Outputs enriched events to the Anomaly Detector.``
"""

from __future__ import annotations

from typing import Protocol

from training_stability_observatory.components.stream_processor.config import CONFIG
from training_stability_observatory.components.stream_processor.service import StreamProcessorService
from training_stability_observatory.domain.models import PipelineContext

ROLE = CONFIG.role


class StreamProcessorPort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> StreamProcessorService:
    return StreamProcessorService(services)
