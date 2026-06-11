from flask import Blueprint, jsonify, render_template

from app.services.big_data_viz import get_pitfall_demos, load_big_data_viz_page

bp = Blueprint("big_data_viz", __name__)


@bp.route("/viz-for-big-data")
def big_data_viz_page():
    page = load_big_data_viz_page()
    return render_template("big_data_viz.html", page=page)


@bp.route("/api/big-data-viz/demos/<pitfall_id>")
def pitfall_demos_api(pitfall_id):
    return jsonify(get_pitfall_demos(pitfall_id))
