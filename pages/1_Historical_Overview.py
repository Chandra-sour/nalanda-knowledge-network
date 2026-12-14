"""Page 1: historical context and the rationale for a network approach."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from src.app_state import get_data
from src.ui import configure_page, hero, note, source_markdown

configure_page(
    "Historical Overview",
    "Nalanda Mahavihara as a centre of organised knowledge transmission",
)

state = get_data()
nodes = state["nodes"]
sources = state["sources"]

hero(
    "Nalanda as a Knowledge Network",
    "UNESCO describes Nalanda as the earliest university of the Indian subcontinent and as a place of organised knowledge transmission over roughly eight centuries.",
)

st.markdown(source_markdown("S01", sources))

st.subheader("Why study Nalanda as a network?")
st.markdown(
    """
    Nalanda's significance is not only the achievement of individual teachers. It lies in the relationships
    between teachers and students, texts and subjects, institutions and regions. A graph makes those
    relationships visible: it lets us ask who studied under whom, which ideas travelled, and which nodes
    connected different intellectual traditions. The network is a *reconstruction from surviving evidence*,
    not a complete map of the past. Missing edges are usually missing records, not evidence that no
    relationship existed.
    """
)

st.subheader("Historical milestones")
milestones = [
    ("3rd century BCE - 13th century CE", "Archaeological remains at the Nalanda site", "S01"),
    ("5th-13th century CE", "Flourishing of the monastic and scholastic institution", "S01|S02"),
    ("629-645 CE", "Xuanzang's journey from Chang'an to India and back", "S03|S04"),
    ("c. 637-642 CE", "Xuanzang's study at Nalanda under Śīlabhadra", "S03|S04|S05"),
    ("671-695 CE", "Yijing's maritime journey, Nalanda residence and Srivijaya work", "S06"),
    ("8th-13th century CE", "Later mahaviharas such as Vikramashila and Odantapuri", "S01|S11|S18"),
    ("982-1054 CE", "Atiśa's teaching in India and transmission to Tibet", "S12|S15"),
    ("13th century CE", "Sack and abandonment of the Nalanda institution", "S01|S02"),
    ("2014 / 2016", "Modern Nalanda University enrolment / UNESCO World Heritage inscription", "S07|S01"),
]
rows = []
for period, event, source_ids in milestones:
    rows.append({"Period": period, "Event": event, "Sources": source_markdown(source_ids, sources)})
st.dataframe(rows, width="stretch", hide_index=True)

st.subheader("Important scholars in the reconstruction")
scholars = nodes[nodes["node_type"] == "Scholar"].sort_values(["confidence_level", "name"])
display = scholars[["name", "historical_period", "confidence_level", "associated_region"]].rename(
    columns={
        "name": "Scholar",
        "historical_period": "Period",
        "confidence_level": "Confidence",
        "associated_region": "Region",
    }
)
st.dataframe(display, width="stretch", hide_index=True)

st.subheader("Major subjects represented")
subjects = nodes[nodes["node_type"] == "Subject"].sort_values("name")
st.dataframe(
    subjects[["name", "historical_period", "confidence_level"]].rename(
        columns={"name": "Subject", "historical_period": "Period", "confidence_level": "Confidence"}
    ),
    width="stretch",
    hide_index=True,
)

st.subheader("Key historical sources")
key_sources = sources[sources["source_id"].isin(["S01", "S03", "S04", "S05", "S06", "S07", "S09", "S10"])]
st.dataframe(
    key_sources[["source_id", "author", "title", "publication_year", "source_type"]].rename(
        columns={
            "source_id": "ID",
            "author": "Author",
            "title": "Title",
            "publication_year": "Year",
            "source_type": "Type",
        }
    ),
    width="stretch",
    hide_index=True,
)

note(
    "Historical interpretation in this dashboard follows the Nalanda Spirit emphasis on distinguishing "
    "archaeological and textual evidence from later tradition, legend and hagiography."
)
