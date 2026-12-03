"""Static configuration for the Anomaly Detector component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AnomalyDetectorConfig:
    name: str = "anomaly_detector"
    display_name: str = 'Anomaly Detector'
    role: str = "score"
    interface: str = 'REST API for rule configuration. Pushes alerts to the Alert Router.'
    responsibility: str = "Applies statistical models (e.g., Isolation Forest for multivariate outliers, EWMA for trend shifts) to the enriched metrics. Flags 'Warning' or 'Critical' states."
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = True


CONFIG = AnomalyDetectorConfig()
