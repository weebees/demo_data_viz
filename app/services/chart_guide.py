"""Chart catalog and chart-type guidance for dashboard teaching tabs."""
from pathlib import Path

import yaml

from config import CASE_STUDIES, CONTENT_DIR, LIVE_CASE_KEYS
from app.services.lineage import load_lineage

CHART_TYPES_PATH = CONTENT_DIR / "chart_types.yaml"
CHART_RATIONALE_PATH = CONTENT_DIR / "chart_rationale.yaml"


def _load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_chart_types() -> dict:
    return _load_yaml(CHART_TYPES_PATH)


def load_chart_rationale(case_key: str) -> dict:
    data = _load_yaml(CHART_RATIONALE_PATH)
    return data.get(case_key, {}) or {}


def _types_by_name(types_doc: dict) -> dict:
    return {t["name"]: t for t in types_doc.get("types", [])}


def _enrich_chart(viz: dict, rationale_map: dict, types_by_name: dict) -> dict:
    meta = rationale_map.get(viz.get("chart_id"), {})
    chart_type = viz.get("chart_type", "")
    return {
        **viz,
        "rationale": meta.get("rationale", ""),
        "decision": meta.get("decision", ""),
        "type_info": types_by_name.get(chart_type, {}),
    }


def load_chart_guide_page() -> dict:
    """Global chart guide for the top-level /chart-guide page."""
    types_doc = load_chart_types()
    types_by_name = _types_by_name(types_doc)
    all_types = sorted(
        types_doc.get("types", []),
        key=lambda t: t.get("order", 99),
    )

    case_sections = []
    all_demo_charts = []
    for key in LIVE_CASE_KEYS:
        meta = next(c for c in CASE_STUDIES if c["key"] == key)
        rationale_map = load_chart_rationale(key)
        charts = [
            _enrich_chart(v, rationale_map, types_by_name)
            for v in load_lineage(key).get("visualizations", [])
        ]
        case_sections.append(
            {
                "case_key": key,
                "case_title": meta["title"],
                "case_subtitle": meta.get("subtitle", ""),
                "charts": charts,
            }
        )
        for chart in charts:
            all_demo_charts.append(
                {
                    "case_key": key,
                    "case_title": meta["title"],
                    "chart_id": chart.get("chart_id"),
                    "title": chart.get("title"),
                    "chart_type": chart.get("chart_type"),
                }
            )

    return {
        "intro": types_doc.get("intro", ""),
        "all_types": all_types,
        "case_sections": case_sections,
        "all_demo_charts": all_demo_charts,
        "chart_count": len(all_demo_charts),
        "type_count": len(all_types),
    }
