"""Build scoped Parquet marts from course CSVs for the DuckDB exercise.

Run from the demo/ folder:

    python exercises/build_parquet_mart.py

Outputs land in demo/data/marts/ (gitignored).
"""
from __future__ import annotations

import sys
from pathlib import Path

DEMO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DEMO_ROOT))

from config import REPO_DATA  # noqa: E402

MARTS_DIR = DEMO_ROOT / "data" / "marts"

SOURCES = {
    "insurance.parquet": REPO_DATA / "insurance.csv",
    "bike_share_hourly.parquet": REPO_DATA / "capital-bike-sharing-hour.csv",
}


def csv_to_parquet(csv_path: Path, parquet_path: Path) -> dict:
    import pandas as pd

    df = pd.read_csv(csv_path)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(parquet_path, index=False)
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "csv_bytes": csv_path.stat().st_size,
        "parquet_bytes": parquet_path.stat().st_size,
    }


def main() -> None:
    try:
        import pyarrow  # noqa: F401
    except ImportError as exc:
        raise SystemExit("Install pyarrow first: pip install pyarrow") from exc

    print(f"Writing Parquet marts to {MARTS_DIR}")
    for name, csv_path in SOURCES.items():
        if not csv_path.exists():
            print(f"  SKIP {name}: missing source {csv_path}")
            continue
        stats = csv_to_parquet(csv_path, MARTS_DIR / name)
        ratio = stats["parquet_bytes"] / stats["csv_bytes"]
        print(
            f"  OK {name}: {stats['rows']:,} rows, "
            f"CSV {stats['csv_bytes']:,} B -> Parquet {stats['parquet_bytes']:,} B "
            f"({ratio:.0%} of CSV size)"
        )


if __name__ == "__main__":
    main()
