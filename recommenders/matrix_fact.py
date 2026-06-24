"""Matrix factorisation via SVD (syllabus Topic 2c).

Learns latent factors for users and artists so that rating ~ global_mean + b_u +
b_i + q_i . p_u. Unlike neighbourhood CF it generalises across the sparse matrix
through these compressed factors. Scoring is fully vectorised from the factor
matrices, so recommending is fast.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from surprise import SVD

import config
from ._surprise_base import SurpriseRecommender


class MatrixFactorizationRecommender(SurpriseRecommender):
    name = "matrix_fact"

    def __init__(self, n_factors: int = config.SVD_FACTORS, n_epochs: int = config.SVD_EPOCHS):
        super().__init__(SVD(
            n_factors=n_factors, n_epochs=n_epochs,
            random_state=config.RANDOM_SEED,
        ))

    def fit(self, train: pd.DataFrame) -> "MatrixFactorizationRecommender":
        super().fit(train)
        ts = self.trainset
        self._gm = ts.global_mean
        self._bu, self._bi = self.algo.bu, self.algo.bi
        self._pu, self._qi = self.algo.pu, self.algo.qi
        # raw artist id -> inner iid (vectorised lookup for scoring)
        self._iid = {ts.to_raw_iid(i): i for i in ts.all_items()}
        return self

    def score_all(self, user: int, candidates: np.ndarray) -> np.ndarray:
        try:
            u = self.trainset.to_inner_uid(user)
            user_known = True
        except ValueError:
            user_known = False

        inner = np.array([self._iid.get(int(a), -1) for a in candidates])
        scores = np.full(len(candidates), self._gm, dtype=float)
        known = inner >= 0
        ii = inner[known]
        scores[known] += self._bi[ii]
        if user_known:
            # elementwise multiply+sum instead of `@` to avoid spurious NumPy
            # matmul FPE warnings (the SIMD path flags uninitialised tail lanes)
            dot = (self._qi[ii] * self._pu[u]).sum(axis=1)
            scores[known] += self._bu[u] + dot
        return scores
