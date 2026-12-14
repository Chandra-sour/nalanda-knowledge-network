# Data Dictionary

This dictionary defines every field used in the four curated CSV files. All files are UTF-8 encoded, use a header row, and keep blank values as blanks rather than replacing them with guessed values.

## `data/nodes.csv`

One row per entity in the reconstructed network.

| Field | Type | Required | Description |
|---|---|---|---|
| `node_id` | string | Yes | Stable uppercase identifier, e.g. `INST_NALANDA`, `SCH_XUANZANG`, `PLC_CHANGAN`. Must be unique. |
| `name` | string | Yes | Canonical English display name. Diacritics are allowed. |
| `alternative_names` | pipe-separated string | No | Variant spellings or Sanskrit/Tibetan/Chinese forms separated by `|`. |
| `node_type` | controlled string | Yes | One of `Institution`, `Scholar`, `Subject`, `Text`, `Place`, `Patron`. |
| `historical_period` | string | No | Approximate period label such as `6th-7th c. CE`. |
| `birth_year` | integer | No | Approximate birth year; blank when unknown. Negative values are accepted for BCE. |
| `death_year` | integer | No | Approximate death year; blank when unknown. |
| `description` | text | Yes | Short source-grounded description. No invented biography. |
| `associated_institution` | node ID or string | No | Main institutional association, often `INST_NALANDA`. |
| `associated_region` | string | No | Broad historical region used for contextual grouping. |
| `source_ids` | pipe-separated string | Yes | Source catalogue IDs, e.g. `S03|S05|S07`. Every ID must exist in `sources.csv`. |
| `confidence_level` | controlled string | Yes | `High`, `Medium` or `Low`. |

### Node types

- **Institution** - a monastery, university, learning centre or teaching institution.
- **Scholar** - a named historical person documented in the selected sources.
- **Subject** - a field of study or intellectual tradition.
- **Text** - a written work used as evidence or as a vehicle of knowledge transmission.
- **Place** - a geographic location used in the network or map.
- **Patron** - a ruler or donor documented as supporting an institution.

## `data/edges.csv`

One row per source-linked relationship. The graph is directed, so `source_node -> target_node` encodes the direction of the relationship.

| Field | Type | Required | Description |
|---|---|---|---|
| `edge_id` | string | Yes | Stable identifier such as `E001`. Must be unique. |
| `source_node` | node ID | Yes | Origin of the directed relationship. Must exist in `nodes.csv`. |
| `target_node` | node ID | Yes | Destination of the directed relationship. Must exist in `nodes.csv`. |
| `relationship_type` | controlled string | Yes | Verb phrase describing the relationship. See below. |
| `start_period` | date string | No | Approximate start year or period, e.g. `632` or `7th c. CE`. |
| `end_period` | date string | No | Approximate end year or period. |
| `evidence_description` | text | Yes | What the source supports. This is shown in the explorer's edge panel. |
| `source_ids` | pipe-separated string | Yes | One or more `source_id` values from `sources.csv`. |
| `evidence_type` | controlled string | Yes | `Primary account`, `Secondary research`, `Institutional source`, `Archaeological report`, `UNESCO documentation`, etc. |
| `confidence_level` | controlled string | Yes | `High`, `Medium` or `Low`. |
| `notes` | text | No | Caveats, especially for traditional or schematic links. |

### Relationship types

| Type | Direction | Meaning |
|---|---|---|
| `teacher_of` | Scholar -> Scholar | Documented or traditional teaching relationship. |
| `studied_under` | Scholar -> Scholar | Inverse student perspective of a teaching relationship. |
| `studied_at` | Scholar -> Institution | Scholar studied or resided at an institution. |
| `studied` | Scholar -> Subject | Scholar studied a named subject. |
| `wrote` | Scholar -> Text | Authorship of a text. |
| `translated` | Scholar -> Text | Translation activity associated with a text. |
| `associated_with` | Any -> Any | General documented association where a narrower verb is not warranted. |
| `travelled_to` | Scholar -> Place | Documented travel or route segment. |
| `connected_to` | Institution -> Institution | Documented institutional connection. |
| `patron_of` | Patron -> Institution | Patronage or support. |
| `transmitted_knowledge_to` | Text/Institution/Scholar -> Place | Schematic knowledge transmission supported by a source. |

