"""Pre- and post-conditions for Stream Processor.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from training_stability_observatory.components.stream_processor.config import StreamProcessorConfig
from training_stability_observatory.components.stream_processor.errors import StreamProcessorContractViolation
from training_stability_observatory.components.stream_processor.models import StreamProcessorInput


def validate_input(ctx, config: StreamProcessorConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise StreamProcessorContractViolation(
            "too many candidates for stream_processor",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: StreamProcessorInput, config: StreamProcessorConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise StreamProcessorContractViolation("duplicate candidate ids after stream_processor")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise StreamProcessorContractViolation(
                "stream_processor introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise StreamProcessorContractViolation("stream_processor produced an unsorted ranking")
