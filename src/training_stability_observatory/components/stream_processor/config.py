"""Static configuration for the Stream Processor component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StreamProcessorConfig:
    name: str = "stream_processor"
    display_name: str = 'Stream Processor'
    role: str = "enrich"
    interface: str = 'Kafka Consumer Group. Outputs enriched events to the Anomaly Detector.'
    responsibility: str = 'Consumes metric streams. Maintains rolling windows (e.g., last 100 steps) for each training run. Calculates derived metrics: gradient variance, loss slope, and cosine similarity of gradients across nodes.'
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = False


CONFIG = StreamProcessorConfig()
