"""Page 6: browsing the reconstructed network by historical period."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.graph_objects as go
import streamlit as st

from config import NODE_COLORS, PERIOD_BANDS
from src.app_state import get_data
from src.ui import configure_page, note, source_markdown

configure_page(
    "Historical Timeline",
    "Approximate dates are labelled; uncertain attributions remain visible",
)

state = get_data()
nodes = state["nodes"]
edges = state["edges"]
sources = state["sources"]

bands = [label for label, _, _ in PERIOD_BANDS] + ["Date not stated"]
selected_band = st.selectbox("Period band", bands, index=1)

note(
    "Many dates in the historical record are approximate. Year values are used only for rough placement on this page "
    "and are explicitly labelled in the dataset as approximate in the node descriptions."
)

band_nodes = nodes[nodes["period_band"] == selected_band].copy()
band_edges = edges[
    edges["start_period"].str.contains(r"\d{3,4}", regex=True, na=False)
    & (edges["start_year_num"].notna())
].copy()

if selected_band == "Date not stated":
    band_edges = band_edges[band_edges["start_year_num"].isna()]
else:
    bounds = {label: (start, end) for label, start, end in PERIOD_BANDS}
    start, end = bounds[selected_band]
    band_edges = band_edges[band_edges["start_year_num"].between(start, end)]

st.subheader(f"Entities in {selected_band}")
if band_nodes.empty:
    note("No entities are placed in this band in the current dataset.")
else:
    for node_type in ["Scholar", "Institution", "Text", "Subject", "Place", "Patron"]:
        group = band_nodes[band_nodes["node_type"] == node_type]
        if group.empty:
            continue
        st.markdown(f"### {node_type} ({len(group)})")
        st.dataframe(
            group[["name", "historical_period", "confidence_level", "source_ids"]].rename(
                columns={
                    "name": "Name",
                    "historical_period": "Period",
                    "confidence_level": "Confidence",
                    "source_ids": "Source IDs",
                }
            ),
            width="stretch",
            hide_index=True,
        )

st.subheader("Scholars and institutions on an approximate year axis")
timeline = nodes[
    (nodes["node_type"].isin(["Scholar", "Institution", "Patron"]))
    & (nodes["birth_year_num"].notna())
].copy()
if not timeline.empty:
    fig = go.Figure()
    for node_type in sorted(timeline["node_type"].unique()):
        subset = timeline[timeline["node_type"] == node_type]
        fig.add_trace(
            go.Scatter(
                x=subset["birth_year_num"],
                y=[node_type] * len(subset),
                mode="markers",
                name=node_type,
                marker=dict(size=11, color=NODE_COLORS.get(node_type, "#7A7A7A"), opacity=0.85),
                text=subset["name"],
                hovertemplate="<b>%{text}</b><br>Approx. start year: %{x}<extra></extra>",
            )
        )
    fig.update_layout(
        title="Approximate start years of dated entities",
        xaxis_title="Year (approximate where noted)",
        yaxis_title="Category",
        height=420,
        paper_bgcolor="#FFF9EC",
        plot_bgcolor="#FFF9EC",
        font=dict(family="Georgia, serif", color="#2B2118"),
    )
    st.plotly_chart(fig, width="stretch")
else:
    st.info("No dated entities available for the timeline chart.")

st.subheader("Activities beginning in this band")
if band_edges.empty:
    st.info("No relationships are dated to this band.")
else:
    name_lookup = nodes.set_index("node_id")["name"].to_dict()
    activity_rows = []
    for _, edge in band_edges.iterrows():
        activity_rows.append(
            {
                "Period": f"{edge['start_period']} - {edge['end_period']}",
                "Relationship": edge["relationship_type"],
                "From": name_lookup.get(edge["source_node"], edge["source_node"]),
                "To": name_lookup.get(edge["target_node"], edge["target_node"]),
                "Confidence": edge["confidence_level"],
                "Sources": edge["source_ids"],
            }
        )
    st.dataframe(activity_rows, width="stretch", hide_index=True)

st.subheader("Source references for this view")
displayed_sources = set()
for source_ids in list(band_nodes.get("source_ids", [])) + list(band_edges.get("source_ids", [])):
    displayed_sources.update(str(source_ids).split("|"))
for source_id in sorted(value for value in displayed_sources if value):
    st.markdown(source_markdown(source_id, sources))
