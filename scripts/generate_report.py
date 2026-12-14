"""Generate a computed findings snapshot from the curated dataset."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import REPORTS_DIR
from src.data_cleaning import clean_dataset
from src.data_loader import load_dataset
from src.graph_builder import build_graph
from src.network_analysis import compute_centralities, connected_components, network_metrics
from src.validation import validate_dataset


def _top(frame, metric: str, count: int = 5) -> str:
    lines = []
    for _, row in frame.sort_values(metric, ascending=False).head(count).iterrows():
        lines.append(f"- {row['name']} ({row['node_type']}): {row[metric]:.4f}")
    return "\n".join(lines)


def main() -> None:
    raw = load_dataset()
    cleaned = clean_dataset(raw)
    validation = validate_dataset(cleaned.nodes, cleaned.edges, cleaned.sources, cleaned.places)
    graph = build_graph(cleaned.nodes, cleaned.edges)
    metrics = network_metrics(graph)
    centrality = compute_centralities(graph)
    components = connected_components(graph)

    relation_counts = cleaned.edges["relationship_type"].value_counts().sort_values(ascending=False)
    relation_lines = "\n".join(f"- `{name}`: {count}" for name, count in relation_counts.items())
    component_word = "component" if metrics["weak_components"] == 1 else "components"

    content = f"""# Findings Snapshot

_Generated automatically from the curated dataset on {date.today().isoformat()}. These are preliminary computational observations, not definitive historical claims._

## Dataset scale

- Nodes: {metrics['node_count']}
- Relationships: {metrics['edge_count']}
- Sources catalogued: {len(cleaned.sources)}
- Places with verified coordinate basis: {len(cleaned.places)}
- Validation errors: {validation.error_count}
- Validation warnings: {validation.unverified_relationships} low-confidence or partially evidenced relationships

## Relationship vocabulary in use

{relation_lines}

## Centrality observations

### Degree centrality

{_top(centrality, 'degree_centrality')}

### Betweenness centrality

{_top(centrality, 'betweenness_centrality')}

### Closeness centrality

{_top(centrality, 'closeness_centrality')}

## Structure

- Network density: {metrics['density']}
- Weakly connected components: {metrics['weak_components']}
- Largest component: {metrics['largest_component_nodes']} nodes
- Computational communities: {metrics['community_count']}

## Interpretation

The most connected nodes are institution, scholar and subject nodes that recur across several documented relationships. This partly reflects the research focus of the curated sources and should not be read as a definitive historical ranking. The low density and {metrics['weak_components']} weakly connected {component_word} are expected for a small, evidence-limited reconstruction: missing edges usually mean missing records. Low-confidence traditional attributions are deliberately retained so that the effect of uncertain evidence on the graph remains visible.

## Nalanda Spirit reading

The reconstructed graph presents knowledge as relational: teachers, students, texts and institutions gain meaning through documented connections. It shows collective learning through teacher-student links, preservation through text and subject links, and cross-cultural transmission through the travel and translation records of Xuanzang and Yijing.
"""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "findings.md").write_text(content, encoding="utf-8")
    print(f"Wrote {REPORTS_DIR / 'findings.md'}")


if __name__ == "__main__":
    main()
