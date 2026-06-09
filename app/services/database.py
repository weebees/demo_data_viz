"""SQLite connection helpers."""
import sqlite3
from contextlib import contextmanager

from config import WAREHOUSE_DB


def get_connection():
    if not WAREHOUSE_DB.exists():
        raise FileNotFoundError(
            f"Warehouse database not found at {WAREHOUSE_DB}. "
            "Run: python etl/build_all.py"
        )
    conn = sqlite3.connect(WAREHOUSE_DB)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db_cursor():
    conn = get_connection()
    try:
        yield conn.cursor()
        conn.commit()
    finally:
        conn.close()
