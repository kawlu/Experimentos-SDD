"""Conversão de ``SearchResult`` em JSON de apresentação."""

from __future__ import annotations

import math
from typing import Any

from gitwrapper import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    SearchItem,
    SearchResult,
    TopicItem,
    UserItem,
)

from gitwrapper_web.services.search_service import PER_PAGE

MAX_RESULTS = 1000


def total_pages(total: int) -> int:
    """``0`` quando não há resultados; senão ``ceil(min(total, 1000) / 5)``."""
    if total <= 0:
        return 0
    return math.ceil(min(total, MAX_RESULTS) / PER_PAGE)


def _item_view(item: SearchItem) -> dict[str, Any]:
    view: dict[str, Any] = {
        "id": item.id,
        "title": item.title,
        "url": str(item.url),
        "kind": item.kind.value,
        "subtitle": None,
        "description": None,
        "meta": [],
        "state": None,
        "avatar_url": None,
    }

    if isinstance(item, RepositoryItem):
        view["subtitle"] = item.full_name
        view["description"] = item.description
        meta = [f"stars: {item.stars}", f"forks: {item.forks}"]
        if item.language:
            meta.append(f"language: {item.language}")
        view["meta"] = meta
    elif isinstance(item, CodeItem):
        view["subtitle"] = f"{item.repository_full_name}/{item.path}"
    elif isinstance(item, CommitItem):
        view["subtitle"] = item.repository_full_name
        view["description"] = item.message
        if item.author_login:
            view["meta"] = [f"author: {item.author_login}"]
    elif isinstance(item, IssueItem):
        view["subtitle"] = f"{item.repository_full_name}#{item.number}"
        view["state"] = item.state
        view["meta"] = list(item.labels)
    elif isinstance(item, LabelItem):
        view["subtitle"] = item.repository_full_name
        view["description"] = item.description
        if item.color:
            view["meta"] = [f"color: {item.color}"]
    elif isinstance(item, TopicItem):
        view["subtitle"] = item.display_name
        view["description"] = item.description
    elif isinstance(item, UserItem):
        view["subtitle"] = item.login
        view["avatar_url"] = str(item.avatar_url) if item.avatar_url else None
        if item.type:
            view["meta"] = [item.type]

    return view


def serialize_result(result: SearchResult) -> dict[str, Any]:
    """Serializa ``SearchResult`` no contrato de ``/api/search``."""
    return {
        "total": result.total,
        "incomplete": result.incomplete,
        "page": result.page,
        "per_page": PER_PAGE,
        "total_pages": total_pages(result.total),
        "resource": result.resource.value,
        "items": [_item_view(item) for item in result.items],
    }
