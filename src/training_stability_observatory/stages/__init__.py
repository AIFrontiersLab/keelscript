"""Role implementations. Components specialise one of these strategies."""

from training_stability_observatory.stages.answer import AnswerStage
from training_stability_observatory.stages.approval import ApprovalStage
from training_stability_observatory.stages.audit import AuditStage
from training_stability_observatory.stages.base import Stage, StageServices
from training_stability_observatory.stages.budget import BudgetStage
from training_stability_observatory.stages.cache import CacheStage
from training_stability_observatory.stages.enrich import EnrichStage
from training_stability_observatory.stages.fallback import FallbackStage
from training_stability_observatory.stages.ingest import IngestStage
from training_stability_observatory.stages.policy import PolicyStage
from training_stability_observatory.stages.retrieve import RetrieveStage
from training_stability_observatory.stages.score import ScoreStage

ROLE_CLASSES: dict[str, type[Stage]] = {
    "ingest": IngestStage,
    "retrieve": RetrieveStage,
    "enrich": EnrichStage,
    "score": ScoreStage,
    "cache": CacheStage,
    "policy": PolicyStage,
    "budget": BudgetStage,
    "approval": ApprovalStage,
    "fallback": FallbackStage,
    "audit": AuditStage,
    "answer": AnswerStage,
}

__all__ = ["ROLE_CLASSES", "Stage", "StageServices", *[cls.__name__ for cls in ROLE_CLASSES.values()]]
