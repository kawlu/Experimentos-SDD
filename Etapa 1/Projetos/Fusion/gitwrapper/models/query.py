from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SearchCategory(str, Enum):
    repositories = "repositories"
    code = "code"
    commits = "commits"
    issues_pull_requests = "issues_pull_requests"
    labels = "labels"
    topics = "topics"
    users = "users"


class SessionPreferences(BaseModel):
    model_config = ConfigDict(extra="forbid")
    language: Literal["pt-BR", "en-US"] = "pt-BR"
    theme: Literal["dark", "light"] = "dark"


SORTS = {
    SearchCategory.repositories: {"stars", "forks", "help-wanted-issues", "updated"},
    SearchCategory.commits: {"author-date", "committer-date"},
    SearchCategory.issues_pull_requests: {
        "comments", "reactions", "reactions-+1", "reactions--1",
        "reactions-smile", "reactions-thinking_face", "reactions-heart",
        "reactions-tada", "interactions", "created", "updated",
    },
    SearchCategory.users: {"followers", "repositories", "joined"},
}


class SearchQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    term: str = Field(min_length=1)
    category: SearchCategory = SearchCategory.repositories
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=30, ge=1, le=100)
    sort: str | None = None
    direction: Literal["asc", "desc"] | None = None

    @field_validator("term")
    @classmethod
    def reject_whitespace(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Search term must not be empty")
        return value.strip()

    @model_validator(mode="after")
    def validate_sorting(self) -> "SearchQuery":
        if self.sort is None:
            if self.direction is not None:
                raise ValueError("direction requires a category-compatible sort")
            return self
        allowed = SORTS.get(self.category)
        if not allowed or self.sort not in allowed:
            raise ValueError("sort is incompatible with the selected category")
        return self
