"""Central configuration: paths and key parameters.

Keeping paths in one place so every module (loader, recommenders, evaluation,
Streamlit app) resolves files the same way regardless of where it is launched.
"""
from pathlib import Path

# --- Paths -----------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"

# Raw Last.fm HetRec 2011 files (tab-separated)
F_USER_ARTISTS = DATA_RAW / "user_artists.dat"          # userID, artistID, weight(plays)
F_ARTISTS = DATA_RAW / "artists.dat"                    # id, name, url, pictureURL  (latin-1!)
F_USER_TAGGEDARTISTS = DATA_RAW / "user_taggedartists.dat"  # userID, artistID, tagID, day, month, year
F_TAGS = DATA_RAW / "tags.dat"                          # tagID, tagValue
F_USER_FRIENDS = DATA_RAW / "user_friends.dat"          # userID, friendID

# --- Pseudo-rating parameters ----------------------------------------------
# Last.fm gives implicit feedback (play counts), not 1-5 ratings. We map
# log-scaled play counts to a 1..RATING_MAX scale PER USER so the rating-
# prediction algorithms taught in class (Pearson CF, SVD) and MAE/RMSE apply.
RATING_MIN = 1.0
RATING_MAX = 5.0

# --- Evaluation parameters -------------------------------------------------
# user_artists.dat has NO timestamps, so a temporal split is impossible on the
# listening data. We use a reproducible per-user leave-N-out random split.
RANDOM_SEED = 42
TEST_SIZE_PER_USER = 0.2   # fraction of each user's artists held out for testing
TOP_K = 10                 # default top-N for ranking metrics and the UI
MIN_ARTISTS_PER_USER = 5   # drop ultra-sparse users so a split is meaningful

# Ranking metrics score every catalog item for each evaluated user, which is
# expensive for the pure-Python KNN models. We evaluate ranking on a seeded
# sample of test users (rating metrics MAE/RMSE always use the full test set).
RANKING_EVAL_USERS = 300

# --- Algorithm hyperparameters ---------------------------------------------
KNN_K = 40                 # neighbourhood size for user/item CF
KNN_MIN_K = 5              # min neighbours; below this, predictions regress to the mean
KNN_MIN_SUPPORT = 5        # min co-ratings for a similarity to count (shrinks noisy sims to 0)
SVD_FACTORS = 50           # latent factors for matrix factorization
SVD_EPOCHS = 20            # SGD epochs for SVD
