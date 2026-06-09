# Architecture

```mermaid
flowchart LR
  A[Raw CSV/SQL\n../data/] --> B[ETL Scripts\netl/]
  B --> C[(SQLite Warehouse\ndata/warehouse/)]
  C --> D[Flask Services\napp/services/]
  D --> E[Plotly JSON API\n/api/case/dashboard]
  E --> F[Jinja Dashboard\napp/templates/]
  F --> G[Business Decisions\nStory tabs]
```

## Data model

- **dim_date** — calendar attributes for filtering and trends
- **dim_location** — country → region → state → city hierarchy
- **fact_events** — generic events with case_key, metrics, and JSON attributes

Case-specific tables (e.g. `job_postings` for Talent Market) remain in the warehouse for rich SQL demos aligned with M02.

## API

`GET /api/<case_key>/dashboard?date_from=&date_to=&region=&category=&department=&location_level=&location_value=`

Returns JSON: `{ kpis, charts, filter_options, drilldown }`

Each chart includes `type`, `rationale`, `decision`, and Plotly `figure` spec.

## Offline operation

- No CDN dependencies after `pip install` + `etl/build_all.py`
- `plotly.min.js` copied from the installed plotly package into `app/static/js/`
