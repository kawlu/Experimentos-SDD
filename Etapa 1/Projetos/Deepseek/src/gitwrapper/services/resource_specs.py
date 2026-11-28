"""Metadados por recurso de pesquisa (endpoint, sorts permitidos, parser)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from gitwrapper.enums import ResourceType, SortOption
from gitwrapper.models.items import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    SearchItem,
    TopicItem,
    UserItem,
)

_ISSUE_SORTS = [
    SortOption.COMMENTS,
    SortOption.REACTIONS,
    SortOption.REACTIONS_PLUS_ONE,
    SortOption.REACTIONS_MINUS_ONE,
    SortOption.REACTIONS_SMILE,
    SortOption.REACTIONS_THINKING_FACE,
    SortOption.REACTIONS_HEART,
    SortOption.REACTIONS_TADA,
    SortOption.INTERACTIONS,
    SortOption.CREATED,
    SortOption.UPDATED,
]


@dataclass(frozen=True)
class ResourceSpec:
    """Metadados de um recurso pesquisável."""

    resource: ResourceType
    endpoint: str
    sorts: tuple[SortOption, ...]
    parser: Callable[[dict[str, Any]], SearchItem]
    qualifier: str | None = None


def _parse_pull_request(payload: dict[str, Any]) -> SearchItem:
    return IssueItem.from_payload(payload, kind=ResourceType.PULL_REQUESTS)


RESOURCE_SPECS: dict[ResourceType, ResourceSpec] = {
    ResourceType.REPOSITORIES: ResourceSpec(
        resource=ResourceType.REPOSITORIES,
        endpoint="/search/repositories",
        sorts=(
            SortOption.STARS,
            SortOption.FORKS,
            SortOption.HELP_WANTED_ISSUES,
            SortOption.UPDATED,
        ),
        parser=RepositoryItem.from_payload,
    ),
    ResourceType.CODE: ResourceSpec(
        resource=ResourceType.CODE,
        endpoint="/search/code",
        sorts=(SortOption.INDEXED,),
        parser=CodeItem.from_payload,
    ),
    ResourceType.COMMITS: ResourceSpec(
        resource=ResourceType.COMMITS,
        endpoint="/search/commits",
        sorts=(SortOption.AUTHOR_DATE, SortOption.COMMITTER_DATE),
        parser=CommitItem.from_payload,
    ),
    ResourceType.ISSUES: ResourceSpec(
        resource=ResourceType.ISSUES,
        endpoint="/search/issues",
        sorts=tuple(_ISSUE_SORTS),
        parser=IssueItem.from_payload,
    ),
    ResourceType.PULL_REQUESTS: ResourceSpec(
        resource=ResourceType.PULL_REQUESTS,
        endpoint="/search/issues",
        sorts=tuple(_ISSUE_SORTS),
        parser=_parse_pull_request,
        qualifier="is:pr",
    ),
    ResourceType.LABELS: ResourceSpec(
        resource=ResourceType.LABELS,
        endpoint="/search/labels",
        sorts=(SortOption.CREATED, SortOption.UPDATED),
        parser=LabelItem.from_payload,
    ),
    ResourceType.TOPICS: ResourceSpec(
        resource=ResourceType.TOPICS,
        endpoint="/search/topics",
        sorts=(SortOption.CREATED, SortOption.UPDATED),
        parser=TopicItem.from_payload,
    ),
    ResourceType.USERS: ResourceSpec(
        resource=ResourceType.USERS,
        endpoint="/search/users",
        sorts=(SortOption.FOLLOWERS, SortOption.REPOSITORIES, SortOption.JOINED),
        parser=UserItem.from_payload,
    ),
}


def get_spec(resource: ResourceType) -> ResourceSpec:
    return RESOURCE_SPECS[resource]
