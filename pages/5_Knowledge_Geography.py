"""Page 5: interactive map of verified places and documented connections."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
from streamlit_folium import st_folium

from src.app_state import get_data, get_graph
from src.geographic_analysis import build_folium_map, place_summary
from src.ui import configure_page, note, source_markdown

configure_page(
    "Knowledge Geography",
    "Geographical association and documented transmission are shown separately",
)

state = get_data()
graph = get_graph(state)
places = state["places"]
nodes = state["nodes"]
edges = state["edges"]
sources = state["sources"]

show_travel = st.checkbox("Show documented travel and knowledge-transmission connections", value=True)
show_associations = st.checkbox("Show geographical and institutional associations", value=True)

st.caption(
    "Solid ochre and teal lines are derived from explicit primary-account relationships. "
    "Dashed grey lines represent geographical or institutional association. No unattested travel route is drawn."
)

fmap = build_folium_map(
    places,
    nodes,
    edges,
    graph,
    show_travel=show_travel,
    show_associations=show_associations,
)
st_folium(fmap, width=1000, height=620, returned_objects=[])

note(
    "Map lines are schematic connections between documented places, not precise historical itineraries. "
    "Coordinates are modern reference points; their basis is shown in the table and in each map popup."
)

st.subheader("Verified places")
summary = place_summary(places, nodes, graph)
st.dataframe(
    summary[["place", "country", "latitude", "longitude", "category", "connections", "coordinate_basis"]].rename(
        columns={
            "place": "Place",
            "country": "Country",
            "latitude": "Latitude",
            "longitude": "Longitude",
            "category": "Category",
            "connections": "Graph connections",
            "coordinate_basis": "Coordinate basis",
        }
    ),
    width="stretch",
    hide_index=True,
)

st.subheader("Geographic evidence notes")
for place_id in ["PLC_NALANDA", "PLC_VIKRAMASHILA", "PLC_PALEMBANG", "PLC_ODANTAPURI"]:
    row = places[places["place_id"] == place_id]
    if row.empty:
        continue
    row = row.iloc[0]
    st.markdown(f"**{row['place_name']}** - {row['historical_description']}")
    st.markdown(source_markdown(row["source_ids"], sources))
