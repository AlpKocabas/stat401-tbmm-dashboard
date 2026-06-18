from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, table_download_button
from utils.formatting import clean_options, fmt_int, metric_row, add_methodology_box, ensure_datetime

st.set_page_config(page_title="RQ2 MP Activity", layout="wide")
outputs_dir = get_outputs_dir()

st.title("RQ2 — MP parliamentary activity over time")
add_methodology_box(
    "This page identifies the most active MPs by question rows and unique motions. "
    "MP province is metadata/electoral location, not a province extracted from question text."
)

summary = load_table("rq2_mp_activity_summary.csv", outputs_dir)
monthly = ensure_datetime(load_table("rq2_mp_monthly_activity.csv", outputs_dir), "month_start")
policy = load_table("rq2_mp_policy_distribution.csv", outputs_dir)

party_options = clean_options(summary["party_dashboard"])
province_options = clean_options(summary["mp_province_clean"])
selected_parties = st.sidebar.multiselect("Party", party_options, default=party_options)
selected_provinces = st.sidebar.multiselect("MP province metadata", province_options, default=province_options)
top_n = st.sidebar.slider("Top N MPs", 5, 50, 20)

filtered_summary = summary[summary["party_dashboard"].isin(selected_parties) & summary["mp_province_clean"].isin(selected_provinces)].copy()
filtered_monthly = monthly[monthly["party_dashboard"].isin(selected_parties) & monthly["mp_province_clean"].isin(selected_provinces)].copy()
filtered_policy = policy[policy["party_dashboard"].isin(selected_parties) & policy["mp_province_clean"].isin(selected_provinces)].copy()

top_mps = filtered_summary.head(top_n)

metric_row([
    ("MPs shown", fmt_int(filtered_summary["mp_name_key_clean"].nunique())),
    ("Question rows", fmt_int(filtered_summary["n_questions"].sum())),
    ("Unique motions", fmt_int(filtered_summary["n_motions"].sum())),
    ("Policy categories", fmt_int(filtered_policy["policy_category_clean"].nunique())),
])

st.subheader("Most active MPs")
if not top_mps.empty:
    fig = px.bar(
        top_mps.sort_values("n_questions"),
        x="n_questions",
        y="mp_name_clean",
        color="party_dashboard",
        orientation="h",
        hover_data=["n_motions", "mp_province_clean", "n_policy_categories", "avg_questions_per_motion"],
        labels={"n_questions": "Question rows", "mp_name_clean": "MP", "party_dashboard": "Party"},
        title="Top MPs by question rows",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data under current filters.")

st.subheader("Monthly activity trend")
mp_label_map = dict(zip(top_mps["mp_name_key_clean"], top_mps["mp_name_clean"] + " | " + top_mps["party_dashboard"] + " | " + top_mps["mp_province_clean"]))
selected_mp_keys = st.sidebar.multiselect(
    "MPs for trend/policy focus",
    options=list(mp_label_map.keys()),
    format_func=lambda x: mp_label_map.get(x, x),
    default=list(mp_label_map.keys())[:5],
)
trend_df = filtered_monthly[filtered_monthly["mp_name_key_clean"].isin(selected_mp_keys)].copy()
if not trend_df.empty:
    fig = px.line(
        trend_df,
        x="month_start",
        y="n_questions",
        color="mp_name_clean",
        markers=True,
        labels={"month_start": "Month", "n_questions": "Question rows", "mp_name_clean": "MP"},
        title="Monthly MP activity, complete months only",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Select at least one MP for the trend chart.")

st.subheader("Policy focus of selected MPs")
policy_df = filtered_policy[filtered_policy["mp_name_key_clean"].isin(selected_mp_keys)].copy()
if not policy_df.empty:
    fig = px.bar(
        policy_df.sort_values("n_questions", ascending=False).head(80),
        x="policy_category_clean",
        y="n_questions",
        color="mp_name_clean",
        barmode="group",
        hover_data=["share_within_mp", "n_motions"],
        labels={"policy_category_clean": "Policy category", "n_questions": "Question rows", "mp_name_clean": "MP"},
        title="Policy distribution for selected MPs",
    )
    fig.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No policy distribution under current filters.")

st.subheader("Underlying RQ2 table")
st.dataframe(filtered_summary, use_container_width=True, hide_index=True)
table_download_button(filtered_summary, "rq2_filtered_mp_activity_summary.csv")
