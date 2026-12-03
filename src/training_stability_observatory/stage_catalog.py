"""Stage catalog for Training Stability Observatory.

Declares the default stage order and registers every built-in and component stage
with the plugin registry. Imports of stage classes are deferred so configuration
modules can read ``DEFAULT_STAGE_ORDER`` without import cycles.
"""

from __future__ import annotations

DEFAULT_STAGE_ORDER = [
    "metric_ingestor",
    "corpus_retrieval",
    "stream_processor",
    "ranking_cache",
    "anomaly_detector",
    "alert_router_action_engine",
    "graceful_fallback",
    "access_policy",
    "token_budget_governor",
    "answer_assembly",
]

BUILTINS = {
    "intake": "ingest",
    "corpus_retrieval": "retrieve",
    "relevance_scoring": "score",
    "access_policy": "policy",
    "graceful_fallback": "fallback",
    "answer_assembly": "answer",
}

COMPONENTS = [
    {"name": 'Metric Ingestor', "slug": "metric_ingestor", "role": "ingest", "origin": "spec"},
    {"name": 'Stream Processor', "slug": "stream_processor", "role": "enrich", "origin": "spec"},
    {"name": 'Anomaly Detector', "slug": "anomaly_detector", "role": "score", "origin": "spec"},
    {"name": 'Alert Router & Action Engine', "slug": "alert_router_action_engine", "role": "score", "origin": "spec"},
    {"name": 'Ranking Cache', "slug": "ranking_cache", "role": "cache", "origin": "padded"},
    {"name": 'Token Budget Governor', "slug": "token_budget_governor", "role": "budget", "origin": "padded"},
]


def register_all(registry) -> None:
    from training_stability_observatory.components import COMPONENT_FACTORIES
    from training_stability_observatory.stages import ROLE_CLASSES

    for name, role in BUILTINS.items():
        cls = ROLE_CLASSES[role]
        registry.register(name, role, lambda services, cls=cls, name=name: cls(name, services), source="builtin")
    for name, (role, factory) in COMPONENT_FACTORIES.items():
        registry.register(name, role, factory, source="component")
