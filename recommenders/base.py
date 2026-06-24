"""Common interface every recommender implements.

A recommender is just a way to estimate the utility S(user, artist). Hiding each
algorithm behind the same `.fit()/.predict()/.recommend()` surface is what lets
the evaluation harness and the UI treat all five methods interchangeably.

    fit(train_df)            -> learn from [user, artist, rating]
    predict(user, artist)    -> a predicted pseudo-rating (for MAE/RMSE)
    recommend(user, k)       -> top-k unseen (artist, score) pairs (for ranking)
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class BaseRecommender:
    name: str = "base"

    def fit(self, train: pd.DataFrame) -> "BaseRecommender":
        """Record catalog + per-user seen items. Subclasses call super().fit()."""
        self.items_ = np.sort(train["artist"].unique())
        self.user_seen_ = train.groupby("user")["artist"].apply(set).to_dict()
        self.global_mean_ = float(train["rating"].mean())
        # item mean rating (used as a sane fallback by several models)
        self.item_mean_ = train.groupby("artist")["rating"].mean().to_dict()
        self.train_ = train
        return self

    # --- to be provided by subclasses --------------------------------------
    def predict(self, user: int, artist: int) -> float:
        raise NotImplementedError

    def score_all(self, user: int, candidates: np.ndarray) -> np.ndarray:
        """Score an array of candidate artists for one user.

        Default loops `predict`; fast models (popularity, MF, content) override
        this with a vectorised implementation.
        """
        return np.array([self.predict(user, int(a)) for a in candidates], dtype=float)

    # --- shared top-k logic ------------------------------------------------
    def recommend(
        self, user: int, k: int = 10, exclude_seen: bool = True
    ) -> list[tuple[int, float]]:
        """Top-k unseen artists for `user`, highest score first."""
        seen = self.user_seen_.get(user, set()) if exclude_seen else set()
        candidates = self.items_[~np.isin(self.items_, list(seen))] if seen else self.items_
        if len(candidates) == 0:
            return []
        scores = self.score_all(user, candidates)
        k = min(k, len(candidates))
        top = np.argpartition(-scores, k - 1)[:k]
        top = top[np.argsort(-scores[top])]
        return [(int(candidates[i]), float(scores[i])) for i in top]
