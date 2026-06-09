"""Load data lineage metadata for dashboard visualizations."""
from pathlib import Path

import yaml

from config import CONTENT_DIR

LINEAGE_DIR = CONTENT_DIR / "lineage"


def load_lineage(case_key: str) -> dict:
    path = LINEAGE_DIR / f"{case_key}.yaml"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
