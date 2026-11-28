"""Factory da aplicação Flask."""

from __future__ import annotations

from flask import Flask

from gitwrapper_web.routes.api import api_bp
from gitwrapper_web.routes.pages import pages_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    return app
