"""Content-based filtering over artist tags (syllabus Topic 3).

Each artist is described by the tags users assigned it; TF-IDF down-weights
generic tags ("rock") and rewards distinctive ones. A user's profile is the
mean-centred, rating-weighted sum of the tag vectors of artists they listened to
(the deck's formula: profile = Sigma_i (rating_ui - mean_u) * vector(i)). We then
score candidate artists by cosine similarity to that profile. Being content-based,
it needs no other users — so it sidesteps cold-start and the popularity bias of CF.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.preprocessing import normalize

import config
from .base import BaseRecommender
from features import build_item_tag_tfidf


class ContentBasedRecommender(BaseRecommender):
    name = "content_based"

    def fit(self, train: pd.DataFrame) -> "ContentBasedRecommender":
        super().fit(train)

        # --- index the train catalog + TF-IDF tag vectors per artist -------
        items = self.items_
        self._item_vec, self._artist_row = build_item_tag_tfidf(items)
        users = np.sort(train["user"].unique())
        self._user_row = {int(u): i for i, u in enumerate(users)}

        # --- user profiles: mean-centred, rating-weighted item vectors -----
        umean = train.groupby("user")["rating"].mean()
        self._user_mean = umean.to_dict()
        w = train.copy()
        w["centered"] = w["rating"] - w["user"].map(umean)
        wr = w["user"].map(self._user_row).to_numpy()
        wc = w["artist"].map(self._artist_row).to_numpy()
        W = sparse.csr_matrix(
            (w["centered"].to_numpy(), (wr, wc)),
            shape=(len(users), len(items)),
        )
        self._profiles = normalize(W @ self._item_vec)   # [n_users x n_tags], L2
        return self

    # cosine similarity between a user's profile and an item's tag vector
    def _cosine(self, user: int, artist: int) -> float:
        u = self._user_row.get(int(user))
        i = self._artist_row.get(int(artist))
        if u is None or i is None:
            return 0.0
        return float(self._profiles[u].dot(self._item_vec[i].T).toarray().ravel()[0])

    def predict(self, user: int, artist: int) -> float:
        base = self._user_mean.get(int(user), self.global_mean_)
        pred = base + self._cosine(user, artist)   # nudge around the user's mean
        return float(np.clip(pred, config.RATING_MIN, config.RATING_MAX))

    def score_all(self, user: int, candidates: np.ndarray) -> np.ndarray:
        u = self._user_row.get(int(user))
        if u is None:
            return np.zeros(len(candidates))
        rows = np.array([self._artist_row.get(int(a), -1) for a in candidates])
        scores = np.zeros(len(candidates))
        known = rows >= 0
        if known.any():
            M = self._item_vec[rows[known]]              # [n_known x n_tags]
            scores[known] = (M @ self._profiles[u].T).toarray().ravel()
        return scores
