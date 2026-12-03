"""Static configuration for the Metric Ingestor component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricIngestorConfig:
    name: str = "metric_ingestor"
    display_name: str = 'Metric Ingestor'
    role: str = "ingest"
    interface: str = 'Pushes JSON payloads to a local buffer, then flushes to Kafka/Redis Stream every N steps.'
    responsibility: str = 'A lightweight Python agent running on each training node. It hooks into the training loop via callbacks to capture loss, gradient norms, and learning rates at every step.'
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = True
    enforce_sorted_output: bool = False


CONFIG = MetricIngestorConfig()
