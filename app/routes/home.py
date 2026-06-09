from flask import Blueprint, render_template

from config import CASE_STUDIES, PIPELINE_STEPS

bp = Blueprint("home", __name__)


@bp.route("/")
def index():
    live = [c for c in CASE_STUDIES if c["status"] == "live"]
    return render_template(
        "home.html",
        cases=live,
        pipeline_steps=PIPELINE_STEPS,
    )
