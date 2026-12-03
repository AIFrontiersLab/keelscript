"""Ranking Cache.

Short-circuits repeated identical requests with a TTL-bounded ranking cache keyed by principal.
"""

from training_stability_observatory.components.ranking_cache.adapter import ROLE, build
from training_stability_observatory.components.ranking_cache.config import CONFIG, RankingCacheConfig
from training_stability_observatory.components.ranking_cache.errors import RankingCacheError
from training_stability_observatory.components.ranking_cache.service import RankingCacheService

__all__ = ["CONFIG", "ROLE", "build", "RankingCacheConfig", "RankingCacheError", "RankingCacheService"]
