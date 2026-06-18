from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, table_download_button
from utils.formatting import clean_options, fmt_int, fmt_pct, metric_row, add_methodology_box, ensure_datetime

st.set_page_config(page_title="RQ1 Party-Policy Focus", layout="wide")
outputs_dir = get_outputs_dir()

st.title("RQ1 — Party-policy focus and time trends")
add_methodology_box(
    "This page compares how frequently dashboard-level parties raise each policy category. "
    "Monthly trends use complete months only, so incomplete boundary months are excluded by construction."
)

counts = load_table("rq1_party_policy_counts.csv", outputs_dir)
monthly = ensure_datetime(load_table("rq1_party_policy_monthly_trend.csv", outputs_dir), "month_start")
overall_monthly = ensure_datetime(load_table("rq1_policy_monthly_overall.csv", outputs_dir), "month_start")

party_options = clean_options(counts["party_dashboard"])
policy_options = clean_options(counts["policy_category_clean"])

selected_parties = st.sidebar.multiselect("Party", party_options, default=party_options)
selected_policies = st.sidebar.multiselect("Policy category", policy_options, default=policy_options[:10])
top_n = st.sidebar.slider("Top N categories in bar chart", 5, 25, 15)

filtered_counts = counts[counts["party_dashboard"].isin(selected_parties) & counts["policy_category_clean"].isin(selected_policies)].copy()
filtered_monthly = monthly[monthly["party_dashboard"].isin(selected_parties) & monthly["policy_category_clean"].isin(selected_policies)].copy()

metric_row([
    ("Question rows", fmt_int(filtered_counts["n_questions"].sum())),
    ("Unique motions", fmt_int(filtered_counts["n_motions"].sum())),
    ("Parties shown", fmt_int(filtered_counts["party_dashboard"].nunique())),
    ("Policy categories shown", fmt_int(filtered_counts["policy_category_clean"].nunique())),
])

st.subheader("Policy volume by party")
plot_df = filtered_counts.groupby(["policy_category_clean", "party_dashboard"], as_index=False)["n_questions"].sum()
if not plot_df.empty:
    top_policies = plot_df.groupby("policy_category_clean")["n_questions"].sum().sort_values(ascending=False).head(top_n).index
    plot_df = plot_df[plot_df["policy_category_clean"].isin(top_policies)]
    fig = px.bar(
        plot_df,
        x="policy_category_clean",
        y="n_questions",
        color="party_dashboard",
        barmode="group",
        labels={"policy_category_clean": "Policy category", "n_questions": "Question rows", "party_dashboard": "Party"},
        title="Question rows by policy category and party",
    )
    fig.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data under current filters.")

st.subheader("Share of each policy category within party")
heat_df = filtered_counts.pivot_table(
    index="party_dashboard", columns="policy_category_clean", values="share_within_party", fill_value=0
)
if not heat_df.empty:
    fig = px.imshow(
        heat_df,
        aspect="auto",
        text_auto=".1%",
        labels={"x": "Policy category", "y": "Party", "color": "Share within party"},
        title="Policy share within each party",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Select at least one party and one policy category.")

st.subheader("Monthly trend")
if not filtered_monthly.empty:
    trend_mode = st.radio("Trend grouping", ["Policy category", "Party"], horizontal=True)
    color_col = "policy_category_clean" if trend_mode == "Policy category" else "party_dashboard"
    trend_df = filtered_monthly.groupby(["month_start", color_col], as_index=False)["n_questions"].sum()
    fig = px.line(
        trend_df,
        x="month_start",
        y="n_questions",
        color=color_col,
        markers=True,
        labels={"month_start": "Month", "n_questions": "Question rows", color_col: trend_mode},
        title="Monthly trend, complete months only",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No monthly trend data under current filters.")

st.subheader("Underlying RQ1 table")
st.dataframe(filtered_counts.sort_values("n_questions", ascending=False), use_container_width=True, hide_index=True)
table_download_button(filtered_counts, "rq1_filtered_party_policy_counts.csv")
