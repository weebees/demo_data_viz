from flask import Blueprint, render_template

from config import PIPELINE_STEPS

bp = Blueprint("pipeline", __name__)


@bp.route("/pipeline")
def pipeline():
    return render_template(
        "pipeline.html",
        steps=PIPELINE_STEPS,
    )
