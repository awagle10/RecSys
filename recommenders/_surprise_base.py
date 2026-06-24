"""Thin adapter wrapping a scikit-surprise algorithm in our BaseRecommender API.

Surprise gives us the exact algorithms taught in class — KNNWithMeans (the
mean-centred neighbourhood CF from the deck) and SVD (matrix factorisation) — with
their prediction formulas and rating scale handled for us.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from surprise import Dataset, Reader

import config
from .base import BaseRecommender


class SurpriseRecommender(BaseRecommender):
    name = "surprise"

    def __init__(self, algo):
        self.algo = algo

    def fit(self, train: pd.DataFrame) -> "SurpriseRecommender":
        super().fit(train)
        reader = Reader(rating_scale=(config.RATING_MIN, config.RATING_MAX))
        data = Dataset.load_from_df(train[["user", "artist", "rating"]], reader)
        self.trainset = data.build_full_trainset()
        self.algo.fit(self.trainset)
        return self

    def predict(self, user: int, artist: int) -> float:
        # Surprise gracefully falls back to baselines for unknown user/item.
        return float(self.algo.predict(user, artist).est)

    def score_all(self, user: int, candidates: np.ndarray) -> np.ndarray:
        """Support-aware ranking scores.

        For neighbourhood models, an item the model has no evidence for falls back
        to a constant (the user mean). Ranking by that constant would let thousands
        of unsupported obscure items tie at the top. So for ranking we score
        unsupported predictions (``was_impossible`` or fewer than ``min_k`` real
        neighbours) as -inf, leaving only items with genuine neighbour support.
        Rating prediction (``predict``, for MAE/RMSE) still uses the fallback.
        """
        min_k = getattr(self.algo, "min_k", 1)
        out = np.empty(len(candidates), dtype=float)
        for j, a in enumerate(candidates):
            p = self.algo.predict(user, int(a))
            actual_k = p.details.get("actual_k", min_k)
            if p.details.get("was_impossible", False) or actual_k < min_k:
                out[j] = -np.inf
            else:
                out[j] = p.est
        return out
