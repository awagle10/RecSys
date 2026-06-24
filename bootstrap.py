"""Fetch the Last.fm HetRec 2011 dataset at runtime if it isn't present.

The dataset is released for non-commercial use, so we don't redistribute it in
the repo. Instead the app downloads it from GroupLens on first launch (≈2.5 MB)
and unzips the files the loaders need into data/raw/. This keeps the repository
small and license-clean, and makes a fresh Streamlit Cloud deploy self-contained.
"""
from __future__ import annotations

import io
import urllib.request
import zipfile

import config

DATASET_URL = "https://files.grouplens.org/datasets/hetrec2011/hetrec2011-lastfm-2k.zip"
# files the prototype actually reads
NEEDED = ["user_artists.dat", "artists.dat", "tags.dat", "user_taggedartists.dat", "readme.txt"]


def ensure_data() -> None:
    """Download + extract the dataset into config.DATA_RAW if missing. Idempotent."""
    if config.F_USER_ARTISTS.exists():
        return  # already there — fast path
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(DATASET_URL, timeout=60) as resp:
            blob = resp.read()
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            f"Could not download the Last.fm dataset from GroupLens ({e}). "
            "Check your connection, or place the hetrec2011-lastfm-2k files in data/raw/ manually."
        ) from e
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in NEEDED:
            if name in z.namelist():
                z.extract(name, config.DATA_RAW)


if __name__ == "__main__":
    ensure_data()
    print("Dataset ready at", config.DATA_RAW)
