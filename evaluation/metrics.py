"""Metric functions: accuracy, ranking, and beyond-accuracy.

The Evaluation deck's core message is "accuracy is not enough" — so alongside
MAE/RMSE and ranking quality we measure diversity, novelty, coverage and
popularity bias, the dimensions on which the methods most differ.
"""
from __future__ import annotations

import numpy as np


# --- Rating accuracy -------------------------------------------------------
def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(np.asarray(y_true) - np.asarray(y_pred))))


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    d = np.asarray(y_true) - np.asarray(y_pred)
    return float(np.sqrt(np.mean(d * d)))


# --- Ranking (per user; aggregate by averaging) ----------------------------
def precision_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    if k == 0:
        return 0.0
    rec_k = recommended[:k]
    return sum(a in relevant for a in rec_k) / k


def recall_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    if not relevant:
        return 0.0
    rec_k = recommended[:k]
    return sum(a in relevant for a in rec_k) / len(relevant)


def ndcg_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    if not relevant:
        return 0.0
    dcg = sum((1.0 / np.log2(i + 2)) for i, a in enumerate(recommended[:k]) if a in relevant)
    ideal_hits = min(len(relevant), k)
    idcg = sum(1.0 / np.log2(i + 2) for i in range(ideal_hits))
    return float(dcg / idcg) if idcg > 0 else 0.0


def reciprocal_rank(recommended: list[int], relevant: set[int]) -> float:
    """RR for one user; average over users gives MRR."""
    for i, a in enumerate(recommended):
        if a in relevant:
            return 1.0 / (i + 1)
    return 0.0


# --- Beyond-accuracy -------------------------------------------------------
def novelty(recommended: list[int], pop_prob: dict[int, float]) -> float:
    """Mean self-information -log2(popularity). Higher = more novel/long-tail."""
    vals = [-np.log2(pop_prob[a]) for a in recommended if pop_prob.get(a, 0) > 0]
    return float(np.mean(vals)) if vals else 0.0


def intra_list_diversity(recommended: list[int], item_vec, artist_row: dict[int, int]) -> float:
    """1 - average pairwise cosine similarity of the recommended items' tag vectors."""
    rows = [artist_row[a] for a in recommended if a in artist_row]
    if len(rows) < 2:
        return 0.0
    M = item_vec[rows]                       # rows are L2-normalised -> dot = cosine
    sims = (M @ M.T).toarray()
    n = len(rows)
    off_diag_sum = sims.sum() - np.trace(sims)
    avg_sim = off_diag_sum / (n * (n - 1))
    return float(1.0 - avg_sim)


def popularity_bias(recommended: list[int], popular_set: set[int]) -> float:
    """Fraction of recommended items that are in the top-10% most popular."""
    if not recommended:
        return 0.0
    return sum(a in popular_set for a in recommended) / len(recommended)
