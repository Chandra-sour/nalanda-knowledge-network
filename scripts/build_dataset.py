"""Rebuild processed graph artefacts and validation reports from the curated CSVs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import PROCESSED_DIR
from src.data_cleaning import clean_dataset
from src.data_loader import load_dataset
from src.graph_builder import build_graph, graph_summary
from src.validation import validate_dataset


def main() -> None:
    raw = load_dataset()
    cleaned = clean_dataset(raw)
    validation = validate_dataset(cleaned.nodes, cleaned.edges, cleaned.sources, cleaned.places)
    graph = build_graph(cleaned.nodes, cleaned.edges)
    summary = graph_summary(graph)
    report = validation.as_dict()

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    (PROCESSED_DIR / "graph_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (PROCESSED_DIR / "validation_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    cleaned.nodes.to_csv(PROCESSED_DIR / "nodes_cleaned.csv", index=False, encoding="utf-8")
    cleaned.edges.to_csv(PROCESSED_DIR / "edges_cleaned.csv", index=False, encoding="utf-8")

    print(f"Nodes: {summary['nodes']}")
    print(f"Edges: {summary['edges']}")
    print(f"Validation errors: {report['error_count']}")
    print(f"Validation warnings: {report['warning_count']}")
    print(f"Artefacts written to: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
