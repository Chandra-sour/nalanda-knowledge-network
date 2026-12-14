"""Interactive graph and Plotly chart builders for the Streamlit dashboard."""

from __future__ import annotations

import json
from typing import Iterable

import networkx as nx
import pandas as pd
import plotly.graph_objects as go

from config import CONFIDENCE_COLORS, NODE_COLORS, RELATIONSHIP_COLORS
from src.network_analysis import compute_centralities

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(255,252,245,0.95)",
    plot_bgcolor="rgba(255,252,245,0.95)",
    font=dict(family="Georgia, serif", color="#2B2118"),
    margin=dict(l=20, r=20, t=50, b=40),
)


def _tooltip(node_id: str, attrs: dict) -> str:
    fields = [
        f"<b>{attrs.get('name', node_id)}</b>",
        f"Type: {attrs.get('node_type', 'Unknown')}",
        f"Period: {attrs.get('historical_period', 'Not stated')}",
        f"Confidence: {attrs.get('confidence_level', 'Not stated')}",
        f"Sources: {attrs.get('source_ids', 'None') or 'None'}",
        "",
        str(attrs.get("description", "")),
    ]
    return "<br>".join(fields)


def build_pyvis_html(
    graph: nx.DiGraph,
    height: int = 680,
    show_node_labels: bool = True,
    show_edge_labels: bool = False,
    highlight_nodes: Iterable[str] | None = None,
) -> str:
    """Generate a self-contained PyVis HTML document for components.html."""
    from pyvis.network import Network

    highlighted = set(highlight_nodes or [])
    network = Network(
        height=f"{height}px",
        width="100%",
        directed=True,
        notebook=True,
        bgcolor="#FFF9EC",
        font_color="#2B2118",
        cdn_resources="in_line",
    )

    degree = dict(graph.degree())
    for node_id, attrs in graph.nodes(data=True):
        node_type = str(attrs.get("node_type", "Unknown"))
        confidence = str(attrs.get("confidence_level", "Medium"))
        size = 9 + 4 * (degree.get(node_id, 0) ** 0.6)
        color = NODE_COLORS.get(node_type, "#7A7A7A")
        border = CONFIDENCE_COLORS.get(confidence, "#7A7A7A")
        network.add_node(
            node_id,
            label=str(attrs.get("name", node_id)) if show_node_labels else " ",
            title=_tooltip(node_id, attrs),
            color={"background": color, "border": border, "highlight": {"background": color, "border": "#111111"}},
            size=size,
            borderWidth=3 if node_id in highlighted else 2,
            shadow=True,
            shape="dot",
        )

    for source, target, attrs in graph.edges(data=True):
        relation = str(attrs.get("relationship_type", "associated_with"))
        confidence = str(attrs.get("confidence_level", "Medium"))
        title_parts = [
            f"<b>{relation.replace('_', ' ')}</b>",
            f"Evidence: {attrs.get('evidence_description', 'Not stated')}",
            f"Sources: {attrs.get('source_ids', 'None') or 'None'}",
            f"Confidence: {confidence}",
            f"Period: {attrs.get('start_period', '')} - {attrs.get('end_period', '')}",
        ]
        edge_options = dict(
            title="<br>".join(title_parts),
            color=RELATIONSHIP_COLORS.get(relation, "#7A7A7A"),
            arrows="to",
            width=1 + (2 if confidence == "High" else 0),
            dashes=confidence == "Low",
            opacity=0.85,
        )
        if show_edge_labels:
            edge_options["label"] = relation.replace("_", " ")
            edge_options["font"] = {"size": 9, "color": "#4A3B2C"}
        network.add_edge(source, target, **edge_options)

    options = {
        "physics": {
            "enabled": True,
            "stabilization": {"iterations": 120},
            "barnesHut": {"gravitationalConstant": -5500, "springLength": 130, "damping": 0.12},
        },
        "interaction": {"hover": True, "tooltipDelay": 120, "navigationButtons": True, "keyboard": True},
        "nodes": {"font": {"face": "Georgia", "size": 13}},
        "edges": {"smooth": {"type": "dynamic"}},
    }
    network.set_options(json.dumps(options))
    return network.generate_html(name="nalanda_network.html", local=True, notebook=True)


