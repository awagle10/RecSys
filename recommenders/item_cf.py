"""Item-item Collaborative Filtering (syllabus Topic 2b).

Predict from the user's own ratings on *similar artists*. Mean-centred (Pearson)
item similarity is the adjusted-cosine measure the deck recommends for item-item.
More stable and cacheable than user-user (item similarities drift slowly), and
strong here because users (1.9k) << artists (17.6k) — but its recs feel more
"obvious"/trust-like than user-user's discovery.
"""
from __future__ import annotations

from surprise import KNNWithMeans

import config
from ._surprise_base import SurpriseRecommender


class ItemCFRecommender(SurpriseRecommender):
    name = "item_cf"

    def __init__(self, k: int = config.KNN_K, min_k: int = config.KNN_MIN_K):
        # min_k regresses low-support predictions toward the mean (see user_cf).
        super().__init__(KNNWithMeans(
            k=k, min_k=min_k,
            sim_options={"name": "pearson", "user_based": False,    # ~ adjusted cosine
                         "min_support": config.KNN_MIN_SUPPORT},
            verbose=False,
        ))
