"""Graph-theoretic analyses used by the Network Analysis and path explorer pages."""

from __future__ import annotations

from typing import Any

import networkx as nx
import pandas as pd


def _safe_graph(graph: nx.DiGraph | nx.Graph) -> bool:
    return graph is not None and graph.number_of_nodes() > 0


def connected_components(graph: nx.DiGraph) -> list[list[str]]:
    """Return weakly connected components, largest first."""
    if not _safe_graph(graph):
        return []
    components = [sorted(component) for component in nx.weakly_connected_components(graph)]
    return sorted(components, key=len, reverse=True)


def community_assignments(graph: nx.DiGraph) -> dict[str, int]:
    """Greedy modularity communities on the undirected projection.

    Communities are computational groupings and are not asserted to be
    historically recognised schools.
    """
    if graph.number_of_nodes() == 0:
        return {}
    if graph.number_of_nodes() == 1:
        return {next(iter(graph.nodes())): 0}

    undirected = nx.Graph()
    undirected.add_nodes_from(graph.nodes(data=True))
    undirected.add_edges_from(graph.edges(data=True))
    try:
        partitions = nx.algorithms.community.greedy_modularity_communities(undirected)
    except (ValueError, nx.NetworkXError):
        return {node: 0 for node in graph.nodes()}
    return {node: index for index, community in enumerate(partitions) for node in community}


def degree_distribution(graph: nx.DiGraph) -> pd.DataFrame:
    """Total-degree distribution for plotting as a bar chart."""
    if not _safe_graph(graph):
        return pd.DataFrame(columns=["degree", "node_count"])
    counts: dict[int, int] = {}
    for _, degree in graph.degree():
        counts[degree] = counts.get(degree, 0) + 1
    return pd.DataFrame(
        [{"degree": degree, "node_count": counts[degree]} for degree in sorted(counts)]
    )


def compute_centralities(graph: nx.DiGraph) -> pd.DataFrame:
    """Compute degree, betweenness and closeness scores for all nodes.

    Closeness on a directed graph reflects incoming reachability in the current
    NetworkX implementation: it indicates how directly other nodes can reach
    a given node. Nodes with no reachable predecessors therefore receive zero;
    disconnected graphs are handled without dropping those nodes.
    """
    if not _safe_graph(graph):
        return pd.DataFrame(
            columns=[
                "node_id",
                "name",
                "node_type",
                "in_degree",
                "out_degree",
                "degree",
                "degree_centrality",
                "betweenness_centrality",
                "closeness_centrality",
                "community",
                "component",
            ]
        )

    degree = dict(graph.degree())
    in_degree = dict(graph.in_degree())
    out_degree = dict(graph.out_degree())
    degree_centrality = nx.degree_centrality(graph)
    betweenness = nx.betweenness_centrality(graph, normalized=True)
    closeness = nx.closeness_centrality(graph)
    communities = community_assignments(graph)

    component_lookup: dict[str, int] = {}
    for index, component in enumerate(connected_components(graph)):
        for node in component:
            component_lookup[node] = index

    rows = []
    for node_id, attrs in graph.nodes(data=True):
        rows.append(
            {
                "node_id": node_id,
                "name": attrs.get("name", node_id),
                "node_type": attrs.get("node_type", "Unknown"),
                "in_degree": in_degree.get(node_id, 0),
                "out_degree": out_degree.get(node_id, 0),
                "degree": degree.get(node_id, 0),
                "degree_centrality": round(float(degree_centrality.get(node_id, 0.0)), 4),
                "betweenness_centrality": round(float(betweenness.get(node_id, 0.0)), 4),
                "closeness_centrality": round(float(closeness.get(node_id, 0.0)), 4),
                "community": communities.get(node_id, 0),
                "component": component_lookup.get(node_id, 0),
            }
        )
    return pd.DataFrame(rows).sort_values("degree", ascending=False).reset_index(drop=True)


def shortest_path(graph: nx.DiGraph, source: str, target: str, ignore_direction: bool = False) -> dict[str, Any]:
    """Find a documented path between two nodes, with an optional undirected view."""
    if source not in graph or target not in graph:
        return {"status": "missing_node", "path": [], "length": None, "note": "Select two nodes that exist in the current graph."}
    if source == target:
        return {"status": "same_node", "path": [source], "length": 0, "note": "Source and target are identical."}

    try:
        path = nx.shortest_path(graph, source=source, target=target)
        return {
            "status": "directed",
            "path": path,
            "length": len(path) - 1,
            "note": "Path follows the direction of documented relationships.",
        }
    except nx.NetworkXNoPath:
        pass

    if ignore_direction:
        undirected = nx.Graph(graph)
        try:
            path = nx.shortest_path(undirected, source=source, target=target)
            return {
                "status": "undirected",
                "path": path,
                "length": len(path) - 1,
                "note": "No directed path exists; this path ignores edge direction and is for exploration only.",
            }
        except nx.NetworkXNoPath:
            return {
                "status": "no_path",
                "path": [],
                "length": None,
                "note": "No path exists even when edge direction is ignored; the nodes are disconnected in this view.",
            }

    return {
        "status": "no_directed_path",
        "path": [],
        "length": None,
        "note": "No directed path exists. Try the undirected exploration option.",
    }


def network_metrics(graph: nx.DiGraph) -> dict[str, Any]:
    """Return scalar metrics with interpretation-friendly keys."""
    components = connected_components(graph)
    return {
        "node_count": graph.number_of_nodes(),
        "edge_count": graph.number_of_edges(),
        "density": round(float(nx.density(graph)), 4) if _safe_graph(graph) else 0.0,
        "weak_components": len(components),
        "largest_component_nodes": len(components[0]) if components else 0,
        "isolated_nodes": sum(1 for node, degree in graph.degree() if degree == 0),
        "community_count": len(set(community_assignments(graph).values())),
        "average_degree": round(2 * graph.number_of_edges() / graph.number_of_nodes(), 3)
        if _safe_graph(graph)
        else 0.0,
    }