Important: `NetworkX.DiGraph` keeps only one edge per ordered node pair. If two different relationship types connect the same source and target, represent them as separate node pairs or add a distinct intermediate node; otherwise one edge will overwrite the other.

## `data/sources.csv`

Bibliographic catalogue used by every node and edge.

| Field | Type | Required | Description |
|---|---|---|---|
| `source_id` | string | Yes | Unique identifier such as `S01`. |
| `author` | string | Yes | Author, translator or institutional author. |
| `title` | string | Yes | Title of the work or page. |
| `publication_year` | string | No | Publication year or approximate date. |
| `translator` | string | No | Translator, if applicable. |
| `publisher` | string | No | Publisher or hosting institution. |
| `source_type` | controlled string | Yes | `Primary account`, `Scholarly monograph`, `Edited volume`, `University webpage`, `UNESCO documentation`, `Encyclopaedia`, etc. |
| `url` | URL | Yes | Stable public URL used for verification. |
| `page_reference` | string | No | Exact page or section when verified. Left blank otherwise; no page number is invented. |
| `access_date` | date string | Yes | Date the source was consulted, `YYYY-MM-DD`. |
| `citation` | text | Yes | Human-readable citation shown in the dashboard and report. |

## `data/places.csv`

Geographic reference table for the Folium map.

| Field | Type | Required | Description |
|---|---|---|---|
| `place_id` | node ID | Yes | Must match a `node_id` whose `node_type` is `Place`. |
| `place_name` | string | Yes | Display name on the map. |
| `country` | string | No | Modern country label for context. |
| `latitude` | decimal degrees | Yes | Modern reference coordinate, between -90 and 90. |
| `longitude` | decimal degrees | Yes | Modern reference coordinate, between -180 and 180. |
| `historical_description` | text | No | Short explanation of historical relevance and any uncertainty. |
| `source_ids` | pipe-separated string | Yes | Sources supporting the place or its use in the network. |
| `coordinate_basis` | text | Yes | Explanation of how the coordinate was chosen, e.g. `Modern gazetteer coordinate`. |

Coordinates are modern reference points, not claims about historical boundaries or exact travel routes.

## Generated fields

`src/data_cleaning.py` adds these fields in memory; they are not stored in the source CSVs:

| Field | Source | Meaning |
|---|---|---|
| `start_year_num` | `start_period` | First four-digit year extracted for filtering/timeline. |
| `end_year_num` | `end_period` | Last four-digit year extracted for filtering/timeline. |
| `period_band` | years/historical period | Controlled era band used by the timeline page. |
| `source_id_list` | `source_ids` | Parsed list of source IDs. |
| `latitude_num`, `longitude_num` | `latitude`, `longitude` | Numeric coordinate values used by Folium. |
| `is_low_confidence` | `confidence_level` | Boolean used to style dashed edges and report warnings. |

## Validation rules

`src/validation.py` reports errors and warnings without deleting data.

Errors:
- duplicate IDs in node, edge, source or place tables;
- missing endpoint node referenced by an edge;
- unknown `source_ids`;
- unknown `node_type`, `relationship_type` or `confidence_level`;
- malformed coordinates;
- reversed numeric date ranges;
- place node without a matching `places.csv` row;
- edge missing a source ID or evidence description.

Warnings:
- `Low` confidence relationships, listed individually as `UNVERIFIED_RELATIONSHIP`;
- blank optional descriptions;
- duplicate source, place or node rows after normalisation.

The current dataset has 0 errors and 15 low-confidence warnings.
