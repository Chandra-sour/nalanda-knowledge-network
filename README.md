# Data Visualisation of Nalanda's Historical Knowledge Network

A local, source-linked digital humanities dashboard for the Nalanda Spirit Foundational Course at Nalanda University. The project reconstructs a small historical knowledge network from UNESCO documentation, translated pilgrim accounts, scholarly research and institutional sources, then visualises and analyses it with NetworkX, Plotly, PyVis and Folium.

## Research objectives

1. Identify important scholars associated with Nalanda.
2. Map subjects and intellectual traditions studied there.
3. Record documented teacher-student relationships.
4. Find scholars and institutions that connect different traditions.
5. Show how knowledge travelled between Nalanda and other regions.
6. Measure which nodes are most connected in the reconstructed graph.
7. Reflect on what the network reveals about Nalanda's contribution to knowledge.

## Features

- Seven-page Streamlit dashboard with sidebar navigation.
- Interactive directed network graph with zoom, pan, drag, search and filtering.
- Source and confidence panel for every node and relationship.
- Scholar profiles built from curated descriptions, without invented biographies.
- Degree, betweenness and closeness centrality; density; components; greedy-modularity communities; degree distribution.
- Documented knowledge-transmission path explorer.
- Folium map that distinguishes geographical association from documented travel.
- Historical timeline by approximate period band.
- Automated validation of IDs, references, dates, coordinates, confidence levels and duplicates.
- pytest suite covering loading, validation, graph construction and analysis.

## Technology stack

| Layer | Technologies |
|---|---|
| Application | Python 3.10+, Streamlit |
| Data | CSV, JSON, Pandas, NumPy |
| Network analysis | NetworkX, SciPy |
| Interactive graph | PyVis |
| Charts | Plotly |
| Mapping | Folium, streamlit-folium, OpenStreetMap tiles |
| Testing | pytest |
| Storage | Local CSV and JSON files; no database or API key |

## Folder structure

```
nalanda-knowledge-network/
├── app.py                         Home page / Streamlit entry point
├── config.py                      Paths, colours, controlled vocabularies
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── data/
│   ├── raw/                       Notes for adding new primary material
│   ├── processed/                 Generated CSV/JSON artefacts
│   ├── nodes.csv                  Curated entities
│   ├── edges.csv                  Curated source-linked relationships
│   ├── sources.csv                Bibliography and source metadata
│   └── places.csv                 Verified places and coordinate basis
├── src/
│   ├── data_loader.py             CSV loading and parsing helpers
│   ├── data_cleaning.py           Normalisation and enrichment
│   ├── graph_builder.py           Directed NetworkX construction/filtering
│   ├── network_analysis.py        Centrality, components, paths, communities
│   ├── visualization.py           PyVis and Plotly builders
│   ├── geographic_analysis.py     Folium map construction
│   ├── validation.py              Data-quality rules and reports
│   ├── app_state.py               Cached Streamlit data access
│   └── ui.py                      Shared dashboard styling/components
├── pages/                         Seven dashboard pages
├── assets/styles/app.css          Academic theme
├── reports/                       Project report, findings, data dictionary
├── tests/                         Automated pytest suite
└── scripts/                       Dataset and report regeneration scripts
```

## Installation (Windows PowerShell)

