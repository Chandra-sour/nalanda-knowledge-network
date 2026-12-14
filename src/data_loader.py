"""CSV loading helpers for the Nalanda Knowledge Network dataset."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd

from config import (
    DATA_DIR,
    EDGES_CSV,
    LIST_SEPARATOR,
    NODES_CSV,
    PLACES_CSV,
    SOURCES_CSV,
)

NODE_COLUMNS = [
    "node_id",
    "name",
    "alternative_names",
    "node_type",
    "historical_period",
    "birth_year",
    "death_year",
    "description",
    "associated_institution",
    "associated_region",
    "source_ids",
    "confidence_level",
]

EDGE_COLUMNS = [
    "edge_id",
    "source_node",
    "target_node",
    "relationship_type",
    "start_period",
    "end_period",
    "evidence_description",
    "source_ids",
    "evidence_type",
    "confidence_level",
    "notes",
]

SOURCE_COLUMNS = [
    "source_id",
    "author",
    "title",
    "publication_year",
    "translator",
    "publisher",
    "source_type",
    "url",
    "page_reference",
    "access_date",
    "citation",
]

PLACE_COLUMNS = [
    "place_id",
    "place_name",
    "country",
    "latitude",
    "longitude",
    "historical_description",
    "source_ids",
]


@dataclass(frozen=True)
class HistoricalDataset:
    """A validated-in-structure collection of the four project CSV tables."""

    nodes: pd.DataFrame
    edges: pd.DataFrame
    sources: pd.DataFrame
    places: pd.DataFrame


def read_csv(path: str | Path, required_columns: Iterable[str] | None = None) -> pd.DataFrame:
    """Read a project CSV as strings and verify its required columns.

    Blank cells are preserved as empty strings so that validation can report
    missing values rather than silently dropping records.
    """
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Required data file not found: {csv_path}")

    frame = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    frame.columns = [str(column).strip() for column in frame.columns]
    for column in frame.columns:
        frame[column] = frame[column].astype(str).str.strip()

    if required_columns:
        missing = [column for column in required_columns if column not in frame.columns]
        if missing:
            raise ValueError(f"{csv_path.name} is missing required columns: {', '.join(missing)}")
    return frame


def load_nodes(path: str | Path | None = None) -> pd.DataFrame:
    return read_csv(path or NODES_CSV, NODE_COLUMNS)


def load_edges(path: str | Path | None = None) -> pd.DataFrame:
    return read_csv(path or EDGES_CSV, EDGE_COLUMNS)


def load_sources(path: str | Path | None = None) -> pd.DataFrame:
    return read_csv(path or SOURCES_CSV, SOURCE_COLUMNS)


def load_places(path: str | Path | None = None) -> pd.DataFrame:
    return read_csv(path or PLACES_CSV, PLACE_COLUMNS)


def load_dataset(data_dir: str | Path | None = None) -> HistoricalDataset:
    """Load all four curated CSV files, optionally from another directory."""
    base = Path(data_dir) if data_dir else DATA_DIR
    return HistoricalDataset(
        nodes=load_nodes(base / "nodes.csv"),
        edges=load_edges(base / "edges.csv"),
        sources=load_sources(base / "sources.csv"),
        places=load_places(base / "places.csv"),
    )


def parse_id_list(value: object) -> list[str]:
    """Split a pipe-delimited source/id list into clean non-empty tokens."""
    if value is None:
        return []
    if isinstance(value, float) and pd.isna(value):
        return []
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none"}:
        return []
    return [item.strip() for item in text.split(LIST_SEPARATOR) if item.strip()]


def extract_year(value: object) -> int | None:
    """Extract the first explicit year from an approximate period label."""
    if value is None:
        return None
    match = re.search(r"(\d{3,4})", str(value))
    return int(match.group(1)) if match else None
