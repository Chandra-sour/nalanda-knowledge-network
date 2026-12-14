"""Geographic enrichment and Folium map construction without paid map APIs."""

from __future__ import annotations

from typing import Any

import folium
import networkx as nx
import pandas as pd
from branca.element import MacroElement, Template

from config import NODE_COLORS


def place_lookup(places: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Return place coordinates keyed by place_id."""
    lookup: dict[str, dict[str, Any]] = {}
    for _, row in places.iterrows():
        lookup[str(row["place_id"])] = {
            "name": str(row["place_name"]),
            "lat": float(row["latitude"]),
            "lon": float(row["longitude"]),
            "country": str(row.get("country", "")),
            "description": str(row.get("historical_description", "")),
            "coordinate_basis": str(row.get("coordinate_basis", "")),
        }
    return lookup


def _edge_origin_place(source: str, target: str, relation: str, place_ids: set[str]) -> str | None:
    """Choose a documented place of departure for a travel/transmission edge.

    The result is a schematic connection between places named in the same
    primary account, not a reconstructed route.
    """
    if source in place_ids:
        return source
    if relation == "travelled_to":
        origins = {
            "SCH_XUANZANG": "PLC_CHANGAN",
            "SCH_YIJING": "PLC_GUANGZHOU",
            "SCH_ATISHA": "PLC_KATHMANDU",
        }
        origin = origins.get(source)
        return None if origin == target else origin
    if relation == "transmitted_knowledge_to":
        origins = {
            ("SCH_XUANZANG", "PLC_CHANGAN"): "PLC_NALANDA",
            ("SCH_YIJING", "PLC_PALEMBANG"): "PLC_NALANDA",
            ("SCH_YIJING", "PLC_CHANGAN"): "PLC_PALEMBANG",
            ("TXT_YIJING_RECORD", "PLC_PALEMBANG"): "PLC_NALANDA",
        }
        return origins.get((source, target))
    return None


def place_summary(places: pd.DataFrame, nodes: pd.DataFrame, graph: nx.DiGraph) -> pd.DataFrame:
    """Build the table shown beside the map."""
    node_map = nodes.set_index("node_id").to_dict("index")
    rows = []
    for _, row in places.iterrows():
        place_id = str(row["place_id"])
        attrs = node_map.get(place_id, {})
        rows.append(
            {
                "place_id": place_id,
                "place": row["place_name"],
                "country": row.get("country", ""),
                "latitude": row["latitude"],
                "longitude": row["longitude"],
                "category": attrs.get("node_type", "Place"),
                "connections": graph.degree(place_id) if graph.has_node(place_id) else 0,
                "coordinate_basis": row.get("coordinate_basis", ""),
                "description": row.get("historical_description", ""),
            }
        )
    return pd.DataFrame(rows)


def build_folium_map(
    places: pd.DataFrame,
    nodes: pd.DataFrame,
    edges: pd.DataFrame,
    graph: nx.DiGraph,
    show_travel: bool = True,
    show_associations: bool = True,
) -> folium.Map:
    """Create an interactive map distinguishing association from travel evidence."""
    coordinates = place_lookup(places)
    place_ids = set(coordinates)
    fmap = folium.Map(location=[21.0, 96.0], zoom_start=3, tiles="openstreetmap", control_scale=True)

    degree = dict(graph.degree())
    for place_id, info in coordinates.items():
        node_attrs = graph.nodes[place_id] if graph.has_node(place_id) else {}
        node_type = str(node_attrs.get("node_type", "Place"))
        radius = 6 + min(10, 2 * degree.get(place_id, 0))
        popup_html = (
            f"<b>{info['name']}</b><br>{info['country']}<br>"
            f"{info['description']}<br><br><i>Coordinate basis:</i> {info['coordinate_basis']}"
        )
        folium.CircleMarker(
            location=[info["lat"], info["lon"]],
            radius=radius,
            color=NODE_COLORS.get(node_type, "#3B6EA5"),
            fill=True,
            fill_opacity=0.75,
            tooltip=f"{info['name']} ({node_type})",
            popup=folium.Popup(popup_html, max_width=320),
        ).add_to(fmap)

    if show_associations:
        for _, edge in edges.iterrows():
            if str(edge["relationship_type"]) != "associated_with":
                continue
            source, target = str(edge["source_node"]), str(edge["target_node"])
            if source in place_ids and target in place_ids and source != target:
                a, b = coordinates[source], coordinates[target]
                folium.PolyLine(
                    locations=[[a["lat"], a["lon"]], [b["lat"], b["lon"]]],
                    color="#8A8A8A",
                    weight=1,
                    dash_array="3,6",
                    opacity=0.7,
                    tooltip=f"Geographical association: {a['name']} - {b['name']}",
                ).add_to(fmap)

    if show_travel:
        for _, edge in edges.iterrows():
            relation = str(edge["relationship_type"])
            if relation not in {"travelled_to", "transmitted_knowledge_to"}:
                continue
            source, target = str(edge["source_node"]), str(edge["target_node"])
            origin = _edge_origin_place(source, target, relation, place_ids)
            if not origin or target not in coordinates or origin not in coordinates or origin == target:
                continue
            a, b = coordinates[origin], coordinates[target]
            color = "#1B7F78" if relation == "transmitted_knowledge_to" else "#B4532A"
            folium.PolyLine(
                locations=[[a["lat"], a["lon"]], [b["lat"], b["lon"]]],
                color=color,
                weight=2,
                opacity=0.8,
                tooltip=(
                    f"{relation.replace('_', ' ')}: {a['name']} - {b['name']}<br>"
                    f"Evidence: {edge.get('evidence_description', '')}<br>"
                    "Schematic connection, not an exact route."
                ),
            ).add_to(fmap)

    legend_html = """
    <div style="position: fixed; bottom: 24px; left: 24px; z-index:9999;
                background: rgba(255,252,245,0.96); border: 1px solid #C9B896;
                border-radius: 8px; padding: 10px 14px; font-family: Georgia, serif;
                font-size: 12px; color: #2B2118; box-shadow: 0 2px 8px rgba(0,0,0,0.15);">
      <b>Legend</b><br>
      Solid ochre line: documented travel connection<br>
      Solid teal line: knowledge transmission<br>
      Dashed grey line: geographical/institutional association<br>
      Marker size: number of graph connections
    </div>
    """
    legend = MacroElement()
    legend._template = Template(legend_html)
    fmap.get_root().add_child(legend)
    return fmap
