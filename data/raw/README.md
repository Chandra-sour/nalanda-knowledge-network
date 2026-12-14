# Raw Source Notes

This folder is reserved for non-curated material used while researching the project.

Do not place unlicensed images here. Do not add invented page numbers or citations.

## Suggested contents

- Reading notes transcribed from public-domain translations.
- Screenshots of source pages that are needed for internal verification, with clear filenames.
- BibTeX or citation exports later used to update `data/sources.csv`.
- Questions and ambiguities to resolve before adding a node or edge.

## Adding evidence to the curated dataset

1. Record a source in `data/sources.csv` with a unique `source_id`.
2. Note the exact URL and access date.
3. Use `page_reference` only when the page or section was actually verified.
4. Add the source ID to the relevant `source_ids` field in `nodes.csv` or `edges.csv`.
5. Set `confidence_level` honestly: `High`, `Medium` or `Low`.
6. Rebuild artefacts:

```powershell
python scripts/build_dataset.py
python -m pytest -q
```

## Current state

The active curated data lives one level up in `data/nodes.csv`, `data/edges.csv`, `data/sources.csv` and `data/places.csv`. This folder is intentionally kept free of generated outputs.
