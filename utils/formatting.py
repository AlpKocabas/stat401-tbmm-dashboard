from __future__ import annotations

import math
from typing import Iterable

import pandas as pd
import streamlit as st


def fmt_int(value) -> str:
    try:
        return f"{int(float(value)):,}"
    except Exception:
        return str(value)


def fmt_pct(value) -> str:
    try:
        if pd.isna(value):
            return "n/a"
        return f"{float(value) * 100:.1f}%"
    except Exception:
        return str(value)


def fmt_float(value, digits: int = 1) -> str:
    try:
        if pd.isna(value):
            return "n/a"
        return f"{float(value):,.{digits}f}"
    except Exception:
        return str(value)


def metric_row(metrics: Iterable[tuple[str, object]], columns: int = 4) -> None:
    metrics = list(metrics)
    cols = st.columns(min(columns, max(1, len(metrics))))
    for i, (label, value) in enumerate(metrics):
        cols[i % len(cols)].metric(label, value)


def clean_options(values) -> list:
    if values is None:
        return []
    series = pd.Series(values).dropna().astype(str)
    return sorted(series.unique().tolist())


def filter_multiselect(label: str, options: list, default: list | None = None, max_default: int = 8) -> list:
    if default is None:
        default = options[:max_default]
    return st.sidebar.multiselect(label, options=options, default=default)


def add_methodology_box(text: str) -> None:
    st.info(text)


def ensure_datetime(df: pd.DataFrame, col: str) -> pd.DataFrame:
    if col in df.columns:
        df = df.copy()
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df
