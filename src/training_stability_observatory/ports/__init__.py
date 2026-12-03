"""Ports: the interfaces the application core requires from the outside world.

Adapters under ``training_stability_observatory.adapters`` implement these protocols. The core never
imports an adapter directly; the composition root (``container.py``) wires them.
"""

from training_stability_observatory.ports.audit import AuditSink
from training_stability_observatory.ports.cache import RankingCache
from training_stability_observatory.ports.corpus import CorpusRepository
from training_stability_observatory.ports.event_bus import EventBus
from training_stability_observatory.ports.repository import RunRepository
from training_stability_observatory.ports.scorer import RelevanceScorer

__all__ = ["AuditSink", "CorpusRepository", "EventBus", "RankingCache", "RelevanceScorer", "RunRepository"]
