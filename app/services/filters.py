"""Parse dashboard filter query parameters."""
from flask import Request


def parse_filters(req: Request) -> dict:
    return {
        "date_from": req.args.get("date_from", "").strip() or None,
        "date_to": req.args.get("date_to", "").strip() or None,
        "region": req.args.get("region", "").strip() or None,
        "category": req.args.get("category", "").strip() or None,
        "department": req.args.get("department", "").strip() or None,
        "location_level": req.args.get("location_level", "state").strip(),
        "location_value": req.args.get("location_value", "").strip() or None,
    }


def filter_options_from_lists(regions, categories, departments, date_range=None):
    opts = {
        "regions": [""] + sorted({r for r in regions if r}),
        "categories": [""] + sorted({c for c in categories if c}),
        "departments": [""] + sorted({d for d in departments if d}),
    }
    if date_range:
        opts["date_min"], opts["date_max"] = date_range
    return opts
