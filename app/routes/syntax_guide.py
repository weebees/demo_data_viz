from flask import Blueprint, jsonify, render_template

from app.services.syntax_guide import get_topic_demo, load_syntax_guide_page

bp = Blueprint("syntax_guide", __name__)


@bp.route("/syntax-guide")
def syntax_guide_page():
    page = load_syntax_guide_page()
    return render_template("syntax_guide.html", page=page)


@bp.route("/api/syntax-guide/demos/<topic_id>")
def topic_demo_api(topic_id):
    return jsonify(get_topic_demo(topic_id))
