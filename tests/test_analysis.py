"""Tests for centrality, components and path analysis."""

import networkx as nx

from src.graph_builder import build_graph
from src.network_analysis import (
    community_assignments,
    compute_centralities,
    connected_components,
    degree_distribution,
    network_metrics,
    shortest_path,
)
from src.visualization import centrality_table


def fixture_graph():
    graph = nx.DiGraph()
    graph.add_edge("A", "B", relationship_type="teacher_of", confidence_level="High", source_ids="S01")
    graph.add_edge("B", "C", relationship_type="teacher_of", confidence_level="High", source_ids="S01")
    graph.add_node("D", name="Isolated", node_type="Place")
    for node in graph.nodes():
        graph.nodes[node].setdefault("name", node)
        graph.nodes[node].setdefault("node_type", "Scholar")
    return graph


def test_centralities_on_known_graph():
    graph = fixture_graph()
    result = compute_centralities(graph).set_index("node_id")
    assert result.loc["B", "degree"] == 2
    assert result.loc["B", "betweenness_centrality"] > 0
    assert result.loc["D", "degree"] == 0

    connected_view = compute_centralities(graph.subgraph(["A", "B", "C"])).set_index("node_id")
    assert connected_view.loc["C", "closeness_centrality"] > 0
    assert len(result) == 4


def test_density_and_components_on_known_graph():
    graph = fixture_graph()
    metrics = network_metrics(graph)
    assert metrics["node_count"] == 4
    assert metrics["edge_count"] == 2
    assert round(metrics["density"], 4) == 0.1667
    assert metrics["weak_components"] == 2
    assert metrics["largest_component_nodes"] == 3
    assert [len(component) for component in connected_components(graph)] == [3, 1]


def test_degree_distribution_on_known_graph():
    distribution = degree_distribution(fixture_graph()).set_index("degree")["node_count"]
    assert distribution.loc[0] == 1
    assert distribution.loc[1] == 2
    assert distribution.loc[2] == 1


def test_shortest_path_directed_and_undirected():
    graph = fixture_graph()
    directed = shortest_path(graph, "A", "C")
    assert directed["status"] == "directed"
    assert directed["path"] == ["A", "B", "C"]

    blocked = shortest_path(graph, "C", "A")
    assert blocked["status"] == "no_directed_path"

    undirected = shortest_path(graph, "C", "A", ignore_direction=True)
    assert undirected["status"] == "undirected"
    assert undirected["path"] == ["C", "B", "A"]


def test_disconnected_graph_returns_no_path():
    graph = fixture_graph()
    result = shortest_path(graph, "A", "D", ignore_direction=True)
    assert result["status"] == "no_path"


def test_empty_graph_analysis_does_not_crash():
    graph = nx.DiGraph()
    assert compute_centralities(graph).empty
    assert degree_distribution(graph).empty
    assert connected_components(graph) == []
    assert community_assignments(graph) == {}
    assert network_metrics(graph)["node_count"] == 0
    assert centrality_table(compute_centralities(graph)).empty


def test_real_graph_centrality_contains_core_nodes(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    result = compute_centralities(graph).set_index("node_id")
    assert "INST_NALANDA" in result.index
    assert "SCH_XUANZANG" in result.index
    assert result.loc["INST_NALANDA", "degree"] > 0


def test_community_assignments_cover_all_nodes(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    communities = community_assignments(graph)
    assert set(communities) == set(graph.nodes())
