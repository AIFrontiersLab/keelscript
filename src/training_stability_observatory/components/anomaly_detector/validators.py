"""Pre- and post-conditions for Anomaly Detector.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from training_stability_observatory.components.anomaly_detector.config import AnomalyDetectorConfig
from training_stability_observatory.components.anomaly_detector.errors import AnomalyDetectorContractViolation
from training_stability_observatory.components.anomaly_detector.models import AnomalyDetectorInput


def validate_input(ctx, config: AnomalyDetectorConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise AnomalyDetectorContractViolation(
            "too many candidates for anomaly_detector",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: AnomalyDetectorInput, config: AnomalyDetectorConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise AnomalyDetectorContractViolation("duplicate candidate ids after anomaly_detector")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise AnomalyDetectorContractViolation(
                "anomaly_detector introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise AnomalyDetectorContractViolation("anomaly_detector produced an unsorted ranking")
