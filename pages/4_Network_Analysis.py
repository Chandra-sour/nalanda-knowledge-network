"""Page 4: centrality, components, communities and knowledge-transmission paths."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from src.app_state import get_data, get_graph
from src.network_analysis import (
    compute_centralities,
    connected_components,
    degree_distribution,
    network_metrics,
    shortest_path,
)
from src.ui import card, configure_page, note
from src.visualization import (
    centrality_figure,
    centrality_table,
    community_figure,
    component_figure,
    degree_distribution_figure,
)

configure_page(
    "Network Analysis",
    "Computational measures applied to the reconstructed graph",
)

state = get_data()
graph = get_graph(state)
metrics = network_metrics(graph)
centrality = compute_centralities(graph)

st.subheader("Network summary")
metric_cols = st.columns(5)
with metric_cols[0]:
    card("Nodes", metrics["node_count"])
with metric_cols[1]:
    card("Edges", metrics["edge_count"])
with metric_cols[2]:
    card("Density", metrics["density"], "observed / possible directed ties")
with metric_cols[3]:
    card("Components", metrics["weak_components"], "weakly connected")
with metric_cols[4]:
    card("Largest component", metrics["largest_component_nodes"], "entities")

note(
    "Density is low because this is a deliberately curated historical dataset: absence of an edge usually reflects "
    "missing or unverified evidence, not the absence of a historical relationship."
)

st.subheader("Centrality rankings")
metric_choice = st.selectbox(
    "Measure",
    [
        "degree_centrality",
        "betweenness_centrality",
        "closeness_centrality",
    ],
    format_func=lambda value: value.replace("_", " ").title(),
)
explanations = {
    "degree_centrality": "Degree centrality highlights entities with many direct source-linked ties. It is a measure of connectivity in this reconstruction, not a definitive historical ranking of importance.",
    "betweenness_centrality": "Betweenness centrality highlights entities that lie on many shortest paths and therefore connect otherwise separate parts of the reconstructed network.",
    "closeness_centrality": "Closeness centrality reflects how directly other entities can reach a node along directed edges. Nodes in disconnected areas correctly receive lower scores.",
}
st.caption(explanations[metric_choice])
st.plotly_chart(
    centrality_figure(centrality, metric_choice, top_n=16, title=f"Top 16 entities by {metric_choice.replace('_', ' ')}"),
    width="stretch",
)

with st.expander("View all centrality scores"):
    st.dataframe(centrality_table(centrality), width="stretch", hide_index=True)

st.subheader("Degree distribution")
st.plotly_chart(degree_distribution_figure(degree_distribution(graph)), width="stretch")

components = connected_components(graph)
st.subheader("Connected components")
st.plotly_chart(component_figure([len(component) for component in components]), width="stretch")
component_frame = []
for index, component in enumerate(components):
    component_frame.append(
        {
            "Component": index + 1,
            "Size": len(component),
            "Example entities": ", ".join(
                str(graph.nodes[node].get("name", node)) for node in component[:6]
            ),
        }
    )
st.dataframe(component_frame, width="stretch", hide_index=True)

st.subheader("Community detection")
st.caption(
    "Communities are produced by greedy modularity on the undirected projection of the graph. "
    "They are analytical groupings computed from the dataset and are not necessarily historically recognised schools."
)
st.plotly_chart(community_figure(centrality), width="stretch")

st.subheader("Knowledge transmission paths")
node_options = sorted(centrality["node_id"].tolist())
name_by_id = {
    str(row["node_id"]): str(row["name"]) for _, row in centrality.iterrows()
}
col1, col2 = st.columns(2)
with col1:
    source_id = st.selectbox("From", node_options, format_func=lambda value: name_by_id.get(value, value), index=0)
with col2:
    default_target = node_options[-1] if len(node_options) > 1 else node_options[0]
    target_id = st.selectbox("To", node_options, format_func=lambda value: name_by_id.get(value, value), index=node_options.index(default_target))
ignore_direction = st.checkbox("Allow undirected exploration if no directed path exists", value=False)

if st.button("Find path", width="stretch"):
    result = shortest_path(graph, source_id, target_id, ignore_direction=ignore_direction)
    if result["status"] in {"no_path", "no_directed_path", "missing_node"}:
        note(result["note"], warning=True)
    else:
        st.success(f"{len(result['path']) - 1} relationship(s): " + " -> ".join(name_by_id.get(node, node) for node in result["path"]))
        st.caption(result["note"])
        path_rows = []
        for a, b in zip(result["path"], result["path"][1:]):
            if graph.has_edge(a, b):
                attrs = graph.edges[a, b]
            elif graph.has_edge(b, a):
                attrs = graph.edges[b, a]
            else:
                continue
            path_rows.append(
                {
                    "From": name_by_id.get(a, a),
                    "To": name_by_id.get(b, b),
                    "Relationship": attrs.get("relationship_type", ""),
                    "Confidence": attrs.get("confidence_level", ""),
                    "Sources": attrs.get("source_ids", ""),
                }
            )
        st.dataframe(path_rows, width="stretch", hide_index=True)
