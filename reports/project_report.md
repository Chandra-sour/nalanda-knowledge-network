# Project Report

## Title

Data Visualisation of Nalanda's Historical Knowledge Network

## Context

This project was prepared for the Nalanda Spirit Foundational Course at Nalanda University. It combines historical research, data curation, network analysis and interactive visualisation to explore how teachers, students, texts, institutions and places form a knowledge network around Nalanda Mahavihara.

## Objectives and achievements

| Objective | Achievement |
|---|---|
| Identify important scholars | 15 scholar nodes with source-linked descriptions and confidence levels |
| Map subjects and traditions | 10 subject nodes covering Yogācāra, Madhyamaka, Pramāṇa, Vinaya, grammar, medicine, astronomy, Mahāyāna, Abhidharma and Tantric Buddhism |
| Record teacher-student relationships | Documented and traditional teaching links represented as directed `teacher_of` / `studied_under` edges with confidence labels |
| Find bridging figures | Betweenness centrality computed and displayed for scholars and institutions |
| Show travel and transmission | 11 `travelled_to` edges and 3 `transmitted_knowledge_to` edges, separated from simple association on the map |
| Measure connectedness | Degree centrality, component analysis, density and community detection implemented |
| Reflect on Nalanda Spirit | Methodology page interprets collective learning, preservation and cross-cultural transmission |

## Dataset summary

- Nodes: **49**
- Relationships: **86**
- Sources catalogued: **19**
- Places with coordinate reference: **13**
- Validation errors: **0**
- Validation warnings: **15** low-confidence or partially evidenced relationships
- Node types: Institution, Scholar, Subject, Text, Place, Patron
- Relationship types in use: `associated_with`, `travelled_to`, `studied`, `wrote`, `connected_to`, `transmitted_knowledge_to`, `teacher_of`, `studied_at`, `patron_of`

## Source strategy

The dataset was built from public, identifiable sources only. Never-fabricated page references are left blank. Traditional or disputed claims are retained but marked `Low`.

Primary and translated accounts include:
- Xuanzang's *Si-yu-ki*, translated by Samuel Beal.
- Thomas Watters' *On Yuan Chwang's Travels in India*.
- Huili's *Life of Hiuen-Tsiang*, translated by Samuel Beal.
- Yijing's record, translated by Junjiro Takakusu.

Scholarly and institutional sources include:
- UNESCO World Heritage listing and advisory evaluation for Nalanda Mahavihara.
- Frederick M. Asher, *Nalanda: Situating the Great Monastery*.
- Sukumar Dutt, *Buddhist Monks and Monasteries of India*.
- Nalanda University history and Nalanda Spirit materials.
- Peer-reviewed or scholarly web resources on Yogācāra, Madhyamaka, Pramāṇa, Tantric Buddhism, Atiśa, Ratnakaraśānti, Śīlabhadra, Dharmapāla, Dignāga, Bhāvaviveka and Nalanda's revival.

The complete catalogue with URLs, access dates and citations is in `data/sources.csv` and on page 7 of the dashboard.

## Architecture

The system uses a layered local architecture:

```
CSV files
  -> data_loader.py
  -> data_cleaning.py
  -> validation.py
  -> graph_builder.py
  -> network_analysis.py
  -> visualization.py / geographic_analysis.py
  -> Streamlit app + seven pages
```

- `config.py` centralises paths and controlled vocabularies.
- `src/app_state.py` caches the loaded dataset so page switches remain fast.
- `src/ui.py` provides consistent navigation, styling and badges.
- `scripts/build_dataset.py` regenerates processed artefacts.
- `scripts/generate_report.py` regenerates the computational findings snapshot.
- `tests/` verifies loading, validation, graph construction and analysis.

No database, login, paid API key or external data service is required. PyVis is configured with in-line resources so the network explorer can run locally. Folium uses free OpenStreetMap tiles.

## Computational findings

Current computed values from `reports/findings.md`:

- Network density: **0.0366**
- Weakly connected components: **1**
- Largest component: **49 nodes**
- Computational communities: **6**

Highest degree centrality:
1. Nalanda Mahavihara - 0.6875
2. Xuanzang - 0.3125
3. Yijing - 0.2292
4. Atiśa - 0.1458
5. Yogācāra - 0.1250

Highest betweenness centrality:
1. Nalanda Mahavihara - 0.1208
2. Xuanzang - 0.0109
3. Vikramashila - 0.0093
4. Odantapuri - 0.0093
5. Śīlabhadra - 0.0042

Highest closeness centrality:
1. Nalanda Mahavihara - 0.4167
2. Tantric Buddhism - 0.2688
3. Yogācāra - 0.2654
4. Mahayana Buddhism - 0.2585
5. Madhyamaka - 0.2483

These numbers describe the curated dataset only. They are not absolute historical rankings.

## Historical interpretation

The graph makes Nalanda visible as an institutional hub while also showing that knowledge moved through people and texts. Xuanzang and Yijing bridge China, India and Southeast Asia in the surviving record. Subject nodes such as Yogācāra, Madhyamaka and Pramāṇa connect multiple scholars and demonstrate specialisation within the monastery. Text nodes preserve intellectual output where direct biographical evidence is thin.

The map separates:
- **geographical association** - a scholar or institution connected with a place;
- **travel** - documented movement along a route segment;
- **knowledge transmission** - schematic movement of teaching through a person, text or institution.

This distinction avoids turning unsure itineraries into precise routes.

## Nalanda Spirit reflection

The network supports three readings of Nalanda Spirit:

1. **Collective learning** - teachers, students and institutions are interdependent rather than isolated.
2. **Preservation** - texts and subjects carry knowledge beyond individual lifetimes.
3. **Cross-cultural exchange** - travel and translation connect Nalanda with Tibet, China, Sriwijaya and other regions.

The visualisation therefore treats knowledge as relational and cumulative, not as the property of a single figure.

## Limitations

- The sample is small and shaped by the sources selected for this course project.
- Surviving historical records are uneven; an absent edge usually means absent documentation, not absence of contact.
- Pilgrim accounts contain observation, hearsay and devotional framing.
- Later traditional lists of Nalanda masters are marked Low confidence.
- Modern coordinates are reference points, not reconstructed historical boundaries.
- Map lines are schematic and do not trace exact routes.
- Centrality and community detection are computational descriptions of this graph, not historical truth.

## Testing and verification

- `python -m pytest -q`: **26 passed**
- `python scripts/build_dataset.py`: 0 validation errors, 15 warnings, artefacts written
- `python scripts/generate_report.py`: findings snapshot written
- Streamlit `AppTest`: all 8 pages ran with 0 exceptions
- Headless server start (`streamlit run app.py --server.headless true --server.port 8501`): successful

## How to run

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Tests and regeneration:

```powershell
python -m pytest -q
python scripts/build_dataset.py
python scripts/generate_report.py
```

## Deliverables

- Complete dashboard source code.
- Four curated CSV datasets and generated processed artefacts.
- Seven interactive Streamlit pages.
- Automated validation and pytest suite.
- README, data dictionary, findings snapshot and this project report.
- MIT licence and reproducible Windows installation commands.
