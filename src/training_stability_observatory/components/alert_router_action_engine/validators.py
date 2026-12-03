"""Pre- and post-conditions for Alert Router & Action Engine.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from training_stability_observatory.components.alert_router_action_engine.config import AlertRouterActionEngineConfig
from training_stability_observatory.components.alert_router_action_engine.errors import AlertRouterActionEngineContractViolation
from training_stability_observatory.components.alert_router_action_engine.models import AlertRouterActionEngineInput


def validate_input(ctx, config: AlertRouterActionEngineConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise AlertRouterActionEngineContractViolation(
            "too many candidates for alert_router_action_engine",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: AlertRouterActionEngineInput, config: AlertRouterActionEngineConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise AlertRouterActionEngineContractViolation("duplicate candidate ids after alert_router_action_engine")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise AlertRouterActionEngineContractViolation(
                "alert_router_action_engine introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise AlertRouterActionEngineContractViolation("alert_router_action_engine produced an unsorted ranking")
