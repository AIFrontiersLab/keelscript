"""Anomaly Detector.

Applies statistical models (e.g., Isolation Forest for multivariate outliers, EWMA for trend shifts) to the enriched metrics. Flags 'Warning' or 'Critical' states.
"""

from training_stability_observatory.components.anomaly_detector.adapter import ROLE, build
from training_stability_observatory.components.anomaly_detector.config import CONFIG, AnomalyDetectorConfig
from training_stability_observatory.components.anomaly_detector.errors import AnomalyDetectorError
from training_stability_observatory.components.anomaly_detector.service import AnomalyDetectorService

__all__ = ["CONFIG", "ROLE", "build", "AnomalyDetectorConfig", "AnomalyDetectorError", "AnomalyDetectorService"]
