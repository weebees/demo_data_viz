# Cloud Analytics Visualization Demo



Teaching MVP for **AD688 Web Analytics** — an offline Flask dashboard demonstrating the analytics lifecycle from raw data to executive visualizations.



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



Open **http://127.0.0.1:5000** (works fully offline after setup).



## Prerequisites



- Python 3.10+

- Course datasets in `../data/` (included in AD688-Web-Analytics repo)



## Pages



| Route | Description |

|-------|-------------|

| `/` | Home — lifecycle overview |

| `/pipeline` | Clickable 7-step cloud analytics workflow |

| `/cases` | Case study explorer (5 live + 5 coming soon) |

| `/dashboard/<case_key>` | Executive dashboard (Story, Analytics, Data Lineage tabs) |
| `/visual-literacy` | Anscombe's Quartet & Datasaurus Dozen — aggregates vs plots |



**Live cases:** `talent_market`, `bike_share`, `insurance`, `labor_market`, `housing`



## Demo guide (instructors)



Step-by-step lecture script, per-case teaching notes, and troubleshooting:



**[docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md)**



## Project structure



```

demo/

├── app.py              # Run the server

├── config.py           # Paths, case metadata

├── etl/                # Build SQLite warehouse from ../data/

├── db/schema.sql       # Star schema (fact_events, dim_*)

├── docs/

│   ├── DEMO_GUIDE.md   # How to demo this app (instructor)

│   └── ARCHITECTURE.md

├── app/

│   ├── routes/         # Flask blueprints

│   ├── services/       # KPI + chart logic per case

│   ├── content/        # Storytelling + lineage YAML

│   ├── templates/

│   └── static/         # CSS, JS, plotly.min.js (generated)

└── data/warehouse/     # analytics.db (gitignored)

```



## Cloud simulation (Level 1)



| Layer | Location |

|-------|----------|

| Data Lake | `../data/*.csv`, `case_study_cloud_analytics.sql` |

| ETL | `etl/*.py` |

| Warehouse | `data/warehouse/analytics.db` |

| Analytics | `app/services/cases/` |

| Visualization | `app/templates/`, Plotly charts |



## Stretch features (tooltips only)



The UI includes disabled controls describing where these would integrate:



- AI-generated insight summaries

- Natural language dashboard querying

- Anomaly detection on time series

- What-if scenario sliders



## Troubleshooting



| Issue | Fix |

|-------|-----|

| `Warehouse database not found` | Run `python etl/build_all.py` |

| Charts blank | Ensure `app/static/js/plotly.min.js` exists (created by ETL) |

| Missing CSV | Confirm you cloned full repo with `data/` folder |



See also [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md) for in-class troubleshooting.


