"""Pre- and post-conditions for Metric Ingestor.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from training_stability_observatory.components.metric_ingestor.config import MetricIngestorConfig
from training_stability_observatory.components.metric_ingestor.errors import MetricIngestorContractViolation
from training_stability_observatory.components.metric_ingestor.models import MetricIngestorInput


def validate_input(ctx, config: MetricIngestorConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise MetricIngestorContractViolation(
            "too many candidates for metric_ingestor",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: MetricIngestorInput, config: MetricIngestorConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise MetricIngestorContractViolation("duplicate candidate ids after metric_ingestor")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise MetricIngestorContractViolation(
                "metric_ingestor introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise MetricIngestorContractViolation("metric_ingestor produced an unsorted ranking")
