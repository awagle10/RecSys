"""User-user Collaborative Filtering (syllabus Topic 2a).

"Past agreement predicts future agreement": predict a user's rating from the
mean-centred ratings of similar users (Pearson correlation), exactly the formula
in the Collaborative Filtering deck. Good for *discovery* — similar people surface
artists you'd never reach yourself.
"""
from __future__ import annotations

from surprise import KNNWithMeans

import config
from ._surprise_base import SurpriseRecommender


class UserCFRecommender(SurpriseRecommender):
    name = "user_cf"

    def __init__(self, k: int = config.KNN_K, min_k: int = config.KNN_MIN_K):
        # min_k: predictions backed by fewer than min_k neighbours regress toward
        # the user mean, instead of pinning obscure 1-2 listener items at the
        # rating ceiling and swamping the top-N.
        super().__init__(KNNWithMeans(
            k=k, min_k=min_k,
            sim_options={"name": "pearson", "user_based": True,
                         "min_support": config.KNN_MIN_SUPPORT},
            verbose=False,
        ))
