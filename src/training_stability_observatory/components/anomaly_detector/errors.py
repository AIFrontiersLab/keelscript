"""Errors raised by Anomaly Detector. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from training_stability_observatory.kernel.errors import StageError


class AnomalyDetectorError(StageError):
    code = "anomaly_detector_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("anomaly_detector", message, retryable=retryable, details=details)


class AnomalyDetectorContractViolation(AnomalyDetectorError):
    code = "anomaly_detector_contract_violation"
