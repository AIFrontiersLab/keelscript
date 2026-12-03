"""Errors raised by Metric Ingestor. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from training_stability_observatory.kernel.errors import StageError


class MetricIngestorError(StageError):
    code = "metric_ingestor_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("metric_ingestor", message, retryable=retryable, details=details)


class MetricIngestorContractViolation(MetricIngestorError):
    code = "metric_ingestor_contract_violation"
