"""Data loading and pseudo-rating construction for the Last.fm HetRec 2011 set.

The central problem: Last.fm gives us *implicit* feedback (how many times a user
played an artist), not explicit 1-5 star ratings. The algorithms taught in class
(Pearson user/item CF, SVD matrix factorisation) and the headline accuracy
metrics (MAE/RMSE) are *rating-prediction* machinery. So we convert play counts
into per-user pseudo-ratings:

    1. log1p(plays)            -> compress the heavy long-tail skew of play counts
    2. per-user min-max to 1-5 -> a user's least-played kept artist ~1, most ~5

Per-user scaling captures *relative* preference (which is exactly what CF
mean-centring exploits) and keeps every user on the same 1-5 scale.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import config
from bootstrap import ensure_data


# --- Raw loaders -----------------------------------------------------------
def load_user_artists() -> pd.DataFrame:
    """userID, artistID, weight(plays). The core interaction matrix."""
    ensure_data()
    df = pd.read_csv(config.F_USER_ARTISTS, sep="\t", encoding="utf-8")
    df = df.rename(columns={"userID": "user", "artistID": "artist", "weight": "plays"})
    return df


def load_artists() -> pd.DataFrame:
    """artist id -> name. NOTE: UTF-8 encoding (names contain accented chars)."""
    ensure_data()
    df = pd.read_csv(
        config.F_ARTISTS, sep="\t", encoding="utf-8",
        usecols=["id", "name"], dtype={"id": int, "name": str},
    )
    return df.rename(columns={"id": "artist"})


def load_tags() -> pd.DataFrame:
    """tagID -> tagValue."""
    ensure_data()
    df = pd.read_csv(config.F_TAGS, sep="\t", encoding="latin-1")
    return df.rename(columns={"tagID": "tag", "tagValue": "tag_value"})


def load_user_taggedartists() -> pd.DataFrame:
    """userID, artistID, tagID (+ date). Used by the content-based recommender."""
    ensure_data()
    df = pd.read_csv(config.F_USER_TAGGEDARTISTS, sep="\t", encoding="latin-1")
    return df.rename(columns={"userID": "user", "artistID": "artist", "tagID": "tag"})


def artist_name_map() -> dict[int, str]:
    """Convenience: {artist_id: 'Artist Name'} for display in the UI/explanations."""
    a = load_artists()
    return dict(zip(a["artist"], a["name"]))


def build_interaction_timestamps(
    valid_year_min: int = 2005, valid_year_max: int = 2011
) -> pd.DataFrame:
    """Per-(user, artist) interaction time, derived from tag-assignment dates.

    ``user_artists.dat`` (the listening matrix) has no timestamps, but
    ``user_taggedartists.dat`` dates each (user, artist, tag) assignment. We take
    the EARLIEST valid tag date per (user, artist) as a proxy for when that user
    first engaged with that artist -- the signal a temporal split needs.

    Dates outside [valid_year_min, valid_year_max] are garbage (e.g. 1956) and
    dropped. Returns columns [user, artist, ts]; only datable pairs appear.
    """
    ut = load_user_taggedartists()
    ut = ut[(ut["year"] >= valid_year_min) & (ut["year"] <= valid_year_max)].copy()
    ut["ts"] = pd.to_datetime(
        dict(year=ut["year"], month=ut["month"], day=ut["day"]), errors="coerce"
    )
    ut = ut.dropna(subset=["ts"])
    return (ut.groupby(["user", "artist"])["ts"].min()
              .reset_index()
              .rename(columns={"ts": "ts"}))


# --- Pseudo-rating construction --------------------------------------------
def build_pseudo_ratings(
    user_artists: pd.DataFrame | None = None,
    min_artists_per_user: int = config.MIN_ARTISTS_PER_USER,
    rating_min: float = config.RATING_MIN,
    rating_max: float = config.RATING_MAX,
) -> pd.DataFrame:
    """Return a tidy (user, artist, rating) frame of per-user pseudo-ratings.

    Drops users with fewer than ``min_artists_per_user`` artists so a held-out
    split is meaningful. ``rating`` is in [rating_min, rating_max].
    """
    df = load_user_artists() if user_artists is None else user_artists.copy()

    # Filter ultra-sparse users (a leave-N-out split needs a few interactions).
    counts = df.groupby("user")["artist"].transform("size")
    df = df[counts >= min_artists_per_user].copy()

    # 1) compress the play-count skew
    df["log_plays"] = np.log1p(df["plays"].astype(float))

    # 2) per-user min-max scale of log-plays into [rating_min, rating_max]
    span = rating_max - rating_min
    midpoint = rating_min + span / 2.0

    def _scale(g: pd.Series) -> pd.Series:
        lo, hi = g.min(), g.max()
        if hi == lo:  # user played everything equally -> neutral midpoint
            return pd.Series(midpoint, index=g.index)
        return rating_min + span * (g - lo) / (hi - lo)

    df["rating"] = df.groupby("user")["log_plays"].transform(_scale)
    return df[["user", "artist", "rating"]].reset_index(drop=True)


# --- Smoke test ------------------------------------------------------------
def _summary() -> None:
    ratings = build_pseudo_ratings()
    names = artist_name_map()
    print("=== Pseudo-ratings built ===")
    print(f"interactions : {len(ratings):,}")
    print(f"users        : {ratings['user'].nunique():,}")
    print(f"artists      : {ratings['artist'].nunique():,}")
    sparsity = 1 - len(ratings) / (ratings["user"].nunique() * ratings["artist"].nunique())
    print(f"sparsity     : {sparsity:.4%}")
    print(f"rating range : [{ratings['rating'].min():.2f}, {ratings['rating'].max():.2f}]  "
          f"mean {ratings['rating'].mean():.2f}")
    # eyeball one user's top picks to confirm the scaling is sane
    u = ratings["user"].iloc[0]
    top = (ratings[ratings["user"] == u]
           .sort_values("rating", ascending=False).head(5))
    print(f"\nUser {u} top-5 by pseudo-rating:")
    for _, r in top.iterrows():
        print(f"   {r['rating']:.2f}  {names.get(int(r['artist']), '?')}")


if __name__ == "__main__":
    _summary()
