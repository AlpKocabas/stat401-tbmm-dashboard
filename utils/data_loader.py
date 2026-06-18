from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd
import streamlit as st

APP_ROOT = Path(__file__).resolve().parents[1]


def _unique_existing_candidates() -> list[Path]:
    raw_candidates = []
    env_path = os.environ.get("TBMM_OUTPUTS_DIR")
    if env_path:
        raw_candidates.append(Path(env_path))

    raw_candidates.extend([
        APP_ROOT / "outputs",
        APP_ROOT / "data" / "outputs",
        APP_ROOT.parent / "outputs",
        Path.cwd() / "outputs",
        Path.cwd().parent / "outputs",
    ])

    seen = set()
    candidates: list[Path] = []
    for p in raw_candidates:
        try:
            resolved = p.expanduser().resolve()
        except Exception:
            resolved = p
        if str(resolved) not in seen:
            candidates.append(resolved)
            seen.add(str(resolved))
    return candidates


def auto_detect_outputs_dir() -> Path:
    for candidate in _unique_existing_candidates():
        if (candidate / "rq_analysis" / "tables").exists() or (candidate / "cleaned_data").exists():
            return candidate
    return APP_ROOT / "outputs"


def get_outputs_dir() -> Path:
    """Return the outputs folder selected in the sidebar.

    Expected structure:
    outputs/
      cleaned_data/
      rq_analysis/tables/
    """
    default_path = auto_detect_outputs_dir()
    if "tbmm_outputs_dir" not in st.session_state:
        st.session_state["tbmm_outputs_dir"] = str(default_path)

    with st.sidebar.expander("Data path settings", expanded=False):
        path_str = st.text_input(
            "Outputs folder",
            value=st.session_state["tbmm_outputs_dir"],
            help="Select the folder that contains cleaned_data/ and rq_analysis/tables/.",
        )
        st.session_state["tbmm_outputs_dir"] = path_str
        st.caption("Recommended: keep the Streamlit files in the same project folder as outputs/.")

    return Path(st.session_state["tbmm_outputs_dir"]).expanduser().resolve()


def table_path(outputs_dir: Path, file_name: str) -> Path:
    return outputs_dir / "rq_analysis" / "tables" / file_name


def cleaned_path(outputs_dir: Path, file_name: str) -> Path:
    return outputs_dir / "cleaned_data" / file_name


@st.cache_data(show_spinner=False)
def read_csv_cached(path_str: str, parse_dates: Optional[tuple[str, ...]] = None) -> pd.DataFrame:
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    parse_dates = list(parse_dates or [])
    return pd.read_csv(path, parse_dates=parse_dates)


def load_table(file_name: str, outputs_dir: Optional[Path] = None, parse_dates: Optional[Iterable[str]] = None) -> pd.DataFrame:
    outputs_dir = outputs_dir or get_outputs_dir()
    path = table_path(outputs_dir, file_name)
    try:
        return read_csv_cached(str(path), tuple(parse_dates or []))
    except FileNotFoundError:
        st.error(f"Required table was not found: `{path}`")
        st.stop()


def safe_load_table(file_name: str, outputs_dir: Optional[Path] = None, parse_dates: Optional[Iterable[str]] = None) -> pd.DataFrame:
    outputs_dir = outputs_dir or get_outputs_dir()
    path = table_path(outputs_dir, file_name)
    if not path.exists():
        return pd.DataFrame()
    return read_csv_cached(str(path), tuple(parse_dates or []))


def load_cleaned(file_name: str, outputs_dir: Optional[Path] = None, parse_dates: Optional[Iterable[str]] = None) -> pd.DataFrame:
    outputs_dir = outputs_dir or get_outputs_dir()
    path = cleaned_path(outputs_dir, file_name)
    try:
        return read_csv_cached(str(path), tuple(parse_dates or []))
    except FileNotFoundError:
        st.error(f"Required cleaned data file was not found: `{path}`")
        st.stop()


def required_table_status(outputs_dir: Path) -> pd.DataFrame:
    required = [
        "dashboard_kpi_summary.csv",
        "dashboard_rq_summary.csv",
        "00_rq_input_validation_checks.csv",
        "00_data_sufficiency_and_limitations.csv",
        "rq1_party_policy_counts.csv",
        "rq2_mp_activity_summary.csv",
        "rq3_mp_theme_concentration.csv",
        "rq4_institution_response_performance.csv",
        "rq5_high_risk_segments_top100.csv",
        "rq6_monthly_response_performance.csv",
    ]
    rows = []
    for name in required:
        path = table_path(outputs_dir, name)
        rows.append({"file": name, "exists": path.exists(), "path": str(path)})
    return pd.DataFrame(rows)


def table_download_button(df: pd.DataFrame, file_name: str, label: str = "Download table") -> None:
    csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label=label,
        data=csv_bytes,
        file_name=file_name,
        mime="text/csv",
        use_container_width=True,
    )
