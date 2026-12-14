"""Page 3: source-linked scholar profiles."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from config import CONFIDENCE_LEVELS, NODE_COLORS
from src.app_state import get_data, get_graph
from src.ui import badge, configure_page, note, source_markdown

configure_page(
    "Scholar Profiles",
    "Profiles built only from curated descriptions and documented relationships",
)

state = get_data()
nodes = state["nodes"]
edges = state["edges"]
sources = state["sources"]
places = state["places"]
graph = get_graph(state)

scholar_frame = nodes[nodes["node_type"] == "Scholar"].copy()
search = st.text_input("Search by name or alternative name", key="scholar_search")
confidence_filter = st.multiselect("Confidence level", CONFIDENCE_LEVELS, default=CONFIDENCE_LEVELS, key="scholar_confidence")

if search.strip():
    needle = search.strip().lower()
    scholar_frame = scholar_frame[
        scholar_frame["name"].str.lower().str.contains(needle, regex=False)
        | scholar_frame["alternative_names"].str.lower().str.contains(needle, regex=False)
    ]
scholar_frame = scholar_frame[scholar_frame["confidence_level"].isin(confidence_filter)]

if scholar_frame.empty:
    note("No scholars match the current search and filters.")
else:
    name_to_id = dict(zip(scholar_frame["name"], scholar_frame["node_id"]))
    selected_name = st.selectbox("Select a scholar", sorted(name_to_id.keys()))
    scholar_id = name_to_id[selected_name]
    scholar = nodes[nodes["node_id"] == scholar_id].iloc[0]

    st.markdown(f"## {scholar['name']}")
    st.markdown(
        badge(str(scholar["node_type"]), NODE_COLORS.get(str(scholar["node_type"]), "#7A7A7A"))
        + badge(str(scholar["confidence_level"]), {"High": "#2E7D32", "Medium": "#F9A825", "Low": "#C62828"}.get(str(scholar["confidence_level"]), "#7A7A7A")),
        unsafe_allow_html=True,
    )

    profile_col, evidence_col = st.columns([1.1, 1.3])
    with profile_col:
        st.write(f"**Alternative names:** {scholar['alternative_names'] or 'Not recorded'}")
        st.write(f"**Historical period:** {scholar['historical_period']}")
        st.write(f"**Associated institution:** {scholar['associated_institution'] or 'Not recorded'}")
        st.write(f"**Region:** {scholar['associated_region'] or 'Not recorded'}")
        st.subheader("Biographical summary")
        st.write(scholar["description"])
        st.caption("This summary is a source-based description, not an invented biography.")

        st.subheader("Subjects")
        subject_ids = edges.loc[
            (edges["source_node"] == scholar_id) & (edges["relationship_type"].isin(["studied", "associated_with"])),
            "target_node",
        ].tolist()
        subject_names = nodes.loc[nodes["node_id"].isin(subject_ids) & (nodes["node_type"] == "Subject"), "name"].tolist()
        st.write(", ".join(sorted(subject_names)) if subject_names else "No documented subject link in this reconstruction.")

        st.subheader("Texts")
        text_ids = edges.loc[
            (edges["source_node"] == scholar_id) & (edges["relationship_type"] == "wrote"),
            "target_node",
        ].tolist()
        text_names = nodes.loc[nodes["node_id"].isin(text_ids) & (nodes["node_type"] == "Text"), "name"].tolist()
        st.write(", ".join(sorted(text_names)) if text_names else "No text authorship recorded for this scholar in the dataset.")

    with evidence_col:
        st.subheader("Documented relationships")
        relationship_rows = []
        for _, edge in edges.iterrows():
            if edge["source_node"] != scholar_id and edge["target_node"] != scholar_id:
                continue
            other_id = edge["target_node"] if edge["source_node"] == scholar_id else edge["source_node"]
            other_name = nodes.loc[nodes["node_id"] == other_id, "name"]
            other_name = other_name.iloc[0] if not other_name.empty else other_id
            relationship_rows.append(
                {
                    "Direction": "To" if edge["source_node"] == scholar_id else "From",
                    "Relationship": edge["relationship_type"],
                    "Other entity": other_name,
                    "Confidence": edge["confidence_level"],
                    "Sources": edge["source_ids"],
                    "Evidence": edge["evidence_description"],
                }
            )
        if relationship_rows:
            st.dataframe(relationship_rows, width="stretch", hide_index=True)
        else:
            st.info("No relationships recorded.")

        st.subheader("Geographical connections")
        place_names = places.set_index("place_id")["place_name"].to_dict()
        travel_rows = []
        for _, edge in edges.iterrows():
            if edge["source_node"] == scholar_id and edge["relationship_type"] in {"travelled_to", "transmitted_knowledge_to"}:
                travel_rows.append(
                    {
                        "Place": place_names.get(edge["target_node"], edge["target_node"]),
                        "Relationship": edge["relationship_type"],
                        "Period": f"{edge['start_period']} - {edge['end_period']}",
                    }
                )
        if travel_rows:
            st.dataframe(travel_rows, width="stretch", hide_index=True)
        else:
            st.caption("No direct place-level travel record in this reconstruction.")

        st.subheader("References")
        for source_id in str(scholar["source_ids"]).split("|"):
            if source_id:
                st.markdown(source_markdown(source_id, sources))
