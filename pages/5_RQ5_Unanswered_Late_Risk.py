from __future__ import annotations

import plotly.express as px
import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, table_download_button
from utils.formatting import fmt_int, metric_row, add_methodology_box

st.set_page_config(page_title="RQ5 Unanswered/Late Risk", layout="wide")
outputs_dir = get_outputs_dir()

st.title("RQ5 — Which question types tend to be unanswered or delayed?")
add_methodology_box(
    "This page summarizes unanswered and late-answer tendencies by policy, party, institution, question-length bucket, and high-risk segments. "
    "Unanswered rates use finalized denominators; late rates use answered denominators."
)

by_policy = load_table("rq5_unanswered_late_by_policy.csv", outputs_dir)
by_party = load_table("rq5_unanswered_late_by_party.csv", outputs_dir)
by_institution = load_table("rq5_unanswered_late_by_institution.csv", outputs_dir)
by_length = load_table("rq5_question_type_length_buckets.csv", outputs_dir)
high_risk = load_table("rq5_high_risk_segments_top100.csv", outputs_dir)
segments = load_table("rq5_all_policy_institution_party_segments_min200.csv", outputs_dir)

min_questions_policy = st.sidebar.slider("Minimum question rows for policy/institution charts", 0, 5000, 100, step=100)
top_n = st.sidebar.slider("Top N rows", 5, 50, 20)

metric_row([
    ("Policy groups", fmt_int((by_policy["n_questions"] >= min_questions_policy).sum())),
    ("Party groups", fmt_int(len(by_party))),
    ("Institution groups", fmt_int((by_institution["n_questions"] >= min_questions_policy).sum())),
    ("High-risk segments", fmt_int(len(high_risk))),
])

st.subheader("Unanswered tendency by policy category")
policy_df = by_policy[by_policy["n_questions"] >= min_questions_policy].sort_values("unanswered_rate_among_finalized", ascending=False).head(top_n)
if not policy_df.empty:
    fig = px.bar(
        policy_df.sort_values("unanswered_rate_among_finalized"),
        x="unanswered_rate_among_finalized",
        y="policy_category_clean",
        orientation="h",
        hover_data=["n_questions", "n_finalized", "answer_rate_among_finalized", "late_rate_among_answered"],
        labels={"unanswered_rate_among_finalized": "Unanswered rate", "policy_category_clean": "Policy category"},
        title="Policy categories with highest unanswered rate among finalized records",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No policy groups under current filters.")

st.subheader("Late-answer tendency by target institution")
inst_df = by_institution[by_institution["n_questions"] >= min_questions_policy].sort_values("late_rate_among_answered", ascending=False).head(top_n)
if not inst_df.empty:
    fig = px.bar(
        inst_df.sort_values("late_rate_among_answered"),
        x="late_rate_among_answered",
        y="target_institution_dashboard",
        color="institution_type",
        orientation="h",
        hover_data=["n_questions", "n_answered", "avg_known_response_delay_days", "unanswered_rate_among_finalized"],
        labels={"late_rate_among_answered": "Late rate among answered", "target_institution_dashboard": "Institution"},
        title="Institutions with highest late-answer rate",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Party-level response risk")
party_df = by_party.sort_values("unanswered_rate_among_finalized", ascending=False)
fig = px.bar(
    party_df,
    x="party_dashboard",
    y=["unanswered_rate_among_finalized", "late_rate_among_answered"],
    barmode="group",
    labels={"value": "Rate", "party_dashboard": "Party", "variable": "Metric"},
    title="Unanswered and late-answer rates by party",
)
fig.update_layout(xaxis_tickangle=-30)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Question length buckets")
if not by_length.empty:
    fig = px.bar(
        by_length,
        x="question_length_bucket",
        y=["unanswered_rate_among_finalized", "late_rate_among_answered"],
        barmode="group",
        hover_data=["n_questions", "n_finalized", "n_answered"],
        labels={"question_length_bucket": "Question length bucket", "value": "Rate", "variable": "Metric"},
        title="Response risk by question length bucket",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("High-risk policy × institution × party segments")
if not high_risk.empty:
    fig = px.scatter(
        high_risk.head(top_n),
        x="unanswered_rate_among_finalized",
        y="late_rate_among_answered",
        size="n_questions",
        color="party_dashboard",
        hover_name="target_institution_dashboard",
        hover_data=["policy_category_clean", "institution_type", "risk_score_unanswered_plus_late", "n_finalized"],
        labels={
            "unanswered_rate_among_finalized": "Unanswered rate",
            "late_rate_among_answered": "Late rate among answered",
            "party_dashboard": "Party",
        },
        title="High-risk segments by unanswered and late-answer rates",
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(high_risk, use_container_width=True, hide_index=True)
table_download_button(high_risk, "rq5_high_risk_segments_top100.csv")
