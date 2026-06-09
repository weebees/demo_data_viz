from flask import Blueprint, abort, jsonify, request

from config import LIVE_CASE_KEYS
from app.services.database import get_connection
from app.services.filters import parse_filters
from app.services.case_registry import get_handler

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/<case_key>/dashboard")
def dashboard_data(case_key):
    if case_key not in LIVE_CASE_KEYS:
        abort(404)
    handler = get_handler(case_key)
    if not handler:
        abort(404)

    filters = parse_filters(request)
    conn = get_connection()
    try:
        kpis = handler.get_kpis(conn, filters)
        charts = handler.get_charts(conn, filters)
        options = handler.get_filter_options(conn)
        drilldown = handler.get_drilldown_levels(conn, filters)
    finally:
        conn.close()

    return jsonify({
        "kpis": kpis,
        "charts": charts,
        "filter_options": options,
        "drilldown": drilldown,
    })
