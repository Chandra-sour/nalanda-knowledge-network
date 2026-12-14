"""Shared configuration for the Nalanda Knowledge Network application."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

NODES_CSV = DATA_DIR / "nodes.csv"
EDGES_CSV = DATA_DIR / "edges.csv"
SOURCES_CSV = DATA_DIR / "sources.csv"
PLACES_CSV = DATA_DIR / "places.csv"

APP_TITLE = "Nalanda Knowledge Network"
APP_SUBTITLE = "A Digital Humanities Reconstruction of Intellectual Transmission"

NODE_TYPES = [
    "Scholar",
    "Institution",
    "Subject",
    "Text",
    "Place",
    "Patron",
]

RELATIONSHIP_TYPES = [
    "teacher_of",
    "studied_under",
    "studied_at",
    "studied",
    "wrote",
    "translated",
    "associated_with",
    "travelled_to",
    "connected_to",
    "patron_of",
    "transmitted_knowledge_to",
]

CONFIDENCE_LEVELS = ["High", "Medium", "Low"]

NODE_COLORS = {
    "Scholar": "#B4532A",
    "Institution": "#C8912B",
    "Subject": "#2F7A6A",
    "Text": "#6B4C9A",
    "Place": "#3B6EA5",
    "Patron": "#8C5A3C",
}

CONFIDENCE_COLORS = {
    "High": "#2E7D32",
    "Medium": "#F9A825",
    "Low": "#C62828",
}

RELATIONSHIP_COLORS = {
    "teacher_of": "#B4532A",
    "studied_under": "#B4532A",
    "studied_at": "#C8912B",
    "studied": "#2F7A6A",
    "wrote": "#6B4C9A",
    "translated": "#6B4C9A",
    "associated_with": "#7A7A7A",
    "travelled_to": "#3B6EA5",
    "connected_to": "#8E6E53",
    "patron_of": "#8C5A3C",
    "transmitted_knowledge_to": "#1B7F78",
}

PERIOD_BANDS = [
    ("Before 600 CE", None, 599),
    ("600-799 CE", 600, 799),
    ("800-999 CE", 800, 999),
    ("1000 CE and later", 1000, None),
]

PLACEHOLDER_DESCRIPTION = "No description has been recorded for this entity."
LIST_SEPARATOR = "|"
