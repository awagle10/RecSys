"""Non-personalised recommenders (syllabus Topic 1) — also the eval baselines.

Everyone sees the same list; there is no personalisation. These set the floor
that the personalised methods must beat (the Evaluation deck insists on always
comparing against most-popular and random).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import config
from .base import BaseRecommender


class PopularityRecommender(BaseRecommender):
    """Most-popular: rank artists by how many users listened to them.

    For rating prediction it returns the artist's mean rating (the classic
    "item-average" baseline), falling back to the global mean for unseen items.
    """

    name = "most_popular"

    def fit(self, train: pd.DataFrame) -> "PopularityRecommender":
        super().fit(train)
        pop = train.groupby("artist")["user"].nunique()           # distinct listeners
        self.pop_ = pop.to_dict()
        self._pop_lookup = pop                                      # Series for vectorised map
        return self

    def predict(self, user: int, artist: int) -> float:
        return self.item_mean_.get(artist, self.global_mean_)

    def score_all(self, user: int, candidates: np.ndarray) -> np.ndarray:
        return self._pop_lookup.reindex(candidates).fillna(0.0).to_numpy()


class RandomRecommender(BaseRecommender):
    """Random baseline: random scores / random rating predictions (seeded)."""

    name = "random"

    def __init__(self, seed: int = config.RANDOM_SEED):
        self.rng = np.random.default_rng(seed)

    def predict(self, user: int, artist: int) -> float:
        return float(self.rng.uniform(config.RATING_MIN, config.RATING_MAX))

    def score_all(self, user: int, candidates: np.ndarray) -> np.ndarray:
        return self.rng.random(len(candidates))
