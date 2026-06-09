"""Load case study YAML content."""
from pathlib import Path

import yaml

from config import CONTENT_DIR


def load_case_content(case_key: str) -> dict:
    path = CONTENT_DIR / f"{case_key}.yaml"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
