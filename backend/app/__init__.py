"""
GALXY E-Commerce Customization Platform
Application Factory
"""

from flask import Flask


def create_app(config: dict = None) -> Flask:
    """
    Create and configure an instance of the Flask application.
    Registers the configurator module blueprints.
    """
    app = Flask(__name__)
    if config:
        app.config.update(config)

    try:
        from app.routes.configurator_routes import configurator_bp
    except ImportError:
        from backend.app.routes.configurator_routes import configurator_bp

    app.register_blueprint(configurator_bp)
    return app
