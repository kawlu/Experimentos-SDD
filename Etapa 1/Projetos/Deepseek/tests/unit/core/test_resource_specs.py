"""Metadados por recurso."""

from __future__ import annotations

import pytest

from gitwrapper import ResourceType, SortOption
from gitwrapper.services.resource_specs import RESOURCE_SPECS, get_spec


@pytest.mark.parametrize(
    ("resource", "endpoint"),
    [
        (ResourceType.REPOSITORIES, "/search/repositories"),
        (ResourceType.CODE, "/search/code"),
        (ResourceType.COMMITS, "/search/commits"),
        (ResourceType.ISSUES, "/search/issues"),
        (ResourceType.PULL_REQUESTS, "/search/issues"),
        (ResourceType.LABELS, "/search/labels"),
        (ResourceType.TOPICS, "/search/topics"),
        (ResourceType.USERS, "/search/users"),
    ],
)
def test_endpoints(resource: ResourceType, endpoint: str) -> None:
    assert get_spec(resource).endpoint == endpoint


def test_all_resources_have_specs() -> None:
    assert set(RESOURCE_SPECS) == set(ResourceType)


def test_repository_sorts() -> None:
    assert set(get_spec(ResourceType.REPOSITORIES).sorts) == {
        SortOption.STARS,
        SortOption.FORKS,
        SortOption.HELP_WANTED_ISSUES,
        SortOption.UPDATED,
    }


def test_code_only_supports_indexed() -> None:
    assert get_spec(ResourceType.CODE).sorts == (SortOption.INDEXED,)


def test_pull_requests_use_is_pr_qualifier() -> None:
    spec = get_spec(ResourceType.PULL_REQUESTS)
    assert spec.qualifier == "is:pr"
    assert spec.sorts == get_spec(ResourceType.ISSUES).sorts


def test_users_sorts() -> None:
    assert set(get_spec(ResourceType.USERS).sorts) == {
        SortOption.FOLLOWERS,
        SortOption.REPOSITORIES,
        SortOption.JOINED,
    }
