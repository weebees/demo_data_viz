from flask import Blueprint, jsonify, render_template

from app.services.bad_charts import get_bad_charts_payload

bp = Blueprint("bad_charts", __name__)


@bp.route("/look-at-these-charts")
def bad_charts_page():
    return render_template("bad_charts.html")


@bp.route("/api/bad-charts")
def bad_charts_api():
    return jsonify(get_bad_charts_payload())
