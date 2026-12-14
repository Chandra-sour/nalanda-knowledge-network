"""Page 7: methodology, validation results, sources and academic interpretation."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import streamlit as st

from config import CONFIDENCE_LEVELS
from src.app_state import get_data, get_graph
from src.ui import card, configure_page, note

configure_page(
    "Methodology and Sources",
    "How the reconstruction was built, checked and interpreted",
)

state = get_data()
validation = state["validation"]
cleaning = state["cleaning"]
sources = state["sources"]
graph = get_graph(state)

st.subheader("Data collection and source selection")
st.markdown(
    """
    The dataset was assembled from UNESCO World Heritage documentation, the translated travel accounts of Xuanzang
    and Yijing, modern scholarly research, and Nalanda University institutional materials. Primary accounts are
    prioritised for seventh-century observations; modern scholarship is used for archaeology, chronology and critical
    interpretation. Traditional lists of Nalanda masters are retained only as explicitly low-confidence attributions.
    """
)

st.subheader("Data cleaning")
st.markdown(
    """
    All CSV fields are read as text, trimmed and preserved. Numeric year and coordinate columns are normalised into
    parallel numeric fields for analysis. Blank descriptions are replaced with an explicit placeholder, duplicate
    exact rows are reported, and confidence labels are title-cased. No problematic record is silently discarded.
    """
)
cleaning_rows = [
    {"Check": "Exact duplicate node rows", "Count": len(cleaning["duplicate_node_rows"])},
    {"Check": "Exact duplicate edge rows", "Count": len(cleaning["duplicate_edge_rows"])},
    {"Check": "Blank node descriptions filled", "Count": len(cleaning["blank_descriptions"])},
    {"Check": "Confidence labels normalised", "Count": cleaning["normalized_confidence_values"]},
]
st.dataframe(cleaning_rows, width="stretch", hide_index=True)

st.subheader("Relationship classification and confidence scoring")
st.markdown(
    """
    Relationships use a controlled vocabulary such as `teacher_of`, `studied_at`, `wrote`, `travelled_to`,
    `transmitted_knowledge_to` and `associated_with`. Direction follows the meaning of the relationship.
    Confidence is assigned as follows:
    """
)
st.markdown(
    """
    - **High** - directly supported by a reliable historical, archaeological or scholarly source.
    - **Medium** - supported by reputable secondary research but not directly established.
    - **Low** - uncertain, disputed, or based on indirect or traditional evidence.
    """
)

st.subheader("Validation report")
count_cols = st.columns(4)
with count_cols[0]:
    card("Valid nodes", validation["valid_nodes"])
with count_cols[1]:
    card("Valid edges", validation["valid_edges"])
with count_cols[2]:
    card("Missing references", validation["missing_references"])
with count_cols[3]:
    card("Duplicate records", validation["duplicate_records"])

count_cols2 = st.columns(4)
with count_cols2[0]:
    card("Unverified relationships", validation["unverified_relationships"], "low confidence or incomplete evidence")
with count_cols2[1]:
    card("Invalid dates", validation["invalid_dates"])
with count_cols2[2]:
    card("Invalid coordinates", validation["invalid_coordinates"])
with count_cols2[3]:
    card("Validation errors", validation["error_count"], f"warnings: {validation['warning_count']}")

if validation["passed"]:
    note("Structural validation passed. Advisory warnings identify relationships that should be interpreted cautiously.")
else:
    note(f"Validation found {validation['error_count']} error(s). Details are listed below.", warning=True)

issues = pd.DataFrame(validation["issues"])
if issues.empty:
    st.info("No validation issues were recorded.")
else:
    st.dataframe(issues, width="stretch", hide_index=True)

st.subheader("Network construction and analysis")
st.markdown(
    f"""
    A directed NetworkX graph was built with {graph.number_of_nodes()} nodes and {graph.number_of_edges()} edges.
    Node size in the explorer reflects total degree. Degree, betweenness and closeness centralities are computed with
    NetworkX; disconnected nodes are retained. Weakly connected components are reported, and community detection uses
    greedy modularity on the undirected projection. Computational communities are analytical groupings, not historically
    recognised schools. Centrality scores reflect the structure of this incomplete dataset and must not be read as
    definitive measures of historical importance.
    """
)

st.subheader("Nalanda Spirit: academic interpretation")
st.markdown(
    """
    The reconstruction illustrates knowledge as a collective and interdependent process. Teacher-student edges show
    that learning depended on documented relationships between people. Subject and text edges show that ideas were
    carried through disciplined study and writing rather than through isolated discoveries. Institutional and geographic
    edges show how Nalanda participated in wider networks of learning across South Asia, Southeast Asia, China and Tibet.

    Xuanzang's and Yijing's accounts are especially important because they document movement, study and translation.
    Their records show cross-cultural transmission: texts and practices were carried to East Asia, while students from
    abroad came to Magadha. At the same time, the graph shows preservation: later traditions, manuscript cultures and
    modern institutions continue to transmit interpretations of Nalanda's learning. The network model makes these
    relationships visible without claiming that every historically possible connection can now be verified.
    """
)

st.subheader("Limitations")
st.markdown(
    """
    The dataset is small and preliminary. Surviving records are uneven, and many figures known from later tradition
    cannot be securely placed at Nalanda. Pilgrim accounts include hearsay and pious narrative alongside firsthand
    observation. Archaeological evidence can confirm the site's scale and chronology but rarely identifies individual
    teaching events. Coordinates are modern reference points. Transmission lines are schematic and do not reconstruct
    exact routes. The application is therefore a digital humanities experiment in responsible reconstruction, not a
    complete historical database.
    """
)

st.subheader("Bibliography and source table")
source_search = st.text_input("Search sources by author, title or type", key="source_search")
source_type = st.selectbox(
    "Source type",
    ["All"] + sorted(sources["source_type"].unique().tolist()),
    key="source_type_filter",
)
filtered_sources = sources.copy()
if source_search.strip():
    needle = source_search.strip().lower()
    filtered_sources = filtered_sources[
        filtered_sources.apply(
            lambda row: needle in " ".join([str(row["author"]), str(row["title"]), str(row["source_type"])]).lower(),
            axis=1,
        )
    ]
if source_type != "All":
    filtered_sources = filtered_sources[filtered_sources["source_type"] == source_type]

st.dataframe(
    filtered_sources[["source_id", "author", "title", "publication_year", "source_type", "url"]].rename(
        columns={
            "source_id": "ID",
            "author": "Author",
            "title": "Title",
            "publication_year": "Year",
            "source_type": "Type",
            "url": "URL",
        }
    ),
    width="stretch",
    hide_index=True,
)

with st.expander("Full citations"):
    for _, row in filtered_sources.iterrows():
        st.markdown(f"- {row['citation']}")
