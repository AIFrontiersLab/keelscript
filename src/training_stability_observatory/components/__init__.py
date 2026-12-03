"""Concept-specific components. Each one specialises a stage role with its own
configuration, validation, metrics, and errors."""

from training_stability_observatory.components.alert_router_action_engine import adapter as _alert_router_action_engine
from training_stability_observatory.components.anomaly_detector import adapter as _anomaly_detector
from training_stability_observatory.components.metric_ingestor import adapter as _metric_ingestor
from training_stability_observatory.components.ranking_cache import adapter as _ranking_cache
from training_stability_observatory.components.stream_processor import adapter as _stream_processor
from training_stability_observatory.components.token_budget_governor import adapter as _token_budget_governor

COMPONENT_FACTORIES = {
    "metric_ingestor": (_metric_ingestor.ROLE, _metric_ingestor.build),
    "stream_processor": (_stream_processor.ROLE, _stream_processor.build),
    "anomaly_detector": (_anomaly_detector.ROLE, _anomaly_detector.build),
    "alert_router_action_engine": (_alert_router_action_engine.ROLE, _alert_router_action_engine.build),
    "ranking_cache": (_ranking_cache.ROLE, _ranking_cache.build),
    "token_budget_governor": (_token_budget_governor.ROLE, _token_budget_governor.build),
}
