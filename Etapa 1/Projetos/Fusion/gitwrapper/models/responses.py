from pydantic import BaseModel, ConfigDict, Field
from typing import Union
from .items import (
    CodeItem,
    CommitItem,
    IssuePullRequestItem,
    LabelItem,
    RepositoryItem,
    SearchItem,
    TopicItem,
    UserItem,
)


class SearchResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[Union[
        RepositoryItem,
        CodeItem,
        CommitItem,
        IssuePullRequestItem,
        LabelItem,
        TopicItem,
        UserItem,
        SearchItem,
    ]] = Field(default_factory=list)
    total_count: int = Field(ge=0)
    incomplete_results: bool
    page: int = Field(ge=1)
    per_page: int = Field(ge=1, le=100)
