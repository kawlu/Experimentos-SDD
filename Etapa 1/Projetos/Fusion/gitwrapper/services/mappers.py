from typing import Any

from gitwrapper.exceptions import InvalidResponseError
from gitwrapper.models.items import (
    CodeItem,
    CommitItem,
    IssuePullRequestItem,
    LabelItem,
    RepositoryItem,
    TopicItem,
    UserItem,
)
from gitwrapper.models.query import SearchCategory
from gitwrapper.models.responses import SearchResult


def _required(mapping: dict, *keys: str) -> Any:
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    raise InvalidResponseError("The GitHub response is missing required fields")


def repository_name(raw: dict) -> str:
    return str(_required(raw, "full_name"))


def map_search_response(payload: dict, category: SearchCategory, page: int, per_page: int) -> SearchResult:
    if not isinstance(payload, dict):
        raise InvalidResponseError("The GitHub response is incompatible")
    if "items" not in payload or not isinstance(payload["items"], list):
        raise InvalidResponseError("The GitHub response is missing search items")
    total = payload.get("total_count")
    incomplete = payload.get("incomplete_results")
    if not isinstance(total, int) or isinstance(total, bool):
        raise InvalidResponseError("The GitHub response has an incompatible total")
    if not isinstance(incomplete, bool):
        raise InvalidResponseError("The GitHub response has an incompatible completeness state")

    mappers = {
        SearchCategory.repositories: map_repository,
        SearchCategory.code: map_code,
        SearchCategory.commits: map_commit,
        SearchCategory.issues_pull_requests: map_issue_or_pr,
        SearchCategory.labels: map_label,
        SearchCategory.topics: map_topic,
        SearchCategory.users: map_user,
    }
    items = [mappers[category](raw) for raw in payload["items"]]
    return SearchResult(
        items=items,
        total_count=total,
        incomplete_results=incomplete,
        page=page,
        per_page=per_page,
    )


def map_repository(raw: dict) -> RepositoryItem:
    if not isinstance(raw, dict):
        raise InvalidResponseError("The GitHub response contains an incompatible item")
    identifier = _required(raw, "id")
    full_name = str(_required(raw, "full_name"))
    html_url = str(_required(raw, "html_url"))
    public_attributes = {
        key: raw[key] for key in (
            "stargazers_count", "forks_count", "open_issues_count",
            "language", "license", "visibility", "private",
        ) if key in raw
    }
    return RepositoryItem(
        id=identifier,
        name_or_title=full_name,
        url=html_url,
        category=SearchCategory.repositories,
        full_name=full_name,
        description=raw.get("description"),
        html_url=html_url,
        public_attributes=public_attributes,
    )


def map_code(raw: dict) -> CodeItem:
    name = str(_required(raw, "name"))
    path = str(_required(raw, "path"))
    repo = raw.get("repository")
    if not isinstance(repo, dict):
        raise InvalidResponseError("The GitHub response is missing code repository data")
    return CodeItem(
        id=raw.get("sha"),
        name_or_title=name,
        url=str(_required(raw, "html_url")),
        category=SearchCategory.code,
        name=name,
        path=path,
        repository_full_name=str(_required(repo, "full_name")),
        html_url=str(_required(raw, "html_url")),
    )


def map_commit(raw: dict) -> CommitItem:
    sha = str(_required(raw, "sha"))
    nested = raw.get("commit")
    if not isinstance(nested, dict):
        raise InvalidResponseError("The GitHub response is missing commit details")
    message = str(_required(nested, "message"))
    repo = raw.get("repository")
    if not isinstance(repo, dict):
        raise InvalidResponseError("The GitHub response is missing commit repository data")
    html_url = str(_required(raw, "html_url"))
    return CommitItem(
        id=sha,
        name_or_title=message.splitlines()[0] if message else message,
        url=html_url,
        category=SearchCategory.commits,
        sha=sha,
        message=message,
        repository_full_name=str(_required(repo, "full_name")),
        html_url=html_url,
    )


def map_issue_or_pr(raw: dict) -> IssuePullRequestItem:
    identifier = _required(raw, "id")
    number = _required(raw, "number")
    title = str(_required(raw, "title"))
    state = str(_required(raw, "state"))
    item_type = "pull_request" if isinstance(raw.get("pull_request"), dict) else "issue"
    repo = raw.get("repository")
    if isinstance(repo, dict):
        repo_name = str(_required(repo, "full_name"))
    elif isinstance(raw.get("repository_url"), str):
        repo_name = "/".join(raw["repository_url"].rstrip("/").split("/")[-2:])
    else:
        raise InvalidResponseError("The GitHub response is missing issue repository data")
    html_url = str(_required(raw, "html_url"))
    return IssuePullRequestItem(
        id=identifier,
        name_or_title=title,
        url=html_url,
        category=SearchCategory.issues_pull_requests,
        number=int(number),
        title=title,
        repository_full_name=repo_name,
        state=state,
        item_type=item_type,
        html_url=html_url,
    )


def map_label(raw: dict) -> LabelItem:
    name = str(_required(raw, "name"))
    html_url = str(_required(raw, "html_url"))
    repo = raw.get("repository")
    if isinstance(repo, dict):
        repo_name = str(_required(repo, "full_name"))
    elif isinstance(raw.get("repository_url"), str):
        repo_name = "/".join(raw["repository_url"].rstrip("/").split("/")[-2:])
    else:
        raise InvalidResponseError("The GitHub response is missing label repository data")
    return LabelItem(
        id=raw.get("id"),
        name_or_title=name,
        url=html_url,
        category=SearchCategory.labels,
        name=name,
        description=raw.get("description"),
        repository_full_name=repo_name,
        html_url=html_url,
    )


def map_topic(raw: dict) -> TopicItem:
    name = str(_required(raw, "name"))
    return TopicItem(
        id=raw.get("topic_id"),
        name_or_title=str(raw.get("display_name") or name),
        url=raw.get("html_url"),
        category=SearchCategory.topics,
        name=name,
        description=raw.get("short_description") or raw.get("description"),
        display_name=raw.get("display_name"),
        html_url=raw.get("html_url"),
    )


def map_user(raw: dict) -> UserItem:
    login = str(_required(raw, "login"))
    identifier = _required(raw, "id")
    html_url = str(_required(raw, "html_url"))
    return UserItem(
        id=identifier,
        name_or_title=login,
        url=html_url,
        category=SearchCategory.users,
        login=login,
        avatar_url=raw.get("avatar_url"),
        html_url=html_url,
    )
