"""Streamlit UI for the Last.fm recommender prototype.

Pick a listener -> see who they are -> get top-N from each method side by side
with explanations -> compare the methods on the evaluation dashboard. The app
makes each algorithm's *behaviour* (and its accuracy/novelty/bias trade-offs)
legible and comparable, which is the point of the prototype.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# project root on path so we can import the engine
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from data_loader import build_pseudo_ratings, artist_name_map, load_tags, load_user_taggedartists
from split import temporal_split_per_user
from features import build_item_tag_tfidf
from recommenders import build_all

st.set_page_config(page_title="Last.fm Recommender", page_icon="🎵", layout="wide")

METHOD_LABELS = {
    "most_popular": "Most Popular", "random": "Random",
    "user_cf": "User-User CF", "item_cf": "Item-Item CF",
    "matrix_fact": "Matrix Factorisation (SVD)", "content_based": "Content-Based",
}
METHOD_ICON = {
    "most_popular": "🔥", "random": "🎲", "user_cf": "👥",
    "item_cf": "🎯", "matrix_fact": "🧬", "content_based": "🏷️",
}


# --- cached data + models --------------------------------------------------
@st.cache_data(show_spinner="Loading data…")
def load_data():
    ratings = build_pseudo_ratings()
    train, test = temporal_split_per_user(ratings)
    names = artist_name_map()
    items = np.sort(train["artist"].unique())
    item_vec, artist_row = build_item_tag_tfidf(items)
    tag_name = dict(zip(load_tags()["tag"], load_tags()["tag_value"]))
    # dominant tags per artist (for content explanations)
    tagged = load_user_taggedartists()[["artist", "tag"]]
    top_tags = (tagged.groupby(["artist", "tag"]).size()
                .reset_index(name="n").sort_values("n", ascending=False)
                .groupby("artist")["tag"].apply(lambda s: list(s)[:5]).to_dict())
    return train, test, names, item_vec, artist_row, tag_name, top_tags


@st.cache_resource(show_spinner=False)
def get_model(name: str, _train: pd.DataFrame):
    """Fit one recommender on demand and cache it. Lazy so the heavy item-item
    similarity matrix is only built if that method is actually selected — keeps
    memory low for the default view (important on small cloud instances)."""
    m = build_all()[name]
    m.fit(_train)
    return m


@st.cache_data(show_spinner=False)
def load_results():
    path = config.DATA_PROCESSED / "evaluation_results.csv"
    return pd.read_csv(path, index_col=0) if path.exists() else None


train, test, NAMES, ITEM_VEC, ARTIST_ROW, TAG_NAME, TOP_TAGS = load_data()
USER_SEEN = train.groupby("user")["artist"].apply(list).to_dict()
USER_RATING = {(int(u), int(a)): r for u, a, r in train.itertuples(index=False)}


# --- explanation helper ----------------------------------------------------
def nearest_listened(user: int, artist: int) -> int | None:
    """The user's listened artist most content-similar to `artist` (the anchor)."""
    i = ARTIST_ROW.get(int(artist))
    seen = [a for a in USER_SEEN.get(user, []) if a in ARTIST_ROW]
    if i is None or not seen:
        return None
    rows = [ARTIST_ROW[a] for a in seen]
    sims = (ITEM_VEC[rows] @ ITEM_VEC[i].T).toarray().ravel()
    return seen[int(np.argmax(sims))] if len(sims) else None


def explain(method: str, user: int, artist: int) -> str:
    anchor = nearest_listened(user, artist)
    aname = NAMES.get(anchor, "an artist you play") if anchor else None
    if method == "most_popular":
        return "Popular across all listeners"
    if method == "random":
        return "Random pick (baseline)"
    if method == "user_cf":
        return f"Listeners similar to you also play this"
    if method == "item_cf":
        return f"Similar to **{aname}**, which you listen to" if aname else "Similar to your listening"
    if method == "matrix_fact":
        return "Fits your latent taste profile"
    if method == "content_based":
        tags = [TAG_NAME.get(t, "") for t in TOP_TAGS.get(artist, [])][:3]
        tags = ", ".join(t for t in tags if t)
        return f"Tagged *{tags}* — matches your taste" if tags else "Matches your tag profile"
    return ""


# --- sidebar ---------------------------------------------------------------
st.sidebar.title("🎵 Controls")
test_users = sorted(test["user"].unique())
user = st.sidebar.selectbox(
    "Listener (user id)", test_users,
    format_func=lambda u: f"User {u}  ({len(USER_SEEN.get(u, []))} artists)",
)
k = st.sidebar.slider("Recommendations (top-N)", 5, 20, config.TOP_K)
chosen = st.sidebar.multiselect(
    "Methods to compare", list(METHOD_LABELS),
    default=["most_popular", "user_cf", "matrix_fact", "content_based"],
    format_func=lambda m: f"{METHOD_ICON[m]} {METHOD_LABELS[m]}",
)
st.sidebar.caption("Recommendations exclude artists the listener already plays.")


# --- header ----------------------------------------------------------------
st.title("Last.fm Music Recommender")
st.caption("Discovery across a 17k-artist long tail · ESADE Recommender Systems")

# --- this listener ---------------------------------------------------------
st.subheader(f"👤 Who is User {user}?")
seen = USER_SEEN.get(user, [])
top_seen = sorted(seen, key=lambda a: USER_RATING.get((user, a), 0), reverse=True)[:10]
st.write("**Top artists they already listen to:**")
st.write(" · ".join(f"`{NAMES.get(a, a)}`" for a in top_seen))

# --- recommendations side by side -----------------------------------------
st.subheader(f"🎁 Top-{k} recommendations by method")
if not chosen:
    st.info("Pick at least one method in the sidebar.")
else:
    cols = st.columns(len(chosen))
    for col, method in zip(cols, chosen):
        with col:
            st.markdown(f"### {METHOD_ICON[method]} {METHOD_LABELS[method]}")
            with st.spinner(f"Training {METHOD_LABELS[method]}…"):
                model = get_model(method, train)
            recs = model.recommend(user, k=k)
            for rank, (artist, score) in enumerate(recs, 1):
                st.markdown(f"**{rank}. {NAMES.get(artist, artist)}**")
                st.caption(explain(method, user, artist))

# --- evaluation dashboard --------------------------------------------------
st.divider()
st.subheader("📊 How do the methods compare? (held-out temporal split)")
results = load_results()
if results is None:
    st.warning("Run `python -m evaluation.evaluate` to generate the comparison table.")
else:
    st.dataframe(results.drop(columns=[c for c in ["secs"] if c in results.columns])
                 .style.format("{:.3f}").background_gradient(cmap="Blues"))
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(results.reset_index(), x="method", y="RMSE",
                     title="Rating accuracy — RMSE (lower is better)", color="method")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        rec_col = next((c for c in results.columns if c.startswith("Recall@")), None)
        fig2 = px.scatter(
            results.reset_index(), x="Novelty", y=rec_col, color="method",
            size="Diversity", text="method",
            title="Accuracy vs Novelty (size = diversity)",
        )
        fig2.update_traces(textposition="top center")
        st.plotly_chart(fig2, use_container_width=True)
    st.caption("Accuracy is not enough: note how Content-Based trades diversity for "
               "novelty, while Matrix Factorisation wins RMSE but is popularity-biased.")
