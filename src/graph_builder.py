"""Construction and filtering of the directed NetworkX knowledge graph."""

from __future__ import annotations

from typing import Iterable

import networkx as nx
import pandas as pd


def _value(row: pd.Series, column: str, default: str = "") -> str:
    if column not in row or pd.isna(row[column]):
        return default
    value = row[column]
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def build_graph(nodes: pd.DataFrame, edges: pd.DataFrame) -> nx.DiGraph:
    """Build a directed graph from cleaned node and edge tables.

    Edges whose endpoints are absent are skipped and recorded on the graph so
    that callers can surface the problem instead of silently losing evidence.
    """
    graph = nx.DiGraph()
    graph.graph["title"] = "Nalanda Historical Knowledge Network"

    for _, row in nodes.iterrows():
        node_id = _value(row, "node_id")
        if not node_id:
            continue
        graph.add_node(
            node_id,
            label=_value(row, "name", node_id),
            name=_value(row, "name", node_id),
            alternative_names=_value(row, "alternative_names"),
            node_type=_value(row, "node_type", "Unknown"),
            historical_period=_value(row, "historical_period"),
            birth_year=_value(row, "birth_year_num") if "birth_year_num" in row else _value(row, "birth_year"),
            death_year=_value(row, "death_year_num") if "death_year_num" in row else _value(row, "death_year"),
            description=_value(row, "description"),
            associated_institution=_value(row, "associated_institution"),
            associated_region=_value(row, "associated_region"),
            source_ids=_value(row, "source_ids"),
            confidence_level=_value(row, "confidence_level"),
            period_band=_value(row, "period_band", "Date not stated"),
        )

    skipped_edges: list[str] = []
    for _, row in edges.iterrows():
        edge_id = _value(row, "edge_id")
        source = _value(row, "source_node")
        target = _value(row, "target_node")
        if source not in graph or target not in graph:
            skipped_edges.append(edge_id)
            continue
        graph.add_edge(
            source,
            target,
            edge_id=edge_id,
            relationship_type=_value(row, "relationship_type", "associated_with"),
            start_period=_value(row, "start_period"),
            end_period=_value(row, "end_period"),
            evidence_description=_value(row, "evidence_description"),
            source_ids=_value(row, "source_ids"),
            evidence_type=_value(row, "evidence_type"),
            confidence_level=_value(row, "confidence_level"),
            notes=_value(row, "notes"),
        )

    graph.graph["skipped_edges"] = skipped_edges
    return graph


def filter_graph(
    graph: nx.DiGraph,
    node_types: Iterable[str] | None = None,
    relationship_types: Iterable[str] | None = None,
    periods: Iterable[str] | None = None,
    confidences: Iterable[str] | None = None,
    query: str = "",
) -> nx.DiGraph:
    """Return a filtered copy of the graph using user-facing explorer controls."""
    type_set = set(node_types or [])
    relation_set = set(relationship_types or [])
    period_set = set(periods or [])
    confidence_set = set(confidences or [])
    needle = (query or "").strip().lower()

    keep_nodes: set[str] = set()
    for node_id, attrs in graph.nodes(data=True):
        if type_set and attrs.get("node_type") not in type_set:
            continue
        if period_set and attrs.get("period_band") not in period_set:
            continue
        if confidence_set and attrs.get("confidence_level") not in confidence_set:
            continue
        if needle:
            searchable = " ".join(
                [
                    str(node_id),
                    str(attrs.get("name", "")),
                    str(attrs.get("alternative_names", "")),
                    str(attrs.get("description", "")),
                ]
            ).lower()
            if needle not in searchable:
                continue
        keep_nodes.add(node_id)

    subgraph = graph.subgraph(keep_nodes).copy()
    if relation_set or confidence_set:
        removable = [
            (source, target)
            for source, target, attrs in subgraph.edges(data=True)
            if (relation_set and attrs.get("relationship_type") not in relation_set)
            or (confidence_set and attrs.get("confidence_level") not in confidence_set)
        ]
        subgraph.remove_edges_from(removable)
    subgraph.graph["skipped_edges"] = graph.graph.get("skipped_edges", [])
    return subgraph


def get_neighbourhood(graph: nx.DiGraph, node_id: str, radius: int = 1) -> nx.DiGraph:
    """Return the induced neighbourhood around a node, following either direction."""
    if node_id not in graph:
        return nx.DiGraph()
    centre = {node_id}
    frontier = {node_id}
    for _ in range(max(1, radius)):
        next_frontier: set[str] = set()
        for candidate in frontier:
            next_frontier.update(graph.successors(candidate))
            next_frontier.update(graph.predecessors(candidate))
        frontier = next_frontier - centre
        centre.update(frontier)
    neighbourhood = graph.subgraph(centre).copy()
    neighbourhood.graph["skipped_edges"] = graph.graph.get("skipped_edges", [])
    return neighbourhood


def graph_summary(graph: nx.DiGraph) -> dict[str, object]:
    """Return compact descriptive counts for the dashboard."""
    node_types: dict[str, int] = {}
    relationship_types: dict[str, int] = {}
    for _, attrs in graph.nodes(data=True):
        key = str(attrs.get("node_type", "Unknown"))
        node_types[key] = node_types.get(key, 0) + 1
    for _, _, attrs in graph.edges(data=True):
        key = str(attrs.get("relationship_type", "unknown"))
        relationship_types[key] = relationship_types.get(key, 0) + 1
    return {
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "node_types": dict(sorted(node_types.items())),
        "relationship_types": dict(sorted(relationship_types.items())),
        "density": nx.density(graph),
        "weak_components": nx.number_weakly_connected_components(graph),
        "skipped_edges": len(graph.graph.get("skipped_edges", [])),
    }
