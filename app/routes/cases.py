from flask import Blueprint, render_template

from config import CASE_STUDIES

bp = Blueprint("cases", __name__)


@bp.route("/cases")
def cases():
    return render_template(
        "cases.html",
        cases=CASE_STUDIES,
    )
