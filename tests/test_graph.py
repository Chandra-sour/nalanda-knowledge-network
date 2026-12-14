"""Tests for graph construction and filtering."""

import networkx as nx
import pandas as pd

from src.graph_builder import build_graph, filter_graph, get_neighbourhood, graph_summary
from src.network_analysis import connected_components


def test_build_graph_counts_match_inputs(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    assert graph.number_of_nodes() == len(cleaned.nodes)
    assert graph.number_of_edges() == len(cleaned.edges)
    assert nx.is_directed(graph)


def test_graph_attributes_are_preserved(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    attrs = graph.nodes["SCH_XUANZANG"]
    assert attrs["node_type"] == "Scholar"
    assert "S03" in attrs["source_ids"]
    edge_attrs = graph.edges["SCH_SILABHADRA", "SCH_XUANZANG"]
    assert edge_attrs["relationship_type"] == "teacher_of"
    assert edge_attrs["confidence_level"] == "High"


def test_filter_by_node_type(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    filtered = filter_graph(graph, node_types=["Scholar"])
    assert filtered.number_of_nodes() > 0
    assert all(attrs["node_type"] == "Scholar" for _, attrs in filtered.nodes(data=True))


def test_filter_by_relationship_type(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    filtered = filter_graph(graph, relationship_types=["wrote"])
    assert filtered.number_of_edges() > 0
    assert all(attrs["relationship_type"] == "wrote" for _, _, attrs in filtered.edges(data=True))


def test_filter_by_query(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    filtered = filter_graph(graph, query="Xuanzang")
    assert "SCH_XUANZANG" in filtered.nodes
    assert "SCH_YIJING" not in filtered.nodes


def test_neighbourhood_includes_predecessors_and_successors(cleaned):
    graph = build_graph(cleaned.nodes, cleaned.edges)
    neighbourhood = get_neighbourhood(graph, "SCH_XUANZANG", radius=1)
    assert "SCH_XUANZANG" in neighbourhood
    assert "SCH_SILABHADRA" in neighbourhood
    assert "INST_NALANDA" in neighbourhood


def test_missing_endpoint_is_skipped_and_reported(cleaned):
    edges = cleaned.edges.copy()
    edges.loc[edges.index[0], "target_node"] = "UNKNOWN_NODE"
    graph = build_graph(cleaned.nodes, edges)
    assert graph.number_of_edges() == len(cleaned.edges) - 1
    assert len(graph.graph["skipped_edges"]) == 1


def test_empty_graph_summary():
    graph = nx.DiGraph()
    summary = graph_summary(graph)
    assert summary["nodes"] == 0
    assert summary["edges"] == 0
    assert summary["density"] == 0
    assert connected_components(graph) == []


def test_disconnected_graph_components():
    nodes = pd.DataFrame(columns=["node_id"])
    edges = pd.DataFrame(columns=["edge_id"])
    graph = nx.DiGraph()
    graph.add_edge("A", "B")
    graph.add_node("C")
    assert len(connected_components(graph)) == 2
    assert len(nodes) == 0 and len(edges) == 0