def centrality_figure(
    centrality: pd.DataFrame,
    metric: str,
    top_n: int = 15,
    title: str = "Centrality ranking",
) -> go.Figure:
    frame = centrality.sort_values(metric, ascending=False).head(top_n).iloc[::-1]
    colors = [NODE_COLORS.get(node_type, "#7A7A7A") for node_type in frame["node_type"]]
    fig = go.Figure(
        go.Bar(
            x=frame[metric],
            y=frame["name"],
            orientation="h",
            marker_color=colors,
            customdata=frame[["node_type", "degree", "node_id"]],
            hovertemplate="<b>%{y}</b><br>Type: %{customdata[0]}<br>Degree: %{customdata[1]}<br>Score: %{x:.4f}<extra></extra>",
        )
    )
    fig.update_layout(title=title, xaxis_title=metric.replace("_", " ").title(), yaxis_title="", height=520, **PLOT_LAYOUT)
    return fig


def degree_distribution_figure(distribution: pd.DataFrame) -> go.Figure:
    if distribution.empty:
        return go.Figure(layout=PLOT_LAYOUT)
    fig = go.Figure(
        go.Bar(
            x=distribution["degree"],
            y=distribution["node_count"],
            marker_color="#B4532A",
            hovertemplate="Degree %{x}<br>Nodes: %{y}<extra></extra>",
        )
    )
    fig.update_layout(
        title="Degree distribution of the reconstructed network",
        xaxis_title="Total degree",
        yaxis_title="Number of nodes",
        height=380,
        **PLOT_LAYOUT,
    )
    return fig


def component_figure(component_sizes: list[int]) -> go.Figure:
    if not component_sizes:
        return go.Figure(layout=PLOT_LAYOUT)
    fig = go.Figure(
        go.Bar(
            x=[f"Component {index + 1}" for index in range(len(component_sizes))],
            y=component_sizes,
            marker_color="#C8912B",
            hovertemplate="%{x}<br>Nodes: %{y}<extra></extra>",
        )
    )
    fig.update_layout(title="Weakly connected component sizes", xaxis_title="", yaxis_title="Nodes", height=360, **PLOT_LAYOUT)
    return fig


def community_figure(centrality: pd.DataFrame) -> go.Figure:
    if centrality.empty:
        return go.Figure(layout=PLOT_LAYOUT)
    counts = centrality.groupby("community").size().reset_index(name="node_count")
    fig = go.Figure(
        go.Bar(
            x=[f"Community {value}" for value in counts["community"]],
            y=counts["node_count"],
            marker_color="#2F7A6A",
            hovertemplate="%{x}<br>Nodes: %{y}<extra></extra>",
        )
    )
    fig.update_layout(
        title="Computational communities (analytical groupings only)",
        xaxis_title="",
        yaxis_title="Nodes",
        height=360,
        **PLOT_LAYOUT,
    )
    return fig


def node_type_figure(nodes: pd.DataFrame) -> go.Figure:
    if nodes.empty:
        return go.Figure(layout=PLOT_LAYOUT)
    counts = nodes["node_type"].value_counts().reset_index()
    counts.columns = ["node_type", "count"]
    fig = go.Figure(
        go.Pie(
            labels=counts["node_type"],
            values=counts["count"],
            marker_colors=[NODE_COLORS.get(value, "#7A7A7A") for value in counts["node_type"]],
            hole=0.45,
            hovertemplate="%{label}: %{value} nodes<extra></extra>",
        )
    )
    fig.update_layout(title="Entities by category", height=380, **PLOT_LAYOUT)
    return fig


def centrality_table(centrality: pd.DataFrame) -> pd.DataFrame:
    """Return a compact table suitable for st.dataframe with all scores visible."""
    if centrality.empty:
        return centrality
    return centrality[
        [
            "name",
            "node_type",
            "degree",
            "degree_centrality",
            "betweenness_centrality",
            "closeness_centrality",
            "community",
            "component",
        ]
    ].rename(
        columns={
            "name": "Entity",
            "node_type": "Type",
            "degree": "Degree",
            "degree_centrality": "Degree centrality",
            "betweenness_centrality": "Betweenness",
            "closeness_centrality": "Closeness",
            "community": "Community",
            "component": "Component",
        }
    )


def full_centrality(graph: nx.DiGraph) -> pd.DataFrame:
    return compute_centralities(graph)
