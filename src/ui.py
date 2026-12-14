"""Shared Streamlit presentation helpers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from config import APP_TITLE, CONFIDENCE_COLORS, PROJECT_ROOT

PAGES = [
    ("app.py", "Home"),
    ("pages/1_Historical_Overview.py", "1. Historical Overview"),
    ("pages/2_Network_Explorer.py", "2. Network Explorer"),
    ("pages/3_Scholar_Profiles.py", "3. Scholar Profiles"),
    ("pages/4_Network_Analysis.py", "4. Network Analysis"),
    ("pages/5_Knowledge_Geography.py", "5. Knowledge Geography"),
    ("pages/6_Historical_Timeline.py", "6. Historical Timeline"),
    ("pages/7_Methodology_and_Sources.py", "7. Methodology and Sources"),
]


def apply_styles() -> None:
    css_path = PROJECT_ROOT / "assets" / "styles" / "app.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def configure_page(title: str, subtitle: str = "") -> None:
    st.set_page_config(page_title=f"{title} | {APP_TITLE}", page_icon="N", layout="wide", initial_sidebar_state="expanded")
    apply_styles()
    st.sidebar.markdown(f"### {APP_TITLE}")
    st.sidebar.caption("Digital humanities reconstruction")
    st.sidebar.markdown("**Dashboard pages**")
    st.sidebar.markdown("\n".join(f"- {label}" for _, label in PAGES))
    st.sidebar.caption("Use the page selector above to navigate between pages.")
    st.sidebar.divider()
    st.sidebar.caption("All relationships are source-linked; confidence is shown throughout.")
    if title != "Home":
        st.markdown(f"# {title}")
        if subtitle:
            st.markdown(f"*{subtitle}*")


def hero(title: str, description: str) -> None:
    st.markdown(
        f'<div class="nk-hero"><h1 style="color:#fff8e8;margin-top:0;">{title}</h1><p>{description}</p></div>',
        unsafe_allow_html=True,
    )


def card(title: str, value: object, caption: str = "") -> None:
    caption_html = f'<div style="color:#6b5b4b;font-size:0.85rem;">{caption}</div>' if caption else ""
    st.markdown(
        f'<div class="nk-card"><h3>{title}</h3><div class="nk-value">{value}</div>{caption_html}</div>',
        unsafe_allow_html=True,
    )


def note(message: str, warning: bool = False) -> None:
    css_class = "nk-warning" if warning else "nk-note"
    st.markdown(f'<div class="{css_class}">{message}</div>', unsafe_allow_html=True)


def badge(text: str, color: str = "#7a4a22") -> str:
    return f'<span class="nk-badge" style="background:{color};">{text}</span>'


def confidence_badge(level: str) -> str:
    return badge(str(level).title(), CONFIDENCE_COLORS.get(str(level).title(), "#7A7A7A"))


def source_markdown(source_ids: object, sources: pd.DataFrame) -> str:
    from src.data_loader import parse_id_list

    ids = parse_id_list(source_ids)
    if not ids:
        return "_No source recorded_"
    lookup = sources.set_index("source_id").to_dict("index")
    parts = []
    for source_id in ids:
        record = lookup.get(source_id)
        if not record:
            parts.append(f"`{source_id}` (unresolved)")
            continue
        title = str(record.get("title", source_id))
        url = str(record.get("url", "")).strip()
        label = f"{source_id}: {title}"
        parts.append(f"[{label}]({url})" if url.startswith("http") else label)
    return " &middot; ".join(parts)


def display_table(frame: pd.DataFrame, **kwargs) -> None:
    if frame.empty:
        st.info("No records match the current selection.")
    else:
        st.dataframe(frame, width="stretch", hide_index=True, **kwargs)
