from __future__ import annotations

import streamlit as st

from utils.data_loader import get_outputs_dir, load_table, required_table_status, table_download_button

st.set_page_config(page_title="Data Checks", layout="wide")
outputs_dir = get_outputs_dir()

st.title("Data checks and output manifest")

st.subheader("Required dashboard table status")
status = required_table_status(outputs_dir)
st.dataframe(status, use_container_width=True, hide_index=True)

st.subheader("Stage 3 output manifest")
manifest = load_table("00_output_manifest_tables.csv", outputs_dir)
st.dataframe(manifest, use_container_width=True, hide_index=True)
table_download_button(manifest, "00_output_manifest_tables.csv")

st.subheader("RQ coverage report")
coverage = load_table("00_rq_coverage_report.csv", outputs_dir)
st.dataframe(coverage, use_container_width=True, hide_index=True)
table_download_button(coverage, "00_rq_coverage_report.csv")

st.subheader("Input validation checks")
validation = load_table("00_rq_input_validation_checks.csv", outputs_dir)
st.dataframe(validation, use_container_width=True, hide_index=True)
table_download_button(validation, "00_rq_input_validation_checks.csv")
