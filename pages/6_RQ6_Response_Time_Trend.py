from __future__ import annotations

import plotly.express as px
import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, table_download_button
from utils.formatting import clean_options, fmt_int, metric_row, add_methodology_box, ensure_datetime

st.set_page_config(page_title="RQ6 Response Trends", layout="wide")
outputs_dir = get_outputs_dir()

st.title("RQ6 — Does response performance change over time?")
add_methodology_box(
    "This page uses complete months only. Response-rate denominators exclude pending and withdrawn records; delay trends are based only on records with known delay information."
)

monthly = ensure_datetime(load_table("rq6_monthly_response_performance.csv", outputs_dir), "month_start")
inst_monthly = ensure_datetime(load_table("rq6_institution_monthly_response_performance.csv", outputs_dir), "month_start")
top_inst_monthly = ensure_datetime(load_table("rq6_top10_institution_monthly_response_performance.csv", outputs_dir), "month_start")
party_monthly = ensure_datetime(load_table("rq6_party_monthly_response_performance.csv", outputs_dir), "month_start")

metric_row([
    ("Complete months", fmt_int(monthly["month_start"].nunique())),
    ("Question rows", fmt_int(monthly["n_questions"].sum())),
    ("Finalized records", fmt_int(monthly["n_finalized"].sum())),
    ("Known delay records", fmt_int(monthly["n_known_delay"].sum())),
])

st.subheader("Overall response performance over time")
if not monthly.empty:
    metric = st.radio(
        "Metric",
        ["answer_rate_among_finalized", "late_rate_among_answered", "unanswered_rate_among_finalized", "avg_known_response_delay_days"],
        horizontal=True,
    )
    fig = px.line(
        monthly,
        x="month_start",
        y=metric,
        markers=True,
        hover_data=["n_questions", "n_finalized", "n_answered", "n_known_delay"],
        labels={"month_start": "Month", metric: metric.replace("_", " ")},
        title="Monthly response performance, complete months only",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Institution-level time trends")
institution_options = clean_options(inst_monthly["target_institution_dashboard"])
default_institutions = top_inst_monthly["target_institution_dashboard"].drop_duplicates().head(5).tolist()
selected_institutions = st.sidebar.multiselect("Institutions", institution_options, default=default_institutions)
institution_metric = st.sidebar.selectbox(
    "Institution trend metric",
    ["answer_rate_among_finalized", "late_rate_among_answered", "unanswered_rate_among_finalized", "n_questions"],
)
inst_df = inst_monthly[inst_monthly["target_institution_dashboard"].isin(selected_institutions)].copy()
if not inst_df.empty:
    fig = px.line(
        inst_df,
        x="month_start",
        y=institution_metric,
        color="target_institution_dashboard",
        markers=True,
        hover_data=["n_questions", "n_finalized", "n_answered", "institution_type"],
        labels={"month_start": "Month", institution_metric: institution_metric.replace("_", " "), "target_institution_dashboard": "Institution"},
        title="Institution-level monthly trend",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Select at least one institution.")

st.subheader("Party-level time trends")
party_options = clean_options(party_monthly["party_dashboard"])
selected_parties = st.sidebar.multiselect("Parties", party_options, default=party_options[:5])
party_metric = st.sidebar.selectbox(
    "Party trend metric",
    ["answer_rate_among_finalized", "late_rate_among_answered", "unanswered_rate_among_finalized", "n_questions"],
)
party_df = party_monthly[party_monthly["party_dashboard"].isin(selected_parties)].copy()
if not party_df.empty:
    fig = px.line(
        party_df,
        x="month_start",
        y=party_metric,
        color="party_dashboard",
        markers=True,
        hover_data=["n_questions", "n_finalized", "n_answered"],
        labels={"month_start": "Month", party_metric: party_metric.replace("_", " "), "party_dashboard": "Party"},
        title="Party-level monthly trend",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Underlying RQ6 monthly table")
st.dataframe(monthly, use_container_width=True, hide_index=True)
table_download_button(monthly, "rq6_monthly_response_performance.csv")
