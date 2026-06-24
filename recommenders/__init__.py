"""Recommender package. All algorithms share the BaseRecommender interface.

`build_all()` returns a fresh, unfitted instance of every method (baselines +
the five taught algorithms), keyed by name — the evaluation harness and the UI
iterate over this so adding a method here makes it appear everywhere.
"""
from .base import BaseRecommender
from .non_personalised import PopularityRecommender, RandomRecommender
from .user_cf import UserCFRecommender
from .item_cf import ItemCFRecommender
from .matrix_fact import MatrixFactorizationRecommender
from .content_based import ContentBasedRecommender

__all__ = [
    "BaseRecommender",
    "RandomRecommender",
    "PopularityRecommender",
    "UserCFRecommender",
    "ItemCFRecommender",
    "MatrixFactorizationRecommender",
    "ContentBasedRecommender",
    "build_all",
]


def build_all() -> dict[str, BaseRecommender]:
    """Fresh instance of every recommender, in display order."""
    methods = [
        RandomRecommender(),
        PopularityRecommender(),
        UserCFRecommender(),
        ItemCFRecommender(),
        MatrixFactorizationRecommender(),
        ContentBasedRecommender(),
    ]
    return {m.name: m for m in methods}
