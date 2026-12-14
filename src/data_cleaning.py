"""Normalisation and enrichment steps applied before graph construction."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from config import PERIOD_BANDS, PLACEHOLDER_DESCRIPTION
from src.data_loader import HistoricalDataset, extract_year, parse_id_list


@dataclass
class CleaningReport:
    """Records every transformation so that no problematic record disappears silently."""

    duplicate_node_rows: list[str] = field(default_factory=list)
    duplicate_edge_rows: list[str] = field(default_factory=list)
    duplicate_source_rows: list[str] = field(default_factory=list)
    duplicate_place_rows: list[str] = field(default_factory=list)
    blank_descriptions: list[str] = field(default_factory=list)
    normalized_confidence_values: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "duplicate_node_rows": self.duplicate_node_rows,
            "duplicate_edge_rows": self.duplicate_edge_rows,
            "duplicate_source_rows": self.duplicate_source_rows,
            "duplicate_place_rows": self.duplicate_place_rows,
            "blank_descriptions": self.blank_descriptions,
            "normalized_confidence_values": self.normalized_confidence_values,
        }


@dataclass
class CleanedDataset:
    nodes: pd.DataFrame
    edges: pd.DataFrame
    sources: pd.DataFrame
    places: pd.DataFrame
    report: CleaningReport


def _strip_frame(frame: pd.DataFrame) -> pd.DataFrame:
    cleaned = frame.copy()
    for column in cleaned.columns:
        if cleaned[column].dtype == object or str(cleaned[column].dtype) == "str":
            cleaned[column] = cleaned[column].astype(str).str.strip()
    return cleaned


def _drop_exact_duplicates(frame: pd.DataFrame, id_column: str) -> tuple[pd.DataFrame, list[str]]:
    duplicated = frame.duplicated(keep="first")
    removed = frame.loc[duplicated, id_column].astype(str).tolist() if id_column in frame else []
    return frame.loc[~duplicated].copy(), removed


def period_band(year: float | int | None) -> str:
    """Map a numeric year to a human-readable period band."""
    if year is None or pd.isna(year):
        return "Date not stated"
    numeric = float(year)
    for label, start, end in PERIOD_BANDS:
        if start is not None and numeric < start:
            continue
        if end is not None and numeric > end:
            continue
        return label
    return "Date not stated"


def clean_dataset(dataset: HistoricalDataset) -> CleanedDataset:
    """Return a normalised copy of the dataset plus a transformation report."""
    report = CleaningReport()

    nodes = _strip_frame(dataset.nodes)
    edges = _strip_frame(dataset.edges)
    sources = _strip_frame(dataset.sources)
    places = _strip_frame(dataset.places)

    nodes, report.duplicate_node_rows = _drop_exact_duplicates(nodes, "node_id")
    edges, report.duplicate_edge_rows = _drop_exact_duplicates(edges, "edge_id")
    sources, report.duplicate_source_rows = _drop_exact_duplicates(sources, "source_id")
    places, report.duplicate_place_rows = _drop_exact_duplicates(places, "place_id")

    report.blank_descriptions = nodes.loc[nodes["description"] == "", "node_id"].tolist()
    nodes["description"] = nodes["description"].replace("", PLACEHOLDER_DESCRIPTION)

    for frame in (nodes, edges):
        if "confidence_level" in frame.columns:
            before = frame["confidence_level"].copy()
            frame["confidence_level"] = frame["confidence_level"].str.strip().str.title()
            report.normalized_confidence_values += int((before != frame["confidence_level"]).sum())

    nodes["birth_year_num"] = pd.to_numeric(nodes.get("birth_year"), errors="coerce")
    nodes["death_year_num"] = pd.to_numeric(nodes.get("death_year"), errors="coerce")
    nodes["start_year_num"] = nodes.apply(
        lambda row: row["birth_year_num"]
        if pd.notna(row["birth_year_num"])
        else extract_year(row["historical_period"]),
        axis=1,
    )
    nodes["period_band"] = nodes["start_year_num"].apply(period_band)
    nodes["source_id_list"] = nodes["source_ids"].apply(parse_id_list)

    edges["start_year_num"] = edges["start_period"].apply(extract_year)
    edges["end_year_num"] = edges["end_period"].apply(extract_year)
    edges["source_id_list"] = edges["source_ids"].apply(parse_id_list)

    places["latitude_num"] = pd.to_numeric(places["latitude"], errors="coerce")
    places["longitude_num"] = pd.to_numeric(places["longitude"], errors="coerce")
    places["source_id_list"] = places["source_ids"].apply(parse_id_list)

    return CleanedDataset(
        nodes=nodes,
        edges=edges,
        sources=sources,
        places=places,
        report=report,
    )