Run these commands from the project root:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks the activation script, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\Activate.ps1
```

## Testing

```powershell
python -m pytest -q
```

To regenerate processed artefacts and the computed findings snapshot:

```powershell
python scripts/build_dataset.py
python scripts/generate_report.py
```

## Updating the dataset

1. Add a new bibliographic record to `data/sources.csv` with a unique `source_id`.
2. Add or edit entities in `data/nodes.csv`. Every `source_ids` entry must reference an existing `source_id`.
3. Add relationships in `data/edges.csv`. Use a unique `edge_id`, existing endpoint node IDs and a controlled `relationship_type`.
4. Add mapped locations to `data/places.csv` and record the coordinate basis. Node IDs for places must match `place_id`.
5. Run:

```powershell
python scripts/build_dataset.py
python -m pytest -q
streamlit run app.py
```

### Relationship vocabulary

`teacher_of`, `studied_under`, `studied_at`, `studied`, `wrote`, `translated`, `associated_with`, `travelled_to`, `connected_to`, `patron_of`, `transmitted_knowledge_to`.

Do not add relationships merely to make the graph denser. Every important edge needs a source ID and an evidence description.

### Confidence levels

- **High** - directly supported by a reliable historical, archaeological or scholarly source.
- **Medium** - supported by reputable secondary research but not directly established.
- **Low** - uncertain, disputed, traditional or indirectly evidenced.

Low-confidence edges are drawn as dashed lines in the explorer and counted in the validation report.

## Data schema

See `reports/data_dictionary.md` for full field-by-field definitions. In brief:

- `nodes.csv`: `node_id`, `name`, `alternative_names`, `node_type`, `historical_period`, `birth_year`, `death_year`, `description`, `associated_institution`, `associated_region`, `source_ids`, `confidence_level`.
- `edges.csv`: `edge_id`, `source_node`, `target_node`, `relationship_type`, `start_period`, `end_period`, `evidence_description`, `source_ids`, `evidence_type`, `confidence_level`, `notes`.
- `sources.csv`: `source_id`, `author`, `title`, `publication_year`, `translator`, `publisher`, `source_type`, `url`, `page_reference`, `access_date`, `citation`.
- `places.csv`: `place_id`, `place_name`, `country`, `latitude`, `longitude`, `historical_description`, `source_ids`, `coordinate_basis`.

## Architecture

The application follows a layered architecture:

1. **Storage layer** - four curated CSV files in `data/`.
2. **Loading and cleaning layer** - `src/data_loader.py` reads files as strings so blanks are preserved; `src/data_cleaning.py` adds numeric year/coordinate fields, period bands and parsed source lists.
3. **Quality layer** - `src/validation.py` checks identifiers, references, duplicates, dates, coordinates, confidence values and incomplete evidence. Problems are reported, never silently deleted.
4. **Domain layer** - `src/graph_builder.py` creates the directed NetworkX graph; `src/network_analysis.py` computes centrality, components, communities and paths.
5. **Presentation layer** - `src/visualization.py`, `src/geographic_analysis.py` and `src/ui.py` build PyVis, Plotly, Folium and Streamlit components.
6. **Application layer** - `app.py` and seven page modules compose the dashboard; `src/app_state.py` caches data between page interactions.

This separation means the historical dataset can be updated without rewriting visualisation code, and analysis functions can be tested independently of Streamlit.

## Screenshots

No screenshots are bundled. The project avoids fabricated or unlicensed historical images. Run `streamlit run app.py` to view the live dashboard; the browser UI includes the network explorer, plots and map.

## Academic limitations

- The dataset is small and preliminary, not a complete history of Nalanda.
- Surviving records are uneven; missing edges usually reflect missing documentation.
- Pilgrim accounts mix observation, hearsay and devotional narrative.
- Later traditional lists of Nalanda masters are marked Low confidence.
- Modern coordinates are reference points, not reconstructed historical boundaries.
- Map lines are schematic connections, not exact travel routes.
- Centrality scores describe this dataset only and are not definitive measures of historical importance.

## References

Key sources include the [UNESCO World Heritage listing for Nalanda Mahavihara](https://whc.unesco.org/en/list/1502/), Xuanzang's *Si-yu-ki* in Samuel Beal's translation, Thomas Watters' *On Yuan Chwang's Travels in India*, Huili's *Life of Hiuen-Tsiang*, Yijing's record translated by Junjiro Takakusu, Frederick M. Asher's *Nalanda: Situating the Great Monastery*, Sukumar Dutt's *Buddhist Monks and Monasteries of India*, and Nalanda University's historical and Nalanda Spirit materials. The full catalogue with URLs and citations is in `data/sources.csv` and on page 7 of the application.

## Future improvements

- Add inscription and manuscript catalogue sources with verified page references.
- Expand place gazetteer with historical coordinate confidence.
- Add scholar-to-scholar lineage edges only where primary evidence supports them.
- Provide downloadable CSV exports from the explorer.
- Add a comparative view of Nalanda, Vikramashila, Odantapuri and Sriwijaya.
