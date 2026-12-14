"""Home page for the Nalanda Knowledge Network dashboard."""

import streamlit as st

from src.app_state import get_data, get_graph
from src.graph_builder import graph_summary
from src.ui import card, configure_page, hero, note, source_markdown

configure_page(
    "Home",
    "A source-linked reconstruction of Nalanda's historical knowledge network",
)

state = get_data()
graph = get_graph(state)
summary = graph_summary(graph)
validation = state["validation"]

hero(
    "Nalanda Knowledge Network",
    "Connecting scholars, texts, subjects, institutions and places through documented historical relationships.",
)

col1, col2, col3, col4 = st.columns(4)
with col1:
    card("Entities", summary["nodes"], "scholars, institutions, texts, subjects, places, patrons")
with col2:
    card("Relationships", summary["edges"], "each linked to at least one catalogued source")
with col3:
    card("Categories", len(summary["node_types"]), "node types in the reconstruction")
with col4:
    card("Confidence", "High / Medium / Low", "shown on every node and relationship")

st.subheader("Research questions")
left, right = st.columns(2)
with left:
    st.markdown(
        """
        1. Who were the important scholars associated with Nalanda?
        2. What subjects and intellectual traditions were studied?
        3. What documented teacher-student relationships existed?
        4. Which scholars connected different intellectual traditions?
        """
    )
with right:
    st.markdown(
        """
        5. How did knowledge travel between Nalanda and other regions?
        6. Which nodes are most connected in the reconstructed network?
        7. What does this network reveal about Nalanda's contribution to knowledge?
        """
    )

st.subheader("Explore the dashboard")
st.markdown(
    """
    - **Historical Overview** introduces the site and the network approach.
    - **Network Explorer** provides the interactive graph and evidence panel.
    - **Scholar Profiles** gives source-linked profiles without invented biographies.
    - **Network Analysis** presents centrality, components, communities and paths.
    - **Knowledge Geography** distinguishes geographical association from documented travel.
    - **Historical Timeline** browses entities by period band.
    - **Methodology and Sources** documents cleaning, confidence scoring and limitations.
    """
)

st.subheader("Foundational source")
st.markdown(source_markdown("S01", state["sources"]))
note(
    "This is a curated demonstration dataset for the Nalanda Spirit Foundational Course. "
    "It is deliberately small, source-linked and preliminary. Low-confidence traditional attributions "
    "are included only to show how uncertain evidence can be represented responsibly.",
)

if validation["error_count"]:
    note(f"Data validation found {validation['error_count']} error(s). See Methodology and Sources.", warning=True)
else:
    note(f"Validation passed with {validation['warning_count']} advisory warning(s), mostly low-confidence relationships.")
