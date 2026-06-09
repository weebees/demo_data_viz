from flask import Blueprint, render_template

from app.services.chart_guide import load_chart_guide_page

bp = Blueprint("chart_guide", __name__)


@bp.route("/chart-guide")
def chart_guide_page():
    guide = load_chart_guide_page()
    return render_template("chart_guide.html", guide=guide)
