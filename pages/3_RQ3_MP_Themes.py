from __future__ import annotations

import plotly.express as px
import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, table_download_button
from utils.formatting import clean_options, fmt_int, metric_row, add_methodology_box

st.set_page_config(page_title="RQ3 MP Themes", layout="wide")
outputs_dir = get_outputs_dir()

st.title("RQ3 — MP-specific policy themes and keyword focus")
add_methodology_box(
    "This page uses policy categories and generated policy-keyword mentions to summarize each MP's thematic focus. "
    "The concentration metrics are descriptive, not causal: high concentration means a larger share of questions falls into fewer themes."
)

concentration = load_table("rq3_mp_theme_concentration.csv", outputs_dir)
keyword = load_table("rq3_mp_keyword_focus.csv", outputs_dir)
policy = load_table("rq3_mp_policy_focus.csv", outputs_dir)

party_options = clean_options(concentration["party_dashboard"])
province_options = clean_options(concentration["mp_province_clean"])
selected_parties = st.sidebar.multiselect("Party", party_options, default=party_options)
selected_provinces = st.sidebar.multiselect("MP province metadata", province_options, default=province_options)
min_questions = st.sidebar.slider("Minimum MP question rows", 1, 1000, 100)

a = concentration[
    concentration["party_dashboard"].isin(selected_parties)
    & concentration["mp_province_clean"].isin(selected_provinces)
    & (concentration["n_questions"] >= min_questions)
].copy()

metric_row([
    ("MPs shown", fmt_int(a["mp_name_key_clean"].nunique())),
    ("Question rows", fmt_int(a["n_questions"].sum())),
    ("Median top-policy share", f"{a['top_policy_share'].median() * 100:.1f}%" if not a.empty else "n/a"),
    ("Median HHI", f"{a['policy_hhi'].median():.3f}" if not a.empty else "n/a"),
])

st.subheader("Theme concentration by MP")
if not a.empty:
    fig = px.scatter(
        a,
        x="n_questions",
        y="top_policy_share",
        size="policy_hhi",
        color="party_dashboard",
        hover_name="mp_name_clean",
        hover_data=["mp_province_clean", "top_policy_category", "n_policy_categories"],
        labels={"n_questions": "Question rows", "top_policy_share": "Top-policy share", "party_dashboard": "Party"},
        title="MP thematic concentration",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data under current filters.")

st.subheader("Top policy category per MP")
if not a.empty:
    top_policy_df = a.groupby(["top_policy_category", "party_dashboard"], as_index=False).agg(n_mps=("mp_name_key_clean", "nunique"))
    fig = px.bar(
        top_policy_df,
        x="top_policy_category",
        y="n_mps",
        color="party_dashboard",
        barmode="group",
        labels={"top_policy_category": "Top policy category", "n_mps": "Number of MPs", "party_dashboard": "Party"},
        title="How many MPs mainly focus on each policy category?",
    )
    fig.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Keyword focus for selected MPs")
mp_label_map = dict(zip(a["mp_name_key_clean"], a["mp_name_clean"] + " | " + a["party_dashboard"] + " | " + a["mp_province_clean"]))
selected_mp_keys = st.sidebar.multiselect(
    "MPs for keyword focus",
    options=list(mp_label_map.keys()),
    format_func=lambda x: mp_label_map.get(x, x),
    default=list(mp_label_map.keys())[:5],
)

kw_df = keyword[keyword["mp_name_key_clean"].isin(selected_mp_keys)].copy()
if not kw_df.empty:
    kw_df = kw_df.sort_values("n_questions", ascending=False).head(100)
    fig = px.bar(
        kw_df,
        x="policy_keyword",
        y="n_questions",
        color="mp_name_clean",
        barmode="group",
        hover_data=["share_within_mp_keywords", "n_motions"],
        labels={"policy_keyword": "Policy keyword", "n_questions": "Keyword mentions / question rows", "mp_name_clean": "MP"},
        title="Top policy keywords for selected MPs",
    )
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Select MPs to display keyword focus.")

st.subheader("Underlying RQ3 concentration table")
st.dataframe(a.sort_values("n_questions", ascending=False), use_container_width=True, hide_index=True)
table_download_button(a, "rq3_filtered_mp_theme_concentration.csv")
