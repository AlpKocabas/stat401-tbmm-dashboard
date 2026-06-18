from __future__ import annotations

import plotly.express as px
import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, table_download_button
from utils.formatting import clean_options, fmt_int, fmt_pct, metric_row, add_methodology_box, ensure_datetime

st.set_page_config(page_title="RQ4 Institution Response", layout="wide")
outputs_dir = get_outputs_dir()

st.title("RQ4 — Target institutions and response performance")
add_methodology_box(
    "The target field is treated as target institution, not only ministry, because it may include ministries, TBMM Presidency, and Presidency/Executive recipients. "
    "Answer rates use finalized records only; response delay is shown only where delay information is available."
)

perf = load_table("rq4_institution_response_performance.csv", outputs_dir)
ministry_perf = load_table("rq4_ministry_only_response_performance.csv", outputs_dir)
policy_mix = load_table("rq4_institution_policy_mix.csv", outputs_dir)
monthly = ensure_datetime(load_table("rq4_institution_monthly_response_performance.csv", outputs_dir), "month_start")

institution_types = clean_options(perf["institution_type"])
selected_types = st.sidebar.multiselect("Institution type", institution_types, default=institution_types)
min_questions = st.sidebar.slider("Minimum question rows", 0, 5000, 0, step=100)
show_ministries_only = st.sidebar.checkbox("Show ministries only", value=False)

base = ministry_perf if show_ministries_only else perf
filtered = base[base["institution_type"].isin(selected_types) & (base["n_questions"] >= min_questions)].copy()

metric_row([
    ("Institutions shown", fmt_int(filtered["target_institution_dashboard"].nunique())),
    ("Question rows", fmt_int(filtered["n_questions"].sum())),
    ("Finalized records", fmt_int(filtered["n_finalized"].sum())),
    ("Known delay records", fmt_int(filtered["n_known_delay"].sum())),
])

st.subheader("Most targeted institutions")
if not filtered.empty:
    top_df = filtered.sort_values("n_questions", ascending=False).head(20)
    fig = px.bar(
        top_df.sort_values("n_questions"),
        x="n_questions",
        y="target_institution_dashboard",
        color="institution_type",
        orientation="h",
        hover_data=["n_motions", "n_mps", "answer_rate_among_finalized", "late_rate_among_answered"],
        labels={"n_questions": "Question rows", "target_institution_dashboard": "Institution", "institution_type": "Type"},
        title="Top target institutions by question rows",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data under current filters.")

st.subheader("Response performance comparison")
if not filtered.empty:
    scatter_df = filtered[filtered["n_finalized"] > 0].copy()
    fig = px.scatter(
        scatter_df,
        x="answer_rate_among_finalized",
        y="late_rate_among_answered",
        size="n_questions",
        color="institution_type",
        hover_name="target_institution_dashboard",
        hover_data=["n_finalized", "n_known_delay", "avg_known_response_delay_days", "unanswered_rate_among_finalized"],
        labels={
            "answer_rate_among_finalized": "Answer rate among finalized",
            "late_rate_among_answered": "Late rate among answered",
            "institution_type": "Type",
        },
        title="Answer rate vs late-answer rate",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Policy mix for selected institutions")
institution_options = clean_options(filtered["target_institution_dashboard"])
default_institutions = filtered.sort_values("n_questions", ascending=False)["target_institution_dashboard"].head(5).tolist()
selected_institutions = st.sidebar.multiselect("Institutions for policy mix/trend", institution_options, default=default_institutions)

mix_df = policy_mix[policy_mix["target_institution_dashboard"].isin(selected_institutions)].copy()
if not mix_df.empty:
    mix_df = mix_df.sort_values("n_questions", ascending=False).head(100)
    fig = px.bar(
        mix_df,
        x="policy_category_clean",
        y="n_questions",
        color="target_institution_dashboard",
        barmode="group",
        hover_data=["answer_rate_among_finalized", "late_rate_among_answered", "n_motions"],
        labels={"policy_category_clean": "Policy category", "n_questions": "Question rows", "target_institution_dashboard": "Institution"},
        title="Policy mix of selected target institutions",
    )
    fig.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig, use_container_width=True)

trend_df = monthly[monthly["target_institution_dashboard"].isin(selected_institutions)].copy()
if not trend_df.empty:
    st.subheader("Monthly answer-rate trend")
    fig = px.line(
        trend_df,
        x="month_start",
        y="answer_rate_among_finalized",
        color="target_institution_dashboard",
        markers=True,
        labels={"month_start": "Month", "answer_rate_among_finalized": "Answer rate", "target_institution_dashboard": "Institution"},
        title="Monthly answer rate, complete months only",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Underlying RQ4 table")
st.dataframe(filtered.sort_values("n_questions", ascending=False), use_container_width=True, hide_index=True)
table_download_button(filtered, "rq4_filtered_institution_response_performance.csv")
