"""Load ERD metadata for case study dashboards."""
from pathlib import Path

import yaml

from config import CONTENT_DIR

ERD_DIR = CONTENT_DIR / "erd"


def load_erd(case_key: str) -> dict:
    path = ERD_DIR / f"{case_key}.yaml"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
