# Architecture

This document describes how the Cloud Analytics demo is built. It is intended for students and anyone reviewing the repository publicly.

## End-to-end flow

```mermaid
flowchart LR
  A[Raw CSV / SQL\n../data/] --> B[ETL\netl/*.py]
  B --> C[(SQLite\nanalytics.db)]
  C --> D[Case services\napp/services/cases/]
  D --> E[JSON API\n/api/case/dashboard]
  E --> F[Jinja + Plotly\nbrowser]
  G[Content YAML\napp/content/] --> F
  G --> H[Static pages\nChart Guide, Bad Charts, Visual Literacy]
```

1. **ETL** reads course datasets from `../data/` and loads `demo/data/warehouse/analytics.db`.
2. **Case services** query the warehouse and build KPI values plus Plotly figure specs.
3. **Flask** serves HTML shells (Jinja) and JSON for live dashboard updates.
4. **YAML content** supplies storytelling, lineage, ERD, and chart-guide text without hard-coding it in Python.

## Application entry

- **`app.py`** — runs the Flask development server.
- **`app/__init__.py`** — application factory; registers all blueprints.

### Routes

| Blueprint | Prefix / path | Role |
|-----------|---------------|------|
| `home` | `/` | Landing page, lifecycle, case links |
| `pipeline` | `/pipeline` | Pipeline step descriptions from `config.PIPELINE_STEPS` |
| `cases` | `/cases` | Case study grid |
| `dashboard` | `/dashboard/<case_key>` | Case dashboard shell + tabs |
| `chart_guide` | `/chart-guide` | Global chart catalog and type guidance |
| `bad_charts` | `/look-at-these-charts` | Intentionally flawed charts for critique |
| `visual_literacy` | `/visual-literacy` | Anscombe / Datasaurus demos |
| `api` | `/api/<case_key>/dashboard` | KPIs, charts, filter options, drill-down |

Additional API routes under `visual_literacy` serve plot JSON for the literacy page.

## Data warehouse

Schema definition: **`db/schema.sql`**

### Shared star schema

| Table | Purpose |
|-------|---------|
| `dim_date` | Calendar attributes for filtering and time-series charts |
| `dim_location` | Geography hierarchy (country → region → state → city) |
| `fact_events` | Generic fact table keyed by `case_key` with metrics and JSON attributes |

### Case-specific tables

Talent Market retains normalized staging tables from the M02 SQL case study (`job_postings`, `locations`, `companies`, `industries`). Other cases primarily use `fact_events` after ETL transformation.

ETL scripts (`etl/01_talent_market.py` … `05_housing.py`) are invoked by **`etl/build_all.py`**, which also copies **`plotly.min.js`** and **`mermaid.min.js`** into `app/static/js/` for offline use.

## Dashboard API

```
GET /api/<case_key>/dashboard?date_from=&date_to=&region=&category=&department=&location_level=&location_value=
```

**Response:**

```json
{
  "kpis": [{ "label", "value", "prior", "pct_change", "direction", ... }],
  "charts": [{ "id", "title", "type", "rationale", "decision", "figure" }],
  "filter_options": { "regions", "categories", "departments", "date_min", "date_max" },
  "drilldown": [{ "label", "value", "level" }]
}
```

- **`figure`** is a Plotly JSON spec consumed by `Plotly.newPlot` in `dashboard.js`.
- Handlers live in **`app/services/cases/`** and are registered in **`app/services/case_registry.py`**.

## Case dashboard UI

Server-rendered template: **`app/templates/dashboard.html`**

Client script **`app/static/js/dashboard.js`**:

1. Fetches the API on load and on filter submit.
2. Renders KPI cards and chart grid.
3. Supports hash links (`#chart-<id>`) from the Chart Guide page.
4. Lazy-loads Mermaid ERD diagrams when the **ERD** tab is opened.

### Dashboard tabs (content sources)

| Tab | Source |
|-----|--------|
| Story | `app/content/<case_key>.yaml` |
| Analytics Explain | same |
| Data Lineage | `app/content/lineage/<case_key>.yaml` |
| ERD | `app/content/erd/<case_key>.yaml` |

## Learning pages (no warehouse required)

| Page | Service | Content |
|------|---------|---------|
| Chart Guide | `app/services/chart_guide.py` | `chart_types.yaml`, `chart_rationale.yaml`, lineage metadata |
| Look at These Charts | `app/services/bad_charts.py` | `bad_charts.yaml` + Plotly builders with deliberate flaws |
| Visual Literacy | `app/services/visual_literacy.py` | Embedded Anscombe data + `data/datasaurus.csv` |

These pages teach visualization choices and pitfalls; they do not query `analytics.db`.

## Content layout

```
app/content/
├── <case_key>.yaml           # Story + analytics explain text
├── lineage/<case_key>.yaml   # Per-chart lineage and sample SQL
├── erd/<case_key>.yaml       # Mermaid erDiagram strings
├── chart_types.yaml          # When to use each chart family
├── chart_rationale.yaml      # Per-chart why/decision text for Chart Guide
└── bad_charts.yaml           # Bad chart purposes, mistakes, fixes
```

## Configuration

**`config.py`** defines:

- Filesystem paths (`REPO_DATA`, `WAREHOUSE_DB`, `CONTENT_DIR`, …)
- `CASE_STUDIES` — titles, subtitles, live vs coming-soon status
- `LIVE_CASE_KEYS` — keys with working dashboards
- `PIPELINE_STEPS` — pipeline page copy
- `REGION_MAP` — region normalization for filters

## Adding a new live case (outline)

1. Add dataset under `../data/`.
2. Create `etl/06_<case>.py` and register it in `build_all.py`.
3. Implement `app/services/cases/<case>.py` (`get_kpis`, `get_charts`, `get_filter_options`, `get_drilldown_levels`).
4. Register handler in `case_registry.py`.
5. Add YAML: `content/<case>.yaml`, `lineage/<case>.yaml`, `erd/<case>.yaml`, entries in `chart_rationale.yaml`.
6. Set `status: live` in `config.CASE_STUDIES`.

## Offline operation

- No CDN dependencies after `pip install` and `python etl/build_all.py`.
- Plotly charts and Mermaid ERD diagrams use vendored JavaScript in `app/static/js/`.
- Warehouse and virtual environment are gitignored under `demo/`.
