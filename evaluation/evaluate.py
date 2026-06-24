"""Evaluation harness: fit every recommender on the same train set and score them
on the same held-out test set, producing one comparison table.

Accuracy (MAE/RMSE) uses the FULL test set. Ranking + beyond-accuracy metrics
score every catalog item per user, so they run on a seeded sample of test users
(config.RANKING_EVAL_USERS) to stay tractable for the pure-Python KNN models.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

# make project-root modules importable whether run as a script or a module
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from data_loader import build_pseudo_ratings
from split import temporal_split_per_user
from features import build_item_tag_tfidf
from recommenders import build_all
from evaluation import metrics as M


def _prepare(train: pd.DataFrame, test: pd.DataFrame):
    """Precompute everything the metrics need from the train/test split."""
    items = np.sort(train["artist"].unique())
    catalog = set(int(a) for a in items)

    # popularity (distinct listeners in train) -> novelty prob + top-10% set
    listeners = train.groupby("artist")["user"].nunique()
    n_users = train["user"].nunique()
    pop_prob = (listeners / n_users).to_dict()
    n_top = max(1, int(0.10 * len(listeners)))
    popular_set = set(int(a) for a in listeners.sort_values(ascending=False).head(n_top).index)

    # content vectors for intra-list diversity
    item_vec, artist_row = build_item_tag_tfidf(items)

    # relevant items per user = held-out test artists that ARE in the train
    # catalog (an item absent from train can never be recommended by any method,
    # so including it would just add identical noise to every method's recall).
    test_in_cat = test[test["artist"].isin(catalog)]
    relevant = test_in_cat.groupby("user")["artist"].apply(
        lambda s: set(int(a) for a in s)
    ).to_dict()
    return dict(items=items, catalog=catalog, pop_prob=pop_prob,
                popular_set=popular_set, item_vec=item_vec, artist_row=artist_row,
                relevant=relevant)


def evaluate_all(
    k: int = config.TOP_K,
    n_users: int = config.RANKING_EVAL_USERS,
    seed: int = config.RANDOM_SEED,
    models: dict | None = None,
) -> pd.DataFrame:
    ratings = build_pseudo_ratings()
    train, test = temporal_split_per_user(ratings)
    ctx = _prepare(train, test)
    models = models or build_all()

    # sample the users we'll compute ranking metrics on
    rng = np.random.default_rng(seed)
    eval_users = np.array(sorted(ctx["relevant"].keys()))
    if len(eval_users) > n_users:
        eval_users = rng.choice(eval_users, size=n_users, replace=False)
    print(f"Split: train {len(train):,} / test {len(test):,}  |  "
          f"ranking on {len(eval_users):,} users, k={k}\n")

    test_pairs = list(zip(test["user"].to_numpy(), test["artist"].to_numpy()))
    y_true = test["rating"].to_numpy()

    rows = []
    for name, model in models.items():
        t0 = time.time()
        model.fit(train)

        # --- rating accuracy on the FULL test set ---
        y_pred = np.array([model.predict(int(u), int(a)) for u, a in test_pairs])

        # --- ranking + beyond-accuracy on sampled users ---
        P = R = G = RR = NOV = DIV = PB = 0.0
        recommended_global: set[int] = set()
        for u in eval_users:
            rel = ctx["relevant"][int(u)]
            recs = [a for a, _ in model.recommend(int(u), k=k)]
            recommended_global.update(recs)
            P += M.precision_at_k(recs, rel, k)
            R += M.recall_at_k(recs, rel, k)
            G += M.ndcg_at_k(recs, rel, k)
            RR += M.reciprocal_rank(recs, rel)
            NOV += M.novelty(recs, ctx["pop_prob"])
            DIV += M.intra_list_diversity(recs, ctx["item_vec"], ctx["artist_row"])
            PB += M.popularity_bias(recs, ctx["popular_set"])
        n = len(eval_users)
        rows.append({
            "method": name,
            "MAE": M.mae(y_true, y_pred),
            "RMSE": M.rmse(y_true, y_pred),
            f"Prec@{k}": P / n,
            f"Recall@{k}": R / n,
            f"NDCG@{k}": G / n,
            "MRR": RR / n,
            "Novelty": NOV / n,
            "Diversity": DIV / n,
            "Coverage": len(recommended_global) / len(ctx["catalog"]),
            "PopBias": PB / n,
            "secs": time.time() - t0,
        })
        print(f"  {name:14s} done in {rows[-1]['secs']:5.1f}s")

    df = pd.DataFrame(rows).set_index("method")
    return df


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    pd.set_option("display.float_format", lambda x: f"{x:.3f}")
    result = evaluate_all()
    print("\n=== Method comparison (temporal split) ===")
    print(result.to_string())
    out = config.DATA_PROCESSED / "evaluation_results.csv"
    result.to_csv(out)
    print(f"\nsaved -> {out}")
