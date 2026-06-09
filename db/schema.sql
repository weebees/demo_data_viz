-- Universal star schema for AD688 Cloud Analytics Demo
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_date (
    date_id   INTEGER PRIMARY KEY,
    date      TEXT NOT NULL UNIQUE,
    year      INTEGER,
    quarter   INTEGER,
    month     INTEGER,
    week      INTEGER
);

CREATE TABLE IF NOT EXISTS dim_location (
    location_id INTEGER PRIMARY KEY,
    country     TEXT DEFAULT 'US',
    region      TEXT,
    state       TEXT,
    city        TEXT
);

CREATE TABLE IF NOT EXISTS fact_events (
    event_id    INTEGER PRIMARY KEY,
    case_key    TEXT NOT NULL,
    date_id     INTEGER REFERENCES dim_date(date_id),
    location_id INTEGER REFERENCES dim_location(location_id),
    category    TEXT,
    department  TEXT,
    metric_1    REAL,
    metric_2    REAL,
    metric_3    REAL,
    attrs_json  TEXT
);

CREATE INDEX IF NOT EXISTS idx_fact_case ON fact_events(case_key);
CREATE INDEX IF NOT EXISTS idx_fact_date ON fact_events(date_id);
CREATE INDEX IF NOT EXISTS idx_fact_location ON fact_events(location_id);
