"""Static configuration for the Alert Router & Action Engine component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AlertRouterActionEngineConfig:
    name: str = "alert_router_action_engine"
    display_name: str = 'Alert Router & Action Engine'
    role: str = "score"
    interface: str = 'Webhooks and internal RPC calls.'
    responsibility: str = "Routes alerts to Slack/Email. For 'Critical' divergence signals, it can trigger a pre-defined action (e.g., 'Save Checkpoint' or 'Reduce LR') via the training orchestrator API."
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = True


CONFIG = AlertRouterActionEngineConfig()
