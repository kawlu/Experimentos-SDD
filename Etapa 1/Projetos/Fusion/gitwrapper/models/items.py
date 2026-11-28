from pydantic import BaseModel, ConfigDict
from .query import SearchCategory


class SearchItem(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: str | int | None = None
    name_or_title: str
    url: str | None = None
    category: SearchCategory


class RepositoryItem(SearchItem):
    full_name: str
    description: str | None = None
    html_url: str
    public_attributes: dict


class CodeItem(SearchItem):
    name: str
    path: str
    repository_full_name: str
    html_url: str


class CommitItem(SearchItem):
    sha: str
    message: str
    repository_full_name: str
    html_url: str


class IssuePullRequestItem(SearchItem):
    number: int
    title: str
    repository_full_name: str
    state: str
    item_type: str
    html_url: str


class LabelItem(SearchItem):
    name: str
    description: str | None = None
    repository_full_name: str
    html_url: str


class TopicItem(SearchItem):
    name: str
    description: str | None = None
    display_name: str | None = None
    html_url: str | None = None


class UserItem(SearchItem):
    login: str
    avatar_url: str | None = None
    html_url: str
