from flask import Blueprint, jsonify, render_template

from app.services.layout_guides import (
    get_color_contrast_demo,
    get_principle_demos,
    load_layout_guides_page,
)

bp = Blueprint("layout_guides", __name__)


@bp.route("/layout-guides")
def layout_guides_page():
    page = load_layout_guides_page()
    return render_template("layout_guides.html", page=page)


@bp.route("/api/layout-guides/color-contrast")
def color_contrast_api():
    return jsonify(get_color_contrast_demo())


@bp.route("/api/layout-guides/demos/<principle_id>")
def principle_demos_api(principle_id):
    return jsonify(get_principle_demos(principle_id))
