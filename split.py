"""Train/test splits. Temporal split is the primary protocol (per the course's
Evaluation deck); a random split is kept as a comparison baseline.

Temporal split — the data reality
---------------------------------
The deck prefers splitting by time (train on the past, test on the future). The
listening file ``user_artists.dat`` has NO timestamps, but the *tag* assignments
do, so we derive a per-(user, artist) interaction time from the earliest tag date
(see ``data_loader.build_interaction_timestamps``). Only ~22% of listening pairs
are datable, so a global temporal split would discard most of the data and create
cold-start users the personalised models can't serve.

We therefore use a PER-USER temporal split: for each user with >=2 datable
interactions, the temporally-latest fraction becomes their test set; everything
earlier -- plus all of that user's UNDATED listening (treated as known background
history) -- becomes train. This is genuinely temporal (no future leaks into a
user's past), keeps training rich, and guarantees every test user appears in
train (required by Surprise's CF/MF). Users with <2 datable interactions
contribute to train only. The undated-as-background assumption is a documented
limitation for the slide deck.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import config
from data_loader import build_interaction_timestamps


# --- Primary: per-user temporal split --------------------------------------
def temporal_split_per_user(
    ratings: pd.DataFrame,
    test_size: float = config.TEST_SIZE_PER_USER,
    min_dated: int = 2,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Hold out each user's temporally-latest interactions for testing.

    Returns (train_df, test_df) with columns [user, artist, rating]. Deterministic
    (no RNG): the split is defined purely by interaction time, with artistID as a
    stable tie-breaker for interactions sharing a timestamp.
    """
    ts = build_interaction_timestamps()                      # user, artist, ts
    df = ratings.merge(ts, on=["user", "artist"], how="left")

    train_idx: list[int] = []
    test_idx: list[int] = []
    for _, grp in df.groupby("user", sort=False):
        dated = grp[grp["ts"].notna()]
        undated = grp[grp["ts"].isna()]
        if len(dated) < min_dated:
            train_idx.extend(grp.index.tolist())              # all to train
            continue
        # latest-in-time -> test; stable tie-break on artist so it's reproducible
        ordered = dated.sort_values(["ts", "artist"])
        n_test = max(1, int(round(test_size * len(dated))))
        n_test = min(n_test, len(dated) - 1)                  # keep >=1 dated in train
        test_rows = ordered.iloc[-n_test:]
        train_rows = ordered.iloc[:-n_test]
        test_idx.extend(test_rows.index.tolist())
        train_idx.extend(train_rows.index.tolist())
        train_idx.extend(undated.index.tolist())              # background history

    cols = ["user", "artist", "rating"]
    train = df.loc[train_idx, cols].reset_index(drop=True)
    test = df.loc[test_idx, cols].reset_index(drop=True)
    return train, test


# --- Baseline: per-user random split (for "temporal vs random" comparison) ---
def random_split_per_user(
    ratings: pd.DataFrame,
    test_size: float = config.TEST_SIZE_PER_USER,
    seed: int = config.RANDOM_SEED,
    min_test: int = 1,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-user random hold-out. Kept to contrast with the temporal protocol."""
    rng = np.random.default_rng(seed)
    train_idx: list[int] = []
    test_idx: list[int] = []
    for _, grp in ratings.groupby("user", sort=False):
        idx = grp.index.to_numpy()
        n = len(idx)
        n_test = min(max(min_test, int(round(test_size * n))), n - 1)
        chosen = rng.choice(idx, size=n_test, replace=False)
        mask = np.isin(idx, chosen)
        test_idx.extend(idx[mask].tolist())
        train_idx.extend(idx[~mask].tolist())
    train = ratings.loc[train_idx].reset_index(drop=True)
    test = ratings.loc[test_idx].reset_index(drop=True)
    return train, test


def _report(name: str, ratings, train, test) -> None:
    in_train = set(train["user"])
    missing = len(set(test["user"]) - in_train)
    test_artists_unseen = len(set(test["artist"]) - set(train["artist"]))
    print(f"=== {name} ===")
    print(f"train : {len(train):,} ({len(train)/len(ratings):.1%})   "
          f"test : {len(test):,} ({len(test)/len(ratings):.1%})")
    print(f"test users          : {test['user'].nunique():,}")
    print(f"test users not in train (must be 0) : {missing}")
    print(f"test artists unseen in train        : {test_artists_unseen:,} "
          f"({test_artists_unseen/test['artist'].nunique():.1%} of test artists)\n")


if __name__ == "__main__":
    from data_loader import build_pseudo_ratings

    ratings = build_pseudo_ratings()
    tr_t, te_t = temporal_split_per_user(ratings)
    _report("Temporal split (PRIMARY)", ratings, tr_t, te_t)
    tr_r, te_r = random_split_per_user(ratings)
    _report("Random split (baseline)", ratings, tr_r, te_r)
