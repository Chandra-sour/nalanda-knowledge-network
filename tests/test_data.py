"""Tests for CSV loading, cleaning and validation."""

import shutil

import pandas as pd
import pytest

from config import DATA_DIR
from src.data_loader import (
    EDGE_COLUMNS,
    NODE_COLUMNS,
    PLACE_COLUMNS,
    SOURCE_COLUMNS,
    load_dataset,
    parse_id_list,
)
from src.validation import validate_dataset


def test_curated_dataset_loads_with_expected_shape(cleaned):
    assert len(cleaned.nodes) >= 40
    assert len(cleaned.edges) >= 70
    assert len(cleaned.sources) >= 15
    assert len(cleaned.places) >= 10


def test_required_columns_present(raw):
    assert set(NODE_COLUMNS).issubset(raw.nodes.columns)
    assert set(EDGE_COLUMNS).issubset(raw.edges.columns)
    assert set(SOURCE_COLUMNS).issubset(raw.sources.columns)
    assert set(PLACE_COLUMNS).issubset(raw.places.columns)


def test_validation_passes_for_curated_dataset(cleaned):
    report = validate_dataset(cleaned.nodes, cleaned.edges, cleaned.sources, cleaned.places)
    assert report.passed
    assert report.error_count == 0
    assert report.missing_references == 0
    assert report.duplicate_records == 0
    assert report.invalid_coordinates == 0
    assert report.invalid_dates == 0


def test_missing_source_reference_is_detected(cleaned):
    edges = cleaned.edges.copy()
    edges.loc[edges.index[0], "source_ids"] = "S999"
    report = validate_dataset(cleaned.nodes, edges, cleaned.sources, cleaned.places)
    assert not report.passed
    assert report.missing_references == 1


def test_missing_endpoint_is_detected(cleaned):
    edges = cleaned.edges.copy()
    edges.loc[edges.index[0], "target_node"] = "NODE_DOES_NOT_EXIST"
    report = validate_dataset(cleaned.nodes, edges, cleaned.sources, cleaned.places)
    assert not report.passed
    assert any(issue.code == "MISSING_NODE" for issue in report.issues)


def test_invalid_confidence_is_detected(cleaned):
    nodes = cleaned.nodes.copy()
    nodes.loc[nodes.index[0], "confidence_level"] = "Certain"
    report = validate_dataset(nodes, cleaned.edges, cleaned.sources, cleaned.places)
    assert report.invalid_confidence_levels == 1


def test_empty_datasets_do_not_crash():
    nodes = pd.DataFrame(columns=NODE_COLUMNS)
    edges = pd.DataFrame(columns=EDGE_COLUMNS)
    sources = pd.DataFrame(columns=SOURCE_COLUMNS)
    places = pd.DataFrame(columns=PLACE_COLUMNS)
    report = validate_dataset(nodes, edges, sources, places)
    assert report.passed
    assert report.valid_nodes == 0
    assert report.valid_edges == 0


def test_parse_id_list_handles_empty_and_pipe_values():
    assert parse_id_list("S01|S02") == ["S01", "S02"]
    assert parse_id_list("") == []
    assert parse_id_list(None) == []


def test_load_dataset_accepts_explicit_directory(tmp_path):
    for filename in ["nodes.csv", "edges.csv", "sources.csv", "places.csv"]:
        shutil.copy(DATA_DIR / filename, tmp_path / filename)
    dataset = load_dataset(tmp_path)
    assert not dataset.nodes.empty
    assert not dataset.edges.empty
