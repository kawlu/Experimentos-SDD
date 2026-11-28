"""Endpoint JSON interno ``/api/search``."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, Response, current_app, jsonify, request

from gitwrapper import GitWrapperError, ResourceType
from gitwrapper_web.error_codes import error_response, map_exception
from gitwrapper_web.serializers import serialize_result
from gitwrapper_web.services.search_service import SearchRequestParams, run_search

api_bp = Blueprint("api", __name__)


def _json(payload: dict[str, Any], status: int = 200) -> Response:
    response = jsonify(payload)
    response.status_code = status
    response.headers["Content-Type"] = "application/json; charset=utf-8"
    response.headers["Cache-Control"] = "no-store"
    return response


@api_bp.get("/api/search")
def search() -> Response:
    term = request.args.get("q", "")
    raw_type = request.args.get("type", ResourceType.REPOSITORIES.value)
    try:
        resource = ResourceType(raw_type)
    except ValueError:
        payload, status = error_response("invalid_resource", 400)
        return _json(payload, status)

    raw_page = request.args.get("page", "1")
    try:
        page = int(raw_page)
    except (TypeError, ValueError):
        payload, status = error_response("invalid_parameter", 400)
        return _json(payload, status)

    params = SearchRequestParams(
        term=term,
        resource=resource,
        page=page,
        sort=request.args.get("sort") or None,
        order=request.args.get("order") or None,
    )

    client = current_app.config.get("GITWRAPPER_CLIENT")
    try:
        result = run_search(params, client)
    except GitWrapperError as exc:
        payload, status = map_exception(exc)
        return _json(payload, status)

    return _json(serialize_result(result))
