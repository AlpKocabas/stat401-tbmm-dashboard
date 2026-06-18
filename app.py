from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, required_table_status, table_download_button
from utils.formatting import fmt_int, metric_row

st.set_page_config(
    page_title="STAT401 TBMM Written Questions Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

outputs_dir = get_outputs_dir()

st.title("STAT401 TBMM Written Questions Dashboard")
st.caption("Question-level analysis of TBMM written question motions: parties, MPs, policy areas, target institutions, and response performance.")

status = required_table_status(outputs_dir)
missing = status[~status["exists"]]
if not missing.empty:
    st.error("Some required dashboard tables are missing. Check the outputs folder path in the sidebar.")
    st.dataframe(status, use_container_width=True)
    st.stop()

kpi = load_table("dashboard_kpi_summary.csv", outputs_dir)
rq_summary = load_table("dashboard_rq_summary.csv", outputs_dir)
validation = load_table("00_rq_input_validation_checks.csv", outputs_dir)
limitations = load_table("00_data_sufficiency_and_limitations.csv", outputs_dir)

kpi_dict = dict(zip(kpi["kpi"], kpi["value"]))
metric_row([
    ("Question rows", fmt_int(kpi_dict.get("Question rows", "n/a"))),
    ("Unique motions", fmt_int(kpi_dict.get("Unique motions", "n/a"))),
    ("Unique MPs", fmt_int(kpi_dict.get("Unique MPs", "n/a"))),
    ("Policy categories", fmt_int(kpi_dict.get("Policy categories", "n/a"))),
])
metric_row([
    ("Dashboard parties", fmt_int(kpi_dict.get("Dashboard parties", "n/a"))),
    ("Target institutions", fmt_int(kpi_dict.get("Target institutions", "n/a"))),
    ("Date range", kpi_dict.get("Date range", "n/a")),
    ("Complete-month rows", fmt_int(kpi_dict.get("Complete-month rows", "n/a"))),
])

st.divider()

st.subheader("Research questions")
st.write("Use the sidebar or the links below to open each research-question page.")

page_map = {
    "RQ1": "pages/1_RQ1_Party_Policy.py",
    "RQ2": "pages/2_RQ2_MP_Activity.py",
    "RQ3": "pages/3_RQ3_MP_Themes.py",
    "RQ4": "pages/4_RQ4_Institution_Response.py",
    "RQ5": "pages/5_RQ5_Unanswered_Late_Risk.py",
    "RQ6": "pages/6_RQ6_Response_Time_Trend.py",
}

for _, row in rq_summary.iterrows():
    rq_id = row.get("rq_id", "")
    with st.container(border=True):
        left, right = st.columns([4, 1])
        left.markdown(f"**{rq_id}. {row.get('research_question', '')}**")
        left.caption(f"Main outputs: {row.get('main_outputs', '')}")
        if rq_id in page_map:
            right.page_link(page_map[rq_id], label=f"Open {rq_id}", use_container_width=True)

st.divider()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Validation checks")
    st.dataframe(validation, use_container_width=True, hide_index=True)
    table_download_button(validation, "00_rq_input_validation_checks.csv", "Download validation checks")

with col2:
    st.subheader("Data sufficiency and limitations")
    st.dataframe(limitations, use_container_width=True, hide_index=True)
    table_download_button(limitations, "00_data_sufficiency_and_limitations.csv", "Download limitations")

st.divider()
st.subheader("Methodological notes")
st.markdown(
    """
- Unit of analysis: one row represents one extracted question item.
- Motion-level counts use unique `motion_id`.
- Time-trend outputs use complete months by default.
- Response-rate denominators exclude pending and withdrawn records.
- Response delay is interpreted only where delay information is available.
- Province fields refer to MP metadata, not provinces mentioned inside question text.
    """
)
