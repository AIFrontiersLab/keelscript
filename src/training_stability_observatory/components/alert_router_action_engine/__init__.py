"""Alert Router & Action Engine.

Routes alerts to Slack/Email. For 'Critical' divergence signals, it can trigger a pre-defined action (e.g., 'Save Checkpoint' or 'Reduce LR') via the training orchestrator API.
"""

from training_stability_observatory.components.alert_router_action_engine.adapter import ROLE, build
from training_stability_observatory.components.alert_router_action_engine.config import CONFIG, AlertRouterActionEngineConfig
from training_stability_observatory.components.alert_router_action_engine.errors import AlertRouterActionEngineError
from training_stability_observatory.components.alert_router_action_engine.service import AlertRouterActionEngineService

__all__ = ["CONFIG", "ROLE", "build", "AlertRouterActionEngineConfig", "AlertRouterActionEngineError", "AlertRouterActionEngineService"]
