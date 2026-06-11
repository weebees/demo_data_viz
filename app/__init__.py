"""Flask application factory."""
from flask import Flask

from config import STATIC_DIR, TEMPLATES_DIR


def create_app():
    app = Flask(
        __name__,
        template_folder=str(TEMPLATES_DIR),
        static_folder=str(STATIC_DIR),
    )
    app.config["JSON_SORT_KEYS"] = False

    from app.routes.home import bp as home_bp
    from app.routes.pipeline import bp as pipeline_bp
    from app.routes.cases import bp as cases_bp
    from app.routes.dashboard import bp as dashboard_bp
    from app.routes.bad_charts import bp as bad_charts_bp
    from app.routes.chart_guide import bp as chart_guide_bp
    from app.routes.visual_literacy import bp as visual_literacy_bp
    from app.routes.layout_guides import bp as layout_guides_bp
    from app.routes.syntax_guide import bp as syntax_guide_bp
    from app.routes.big_data_viz import bp as big_data_viz_bp
    from app.routes.api import bp as api_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(pipeline_bp)
    app.register_blueprint(cases_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(chart_guide_bp)
    app.register_blueprint(bad_charts_bp)
    app.register_blueprint(visual_literacy_bp)
    app.register_blueprint(layout_guides_bp)
    app.register_blueprint(syntax_guide_bp)
    app.register_blueprint(big_data_viz_bp)
    app.register_blueprint(api_bp)

    return app
