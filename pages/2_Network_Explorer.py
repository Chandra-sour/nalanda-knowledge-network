"""Page 2: the main interactive source-linked network explorer."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from config import (
    CONFIDENCE_COLORS,
    CONFIDENCE_LEVELS,
    NODE_COLORS,
    NODE_TYPES,
    PERIOD_BANDS,
    RELATIONSHIP_COLORS,
    RELATIONSHIP_TYPES,
)
from src.app_state import get_data, get_graph
from src.graph_builder import filter_graph, get_neighbourhood
from src.ui import badge, configure_page, note, source_markdown
from src.visualization import build_pyvis_html

configure_page(
    "Network Explorer",
    "Search, filter and inspect the documented relationships",
)

state = get_data()
full_graph = get_graph(state)
sources = state["sources"]
nodes = state["nodes"]

reset_keys = [
    "explorer_query",
    "explorer_types",
    "explorer_relations",
    "explorer_periods",
    "explorer_confidence",
    "explorer_mode",
    "explorer_node",
    "explorer_edge",
]
if st.button("Reset graph", width="stretch"):
    for key in reset_keys:
        st.session_state.pop(key, None)
    st.rerun()

control1, control2, control3, control4 = st.columns([1.4, 1.2, 1.2, 1.0])
with control1:
    query = st.text_input("Search scholars, subjects, texts or places", key="explorer_query")
with control2:
    node_types = st.multiselect("Node type", NODE_TYPES, default=NODE_TYPES, key="explorer_types")
with control3:
    relation_types = st.multiselect("Relationship type", RELATIONSHIP_TYPES, default=RELATIONSHIP_TYPES, key="explorer_relations")
with control4:
    periods = st.multiselect(
        "Period band",
        [label for label, _, _ in PERIOD_BANDS] + ["Date not stated"],
        default=[label for label, _, _ in PERIOD_BANDS] + ["Date not stated"],
        key="explorer_periods",
    )

confidence = st.multiselect("Confidence level", CONFIDENCE_LEVELS, default=CONFIDENCE_LEVELS, key="explorer_confidence")
show_labels = st.checkbox("Show node labels", value=True)
show_edge_labels = st.checkbox("Show edge labels", value=False)

filtered = filter_graph(
    full_graph,
    node_types=node_types,
    relationship_types=relation_types,
    periods=periods,
    confidences=confidence,
    query=query,
)

st.caption(f"Current view: {filtered.number_of_nodes()} entities and {filtered.number_of_edges()} relationships.")

if filtered.number_of_nodes() == 0:
    note("No entities match the current filters. Try widening the search or resetting the graph.", warning=True)
else:
    node_options = sorted(
        filtered.nodes(),
        key=lambda node_id: str(filtered.nodes[node_id].get("name", node_id)).lower(),
    )
    label_to_id = {f"{filtered.nodes[node_id].get('name', node_id)} ({node_id})": node_id for node_id in node_options}

    graph_column, detail_column = st.columns([2.2, 1.0], gap="large")
    with graph_column:
        mode = st.radio("Graph view", ["Full filtered graph", "Selected neighbourhood"], horizontal=True, key="explorer_mode")
        selected_node = st.selectbox(
            "Inspect an entity",
            ["None"] + list(label_to_id.keys()),
            key="explorer_node",
        )
        selected_id = label_to_id.get(selected_node) if selected_node != "None" else None

        render_graph = filtered
        if mode == "Selected neighbourhood" and selected_id:
            render_graph = get_neighbourhood(filtered, selected_id, radius=1)

        html = build_pyvis_html(
            render_graph,
            height=680,
            show_node_labels=show_labels,
            show_edge_labels=show_edge_labels,
            highlight_nodes=[selected_id] if selected_id else [],
        )
        st.iframe(html, width="stretch", height=680)
        st.caption("Drag nodes, scroll to zoom, hover for source-linked evidence. Edges are directed by relationship semantics.")

    with detail_column:
        st.subheader("Entity evidence")
        if not selected_id:
            st.info("Select an entity to view its description, confidence and sources.")
        else:
            attrs = filtered.nodes[selected_id]
            st.markdown(f"### {attrs.get('name', selected_id)}")
            st.markdown(
                badge(str(attrs.get("node_type", "Unknown")), NODE_COLORS.get(str(attrs.get("node_type")), "#7A7A7A"))
                + badge(str(attrs.get("confidence_level", "Unknown")), CONFIDENCE_COLORS.get(str(attrs.get("confidence_level")), "#7A7A7A")),
                unsafe_allow_html=True,
            )
            st.write(f"**Period:** {attrs.get('historical_period', 'Not stated')}")
            st.write(f"**Region:** {attrs.get('associated_region', 'Not stated')}")
            st.write(attrs.get("description", ""))
            st.markdown("**Sources**")
            st.markdown(source_markdown(attrs.get("source_ids", ""), sources))

            incident = []
            for source, target, edge_attrs in filtered.edges(data=True):
                if source == selected_id or target == selected_id:
                    direction = "outgoing" if source == selected_id else "incoming"
                    other = target if source == selected_id else source
                    incident.append(
                        {
                            "Direction": direction,
                            "Relationship": edge_attrs.get("relationship_type", ""),
                            "Other entity": filtered.nodes[other].get("name", other),
                            "Confidence": edge_attrs.get("confidence_level", ""),
                            "Sources": edge_attrs.get("source_ids", ""),
                        }
                    )
            if incident:
                st.markdown("**Documented relationships**")
                st.dataframe(incident, width="stretch", hide_index=True)

        st.subheader("Relationship evidence")
        edge_options = [
            f"{edge_attrs.get('edge_id', f'{source}->{target}')}: {attrs.get('name', source)} -> {filtered.nodes[target].get('name', target)} ({edge_attrs.get('relationship_type', '')})"
            for source, target, edge_attrs in filtered.edges(data=True)
            for attrs in [filtered.nodes[source]]
        ]
        selected_edge = st.selectbox("Inspect a relationship", ["None"] + edge_options, key="explorer_edge")
        if selected_edge != "None":
            edge_id = selected_edge.split(":", 1)[0]
            for source, target, edge_attrs in filtered.edges(data=True):
                if str(edge_attrs.get("edge_id")) == edge_id:
                    st.markdown(f"**{edge_attrs.get('relationship_type', '').replace('_', ' ')}**")
                    st.write(edge_attrs.get("evidence_description", ""))
                    st.caption(f"Evidence type: {edge_attrs.get('evidence_type', 'Not stated')} | Period: {edge_attrs.get('start_period', '')} - {edge_attrs.get('end_period', '')}")
                    st.markdown(source_markdown(edge_attrs.get("source_ids", ""), sources))
                    if edge_attrs.get("notes"):
                        st.caption(edge_attrs["notes"])
                    break

st.subheader("Legend")
legend_cols = st.columns(3)
with legend_cols[0]:
    st.markdown("**Node categories**")
    for node_type, color in NODE_COLORS.items():
        st.markdown(badge(node_type, color), unsafe_allow_html=True)
with legend_cols[1]:
    st.markdown("**Confidence border colour**")
    for level, color in CONFIDENCE_COLORS.items():
        st.markdown(badge(level, color), unsafe_allow_html=True)
with legend_cols[2]:
    st.markdown("**Selected edge meanings**")
    for relation in ["teacher_of", "studied_at", "wrote", "travelled_to", "transmitted_knowledge_to", "associated_with"]:
        st.markdown(badge(relation, RELATIONSHIP_COLORS.get(relation, "#7A7A7A")), unsafe_allow_html=True)

note(
    "Node size reflects total degree in the current view. Dashed edges indicate low confidence. "
    "Edge labels are hidden by default to keep the graph readable; enable them for a smaller filtered view."
)
