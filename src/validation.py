"""Academic data-quality checks for the reconstructed historical dataset."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from config import CONFIDENCE_LEVELS
from src.data_loader import parse_id_list


@dataclass
class ValidationIssue:
    severity: str
    code: str
    message: str
    record_id: str = ""


@dataclass
class ValidationReport:
    issues: list[ValidationIssue] = field(default_factory=list)
    valid_nodes: int = 0
    valid_edges: int = 0
    valid_sources: int = 0
    valid_places: int = 0
    missing_references: int = 0
    duplicate_records: int = 0
    unverified_relationships: int = 0
    missing_values: int = 0
    invalid_dates: int = 0
    invalid_coordinates: int = 0
    invalid_confidence_levels: int = 0

    @property
    def error_count(self) -> int:
        return sum(issue.severity == "error" for issue in self.issues)

    @property
    def warning_count(self) -> int:
        return sum(issue.severity == "warning" for issue in self.issues)

    @property
    def passed(self) -> bool:
        return self.error_count == 0

    def add(self, issue: ValidationIssue) -> None:
        self.issues.append(issue)

    def as_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "valid_nodes": self.valid_nodes,
            "valid_edges": self.valid_edges,
            "valid_sources": self.valid_sources,
            "valid_places": self.valid_places,
            "missing_references": self.missing_references,
            "duplicate_records": self.duplicate_records,
            "unverified_relationships": self.unverified_relationships,
            "missing_values": self.missing_values,
            "invalid_dates": self.invalid_dates,
            "invalid_coordinates": self.invalid_coordinates,
            "invalid_confidence_levels": self.invalid_confidence_levels,
            "issues": [issue.__dict__ for issue in self.issues],
        }

    def to_frame(self) -> pd.DataFrame:
        if not self.issues:
            return pd.DataFrame(columns=["severity", "code", "message", "record_id"])
        return pd.DataFrame([issue.__dict__ for issue in self.issues])


def _check_unique(frame: pd.DataFrame, column: str, code: str, report: ValidationReport) -> None:
    if column not in frame.columns:
        report.add(ValidationIssue("error", "MISSING_COLUMN", f"Missing column: {column}"))
        return
    duplicated = frame[column][frame[column].duplicated(keep=False) & (frame[column] != "")]
    for value in sorted(set(duplicated.tolist())):
        report.duplicate_records += 1
        report.add(
            ValidationIssue(
                "error",
                code,
                f"Duplicate identifier '{value}' in column '{column}'.",
                str(value),
            )
        )


def _check_required(frame: pd.DataFrame, columns: list[str], label: str, report: ValidationReport) -> None:
    for column in columns:
        if column not in frame.columns:
            report.add(ValidationIssue("error", "MISSING_COLUMN", f"{label} is missing column '{column}'."))
            continue
        blank = frame[frame[column].astype(str).str.strip() == ""]
        for index, row in blank.iterrows():
            record_id = str(row.get("node_id", row.get("edge_id", row.get("source_id", row.get("place_id", index)))))
            report.missing_values += 1
            report.add(
                ValidationIssue(
                    "error",
                    "MISSING_VALUE",
                    f"{label} record '{record_id}' has a blank required field '{column}'.",
                    record_id,
                )
            )


def _check_source_references(
    frame: pd.DataFrame, source_ids: set[str], label: str, report: ValidationReport
) -> None:
    if "source_ids" not in frame.columns:
        return
    id_column = "node_id" if label == "Node" else "place_id" if label == "Place" else "edge_id"
    for _, row in frame.iterrows():
        record_id = str(row.get(id_column, ""))
        for source_id in parse_id_list(row.get("source_ids", "")):
            if source_id not in source_ids:
                report.missing_references += 1
                report.add(
                    ValidationIssue(
                        "error",
                        "MISSING_SOURCE",
                        f"{label} '{record_id}' cites unknown source '{source_id}'.",
                        record_id,
                    )
                )


def _check_confidence(frame: pd.DataFrame, label: str, report: ValidationReport) -> None:
    if "confidence_level" not in frame.columns:
        return
    id_column = "node_id" if label == "Node" else "edge_id"
    for _, row in frame.iterrows():
        value = str(row["confidence_level"]).strip()
        if value not in CONFIDENCE_LEVELS:
            report.invalid_confidence_levels += 1
            report.add(
                ValidationIssue(
                    "error",
                    "INVALID_CONFIDENCE",
                    f"{label} '{row.get(id_column, '')}' has unsupported confidence '{value}'.",
                    str(row.get(id_column, "")),
                )
            )


def validate_dataset(
    nodes: pd.DataFrame,
    edges: pd.DataFrame,
    sources: pd.DataFrame,
    places: pd.DataFrame,
) -> ValidationReport:
    """Run all project validation rules without modifying the input frames."""
    report = ValidationReport(
        valid_nodes=len(nodes),
        valid_edges=len(edges),
        valid_sources=len(sources),
        valid_places=len(places),
    )

    nodes = nodes.copy()
    edges = edges.copy()
    sources = sources.copy()
    places = places.copy()

    _check_required(nodes, ["node_id", "name", "node_type"], "Node", report)
    _check_required(edges, ["edge_id", "source_node", "target_node", "relationship_type"], "Edge", report)
    _check_required(sources, ["source_id", "title"], "Source", report)
    _check_required(places, ["place_id", "place_name", "latitude", "longitude"], "Place", report)

    _check_unique(nodes, "node_id", "DUPLICATE_NODE_ID", report)
    _check_unique(edges, "edge_id", "DUPLICATE_EDGE_ID", report)
    _check_unique(sources, "source_id", "DUPLICATE_SOURCE_ID", report)
    _check_unique(places, "place_id", "DUPLICATE_PLACE_ID", report)

    node_ids = set(nodes.get("node_id", pd.Series(dtype=str)).tolist())
    source_ids = set(sources.get("source_id", pd.Series(dtype=str)).tolist())

    for _, row in edges.iterrows():
        edge_id = str(row.get("edge_id", ""))
        for endpoint_column in ("source_node", "target_node"):
            endpoint = str(row.get(endpoint_column, ""))
            if endpoint and endpoint not in node_ids:
                report.missing_references += 1
                report.add(
                    ValidationIssue(
                        "error",
                        "MISSING_NODE",
                        f"Edge '{edge_id}' references unknown node '{endpoint}' in {endpoint_column}.",
                        edge_id,
                    )
                )

    relationship_keys: dict[tuple[str, str, str], str] = {}
    for _, row in edges.iterrows():
        key = (
            str(row.get("source_node", "")),
            str(row.get("target_node", "")),
            str(row.get("relationship_type", "")),
        )
        if key in relationship_keys:
            report.duplicate_records += 1
            report.add(
                ValidationIssue(
                    "error",
                    "DUPLICATE_RELATIONSHIP",
                    f"Duplicate relationship {key[0]} -> {key[1]} ({key[2]}); first seen as edge '{relationship_keys[key]}'.",
                    str(row.get("edge_id", "")),
                )
            )
        else:
            relationship_keys[key] = str(row.get("edge_id", ""))

    _check_source_references(nodes, source_ids, "Node", report)
    _check_source_references(edges, source_ids, "Edge", report)
    _check_source_references(places, source_ids, "Place", report)

    for _, row in nodes.iterrows():
        node_id = str(row.get("node_id", ""))
        try:
            birth = float(row["birth_year"]) if str(row.get("birth_year", "")).strip() else None
            death = float(row["death_year"]) if str(row.get("death_year", "")).strip() else None
        except (KeyError, ValueError):
            birth = death = None
            report.invalid_dates += 1
            report.add(
                ValidationIssue("error", "INVALID_DATE", f"Node '{node_id}' has a non-numeric year.", node_id)
            )
        if birth is not None and death is not None and birth > death:
            report.invalid_dates += 1
            report.add(
                ValidationIssue(
                    "error",
                    "INVALID_DATE",
                    f"Node '{node_id}' has birth_year {birth:g} after death_year {death:g}.",
                    node_id,
                )
            )

    for _, row in edges.iterrows():
        edge_id = str(row.get("edge_id", ""))
        try:
            start = float(row["start_year_num"]) if str(row.get("start_year_num", "")).strip() else None
            end = float(row["end_year_num"]) if str(row.get("end_year_num", "")).strip() else None
        except (KeyError, ValueError):
            start = end = None
            report.invalid_dates += 1
            report.add(
                ValidationIssue("error", "INVALID_DATE", f"Edge '{edge_id}' has a non-numeric period year.", edge_id)
            )
        if start is not None and end is not None and start > end:
            report.invalid_dates += 1
            report.add(
                ValidationIssue(
                    "error",
                    "INVALID_DATE",
                    f"Edge '{edge_id}' starts ({start:g}) after it ends ({end:g}).",
                    edge_id,
                )
            )

    for _, row in places.iterrows():
        place_id = str(row.get("place_id", ""))
        try:
            lat = float(row["latitude"])
            lon = float(row["longitude"])
            valid = -90 <= lat <= 90 and -180 <= lon <= 180
        except (KeyError, ValueError, TypeError):
            valid = False
        if not valid:
            report.invalid_coordinates += 1
            report.add(
                ValidationIssue(
                    "error",
                    "INVALID_COORDINATE",
                    f"Place '{place_id}' has invalid latitude/longitude values.",
                    place_id,
                )
            )

    _check_confidence(nodes, "Node", report)
    _check_confidence(edges, "Edge", report)

    for _, row in edges.iterrows():
        edge_id = str(row.get("edge_id", ""))
        confidence = str(row.get("confidence_level", "")).strip()
        has_sources = bool(parse_id_list(row.get("source_ids", "")))
        has_evidence = bool(str(row.get("evidence_description", "")).strip())
        if confidence == "Low" or not has_sources or not has_evidence:
            report.unverified_relationships += 1
            report.add(
                ValidationIssue(
                    "warning",
                    "UNVERIFIED_RELATIONSHIP",
                    f"Edge '{edge_id}' is low-confidence or lacks complete source/evidence fields.",
                    edge_id,
                )
            )

    report.valid_nodes = len(nodes)
    report.valid_edges = len(edges)
    return report
