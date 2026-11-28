from flask import Flask, jsonify, render_template, request, current_app, send_from_directory
from pydantic import ValidationError as PydanticValidationError

from gitwrapper.exceptions import (
    AuthenticationRequiredError,
    CommunicationError,
    GitWrapperError,
    InvalidCredentialsError,
    InvalidResponseError,
    InvalidSearchSyntaxError,
    PermissionDeniedError,
    RateLimitError,
    ServiceUnavailableError,
    TimeoutError,
    ValidationError,
)
from gitwrapper.models.query import SearchQuery


ERROR_MAP = {
    ValidationError: "validation",
    InvalidSearchSyntaxError: "invalid_syntax",
    AuthenticationRequiredError: "authentication_required",
    InvalidCredentialsError: "invalid_credentials",
    PermissionDeniedError: "permission_denied",
    RateLimitError: "rate_limit",
    TimeoutError: "timeout",
    CommunicationError: "communication",
    ServiceUnavailableError: "service_unavailable",
    InvalidResponseError: "invalid_response",
}


def _error_state(exc: GitWrapperError) -> str:
    for cls, state in ERROR_MAP.items():
        if isinstance(exc, cls):
            return state
    return "communication"


def register_routes(app: Flask) -> None:
    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/i18n/<filename>")
    def locale_file(filename: str):
        if filename not in {"pt-BR.json", "en-US.json"}:
            return jsonify({"error": "not_found"}), 404
        return send_from_directory(app.root_path + "/i18n", filename)

    @app.post("/api/search")
    def api_search():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "validation"}), 400
        try:
            page = int(data.get("page", 1))
            requested_per_page = int(data.get("per_page", 5))
            per_page = min(max(requested_per_page, 1), 5)
            query = SearchQuery(
                term=data.get("term", ""),
                category=data.get("category", "repositories"),
                page=page,
                per_page=per_page,
            )
        except (PydanticValidationError, TypeError, ValueError):
            return jsonify({"error": "validation"}), 400

        client = current_app.extensions["gitwrapper_client"]
        try:
            result = client.search(query)
        except GitWrapperError as exc:
            return jsonify({"error": _error_state(exc)}), 200

        limit = int(current_app.config.get("GITHUB_SEARCH_NAVIGATION_LIMIT", 1000))
        last = min(result.total_count, limit)
        return jsonify({
            "items": [item.model_dump(mode="json") for item in result.items],
            "total_count": result.total_count,
            "incomplete_results": result.incomplete_results,
            "page": result.page,
            "per_page": result.per_page,
            "last_navigable_item": last,
        })
