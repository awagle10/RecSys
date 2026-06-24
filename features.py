"""Shared item content features: per-artist TF-IDF tag vectors.

Used by the content-based recommender (to build user profiles) and by the
diversity metric (intra-list similarity). Defined once so both agree on what an
artist's content vector is.
"""
from __future__ import annotations

import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.preprocessing import normalize

from data_loader import load_user_taggedartists


def build_item_tag_tfidf(items: np.ndarray):
    """L2-normalised TF-IDF tag vectors for the given artist ids.

    Returns (item_vec, artist_row): a CSR matrix [len(items) x n_tags] whose rows
    are L2-normalised (so a dot product is cosine similarity), and a mapping
    {artist_id: row index}. Artists with no tags get a zero row.
    """
    artist_row = {int(a): i for i, a in enumerate(items)}
    tagged = load_user_taggedartists()[["artist", "tag"]]
    tagged = tagged[tagged["artist"].isin(artist_row)]
    counts = tagged.groupby(["artist", "tag"]).size().reset_index(name="n")
    tag_ids = np.sort(counts["tag"].unique())
    tag_col = {int(t): j for j, t in enumerate(tag_ids)}
    rows = counts["artist"].map(artist_row).to_numpy()
    cols = counts["tag"].map(tag_col).to_numpy()
    C = sparse.csr_matrix(
        (counts["n"].to_numpy(float), (rows, cols)),
        shape=(len(items), len(tag_ids)),
    )
    item_vec = normalize(TfidfTransformer().fit_transform(C))
    return item_vec, artist_row
