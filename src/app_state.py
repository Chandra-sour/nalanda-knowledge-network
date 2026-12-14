"""Cached application state shared by all Streamlit pages."""

from __future__ import annotations

from typing import Any

import streamlit as st

from src.data_cleaning import clean_dataset
from src.data_loader import load_dataset
from src.graph_builder import build_graph
from src.validation import validate_dataset


@st.cache_data(show_spinner=False)
def get_data() -> dict[str, Any]:
    """Load, clean and validate the curated CSV dataset once per session."""
    raw = load_dataset()
    cleaned = clean_dataset(raw)
    validation = validate_dataset(cleaned.nodes, cleaned.edges, cleaned.sources, cleaned.places)
    return {
        "nodes": cleaned.nodes,
        "edges": cleaned.edges,
        "sources": cleaned.sources,
        "places": cleaned.places,
        "validation": validation.as_dict(),
        "cleaning": cleaned.report.as_dict(),
    }


def get_graph(data: dict[str, Any] | None = None):
    """Build the directed graph from the cached cleaned tables."""
    state = data or get_data()
    return build_graph(state["nodes"], state["edges"])
