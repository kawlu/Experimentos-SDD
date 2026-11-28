import os

from dotenv import load_dotenv
from flask import Flask

from gitwrapper.client import GitWrapperClient


def create_app(client: GitWrapperClient | None = None) -> Flask:
    load_dotenv()
    app = Flask(__name__)
    app.config.update(
        GITHUB_SEARCH_NAVIGATION_LIMIT=int(os.getenv("GITHUB_SEARCH_NAVIGATION_LIMIT", "1000")),
        JSON_SORT_KEYS=False,
    )
    app.extensions["gitwrapper_client"] = client or GitWrapperClient()

    from web.routes import register_routes
    register_routes(app)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "8000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    )
