from flask import Blueprint, jsonify, render_template, request

from app.services.visual_literacy import get_anscombe_payload, get_datasaurus_payload

bp = Blueprint("visual_literacy", __name__)


@bp.route("/visual-literacy")
def visual_literacy_page():
    return render_template("visual_literacy.html")


@bp.route("/api/visual-literacy/anscombe")
def anscombe_api():
    return jsonify(get_anscombe_payload())


@bp.route("/api/visual-literacy/datasaurus")
def datasaurus_api():
    dataset = request.args.get("dataset", "").strip() or None
    return jsonify(get_datasaurus_payload(dataset))
