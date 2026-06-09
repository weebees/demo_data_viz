"""Application configuration and paths."""
from pathlib import Path

DEMO_ROOT = Path(__file__).resolve().parent
REPO_ROOT = DEMO_ROOT.parent
REPO_DATA = REPO_ROOT / "data"
WAREHOUSE_DIR = DEMO_ROOT / "data" / "warehouse"
WAREHOUSE_DB = WAREHOUSE_DIR / "analytics.db"
APP_DIR = DEMO_ROOT / "app"
CONTENT_DIR = APP_DIR / "content"
TEMPLATES_DIR = APP_DIR / "templates"
STATIC_DIR = APP_DIR / "static"

REGION_MAP = {
    "California": "West",
    "Washington": "West",
    "Colorado": "West",
    "Texas": "South",
    "Tennessee": "South",
    "Illinois": "Midwest",
    "Missouri": "Midwest",
    "New York": "Northeast",
    "Massachusetts": "Northeast",
    "District of Columbia": "South",
}

CASE_STUDIES = [
    {
        "key": "talent_market",
        "title": "Talent Market Intelligence",
        "subtitle": "Job postings, remote hiring, and metro salaries",
        "status": "live",
        "icon": "briefcase",
    },
    {
        "key": "bike_share",
        "title": "Bike Share Utilization",
        "subtitle": "Demand patterns and peak-hour operations",
        "status": "live",
        "icon": "bike",
    },
    {
        "key": "insurance",
        "title": "Insurance Pricing Analytics",
        "subtitle": "Cost drivers and regional risk segments",
        "status": "live",
        "icon": "shield",
    },
    {
        "key": "labor_market",
        "title": "Labor Market Pulse",
        "subtitle": "Job openings vs unemployment trends",
        "status": "live",
        "icon": "chart",
    },
    {
        "key": "housing",
        "title": "Housing Market Valuation",
        "subtitle": "Price drivers and neighborhood mix",
        "status": "live",
        "icon": "home",
    },
    {
        "key": "airline",
        "title": "Airline Delay Analytics",
        "subtitle": "Operational delays and airport bottlenecks",
        "status": "coming_soon",
        "icon": "plane",
    },
    {
        "key": "fraud",
        "title": "Banking Fraud Detection",
        "subtitle": "Anomaly patterns in transaction data",
        "status": "coming_soon",
        "icon": "lock",
    },
    {
        "key": "ecommerce",
        "title": "E-Commerce Funnel Analytics",
        "subtitle": "Conversion paths from browse to purchase",
        "status": "coming_soon",
        "icon": "cart",
    },
    {
        "key": "hotel",
        "title": "Hotel Revenue Analytics",
        "subtitle": "Occupancy, ADR, and RevPAR optimization",
        "status": "coming_soon",
        "icon": "bed",
    },
    {
        "key": "supply_chain",
        "title": "Supply Chain Analytics",
        "subtitle": "Inventory flow and fulfillment bottlenecks",
        "status": "coming_soon",
        "icon": "truck",
    },
]

LIVE_CASE_KEYS = {c["key"] for c in CASE_STUDIES if c["status"] == "live"}

PIPELINE_STEPS = [
    {
        "id": "sources",
        "title": "Raw Data Sources",
        "folder": "data/raw (course repo ../data/)",
        "description": "Operational systems export CSV, SQL dumps, and API extracts into the data lake landing zone.",
        "example": "job_postings.sql, capital-bike-sharing-hour.csv",
    },
    {
        "id": "lake",
        "title": "Cloud Data Lake",
        "folder": "data/raw/",
        "description": "Immutable raw files stored cheaply (S3/Blob). Analysts never mutate source files.",
        "example": "Partition by source/date: raw/talent_market/, raw/bike_share/",
    },
    {
        "id": "etl",
        "title": "ETL / ELT",
        "folder": "etl/",
        "description": "Python scripts clean, conform, and load data into a star schema warehouse.",
        "example": "python etl/build_all.py",
    },
    {
        "id": "warehouse",
        "title": "Data Warehouse",
        "folder": "data/warehouse/analytics.db",
        "description": "SQLite mart with fact_events, dim_date, dim_location for BI consumption.",
        "example": "SELECT * FROM fact_events WHERE case_key = 'talent_market'",
    },
    {
        "id": "analytics",
        "title": "Analytics Layer",
        "folder": "app/services/",
        "description": "Semantic KPI logic, aggregations, and chart specifications consumed by the dashboard.",
        "example": "KPI: posting_count, avg_salary with period-over-period change",
    },
    {
        "id": "viz",
        "title": "Visualization",
        "folder": "app/templates/ + static/",
        "description": "Executive dashboards translate metrics into bar, line, map, and flow charts.",
        "example": "Plotly figures with rationale captions for each chart type",
    },
    {
        "id": "decision",
        "title": "Business Decision",
        "folder": "Storytelling panel",
        "description": "Stakeholders act on insights: reallocate resources, adjust pricing, improve scheduling.",
        "example": "Increase remote hiring in high-salary metros",
    },
]
