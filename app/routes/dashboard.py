from flask import Blueprint, abort, render_template

from config import CASE_STUDIES, LIVE_CASE_KEYS
from app.services.content import load_case_content
from app.services.erd import load_erd
from app.services.lineage import load_lineage

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@bp.route("/<case_key>")
def dashboard(case_key):
    if case_key not in LIVE_CASE_KEYS:
        abort(404)
    meta = next(c for c in CASE_STUDIES if c["key"] == case_key)
    content = load_case_content(case_key)
    lineage = load_lineage(case_key)
    erd = load_erd(case_key)
    return render_template(
        "dashboard.html",
        case_key=case_key,
        meta=meta,
        content=content,
        lineage=lineage,
        erd=erd,
    )
