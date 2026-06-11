# Cloud Analytics Visualization Demo

Offline Flask application for **AD688 Web Analytics** - explore how raw course data flows through ETL and a SQLite warehouse into interactive executive dashboards.

## Quick start

From the `demo/` folder:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python etl/build_all.py
python app.py
```

Open **http://127.0.0.1:5000**. After setup, the app runs fully offline (Plotly and Mermaid are vendored into `app/static/js/` by the ETL step).

## Prerequisites

- Python 3.10+
- Course datasets in `../data/` (included in the AD688-Web-Analytics repo)

## Navigation

| Route | Description |
|-------|-------------|
| `/` | Home - analytics lifecycle and live case links |
| `/pipeline` | Seven-step cloud analytics workflow |
| `/cases` | Case study explorer (5 live dashboards) |
| `/dashboard/<case_key>` | Case dashboard - KPIs, charts, filters, drill-down |
| `/chart-guide` | Chart type reference and catalog of all dashboard plots |
| `/layout-guides` | Visual hierarchy principles with before/after mockups and Python code snippets |
| `/syntax-guide` | Matplotlib vs Seaborn vs Plotly vs ggplot (plotnine) syntax comparison |
| `/viz-for-big-data` | Large-data viz pitfalls with before/after charts and code |
| `/look-at-these-charts` | Common visualization mistakes with fixes |
| `/visual-literacy` | Anscombe's Quartet and Datasaurus Dozen |

**Live case keys:** `talent_market`, `bike_share`, `insurance`, `labor_market`, `housing`

## Case dashboards

Each live dashboard includes:

- **Filters** and **drill-down** (region → state → city)
- **Seven chart types** per case (bar, line, heatmap, scatter, map, Sankey, treemap) with rationale captions
- **Story** - stakeholders, analytics questions, business decisions
- **Analytics Explain** - data engineering, cloud architecture, visualization purpose
- **Data Lineage** - raw source → ETL → warehouse mapping and sample SQL per chart
- **ERD** - entity-relationship diagrams for staging and star-schema layers

Chart data is loaded via `GET /api/<case_key>/dashboard` (see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)).

## Project structure

```
demo/
├── app.py                 # Run the server
├── config.py              # Paths, case metadata, pipeline steps
├── requirements.txt
├── etl/                   # Build SQLite warehouse from ../data/
│   └── build_all.py       # Schema init, 5 loaders, copy plotly + mermaid JS
├── db/schema.sql          # Star schema (fact_events, dim_*)
├── docs/
│   ├── ARCHITECTURE.md    # Technical overview (students)
│   └── DEMO_GUIDE.md      # Instructor lecture script (not shown in app UI)
├── app/
│   ├── routes/            # Flask blueprints
│   ├── services/          # KPI/chart logic, content loaders
│   ├── content/           # YAML - stories, lineage, ERD, chart guide, bad charts
│   │   └── layout_guides/snippets/  # before/after .py examples per principle
│   ├── templates/
│   └── static/            # CSS, JS (plotly.min.js, mermaid.min.js from ETL)
└── data/
    ├── datasaurus.csv     # Visual literacy page (offline copy)
    └── warehouse/         # analytics.db (gitignored)
```

## Cloud simulation (Level 1)

| Layer | Location |
|-------|----------|
| Data Lake | `../data/*.csv`, `case_study_cloud_analytics.sql` |
| ETL | `etl/01_talent_market.py` … `05_housing.py` |
| Warehouse | `data/warehouse/analytics.db` |
| Analytics | `app/services/cases/` |
| Visualization | Jinja templates + Plotly in the browser |

## Student exercise: Parquet + DuckDB

Scaffold for project work and Module 4 bin-summarize visualization:

| File | Purpose |
|------|---------|
| [exercises/duckdb_parquet.qmd](exercises/duckdb_parquet.qmd) | Quarto notebook — CSV → Parquet → DuckDB SQL → chart summaries |
| [exercises/build_parquet_mart.py](exercises/build_parquet_mart.py) | Build sample marts in `data/marts/` from course CSVs |
| [exercises/sql/02_insurance_benchmark.sql](exercises/sql/02_insurance_benchmark.sql) | Example SQL file teams can copy into their repos |

```bash
pip install -r requirements.txt
python exercises/build_parquet_mart.py
quarto render exercises/duckdb_parquet.qmd
```

Generated Parquet files in `data/marts/` are gitignored.

## Documentation

- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** - data model, API, content files, request flow
- **[docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md)** - instructor-only walkthrough (Module 4 Lecture 2 script + optional dashboard session; kept out of the app UI)

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `Warehouse database not found` | Run `python etl/build_all.py` |
| Charts blank | Confirm `app/static/js/plotly.min.js` exists (created by ETL) |
| ERD tab empty / diagrams not rendering | Confirm `app/static/js/mermaid.min.js` exists (created by ETL) |
| Missing CSV | Clone the full repo including the `data/` folder |
| Filter shows no data | Clear filters and click **Apply Filters** again |
