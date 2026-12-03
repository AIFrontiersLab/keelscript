"""Errors raised by Alert Router & Action Engine. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from training_stability_observatory.kernel.errors import StageError


class AlertRouterActionEngineError(StageError):
    code = "alert_router_action_engine_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("alert_router_action_engine", message, retryable=retryable, details=details)


class AlertRouterActionEngineContractViolation(AlertRouterActionEngineError):
    code = "alert_router_action_engine_contract_violation"
