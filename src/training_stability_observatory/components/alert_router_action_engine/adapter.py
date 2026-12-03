"""Port and registry adapter for Alert Router & Action Engine.

Interface from the architecture specification: ``Webhooks and internal RPC calls.``
"""

from __future__ import annotations

from typing import Protocol

from training_stability_observatory.components.alert_router_action_engine.config import CONFIG
from training_stability_observatory.components.alert_router_action_engine.service import AlertRouterActionEngineService
from training_stability_observatory.domain.models import PipelineContext

ROLE = CONFIG.role


class AlertRouterActionEnginePort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> AlertRouterActionEngineService:
    return AlertRouterActionEngineService(services)
