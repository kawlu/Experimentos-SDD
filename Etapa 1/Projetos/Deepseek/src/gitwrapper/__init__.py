"""API pública do núcleo ``gitwrapper``."""

from gitwrapper.client import GitHubSearchClient
from gitwrapper.config import Settings
from gitwrapper.enums import ResourceType, SortOption, SortOrder
from gitwrapper.exceptions import (
    AuthenticationError,
    CommunicationError,
    GitWrapperError,
    InvalidCredentialsError,
    InvalidResponseError,
    PermissionDeniedError,
    RateLimitError,
    ResourceNotFoundError,
    SearchSyntaxError,
    ServiceUnavailableError,
    TimeoutError,
    ValidationError,
)
from gitwrapper.models.items import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    TopicItem,
    UserItem,
)
from gitwrapper.models.query import SearchQuery
from gitwrapper.models.result import SearchItem, SearchResult

__all__ = [
    "GitHubSearchClient",
    "Settings",
    "ResourceType",
    "SortOption",
    "SortOrder",
    "SearchQuery",
    "SearchResult",
    "SearchItem",
    "RepositoryItem",
    "CodeItem",
    "CommitItem",
    "IssueItem",
    "LabelItem",
    "TopicItem",
    "UserItem",
    "GitWrapperError",
    "ValidationError",
    "SearchSyntaxError",
    "AuthenticationError",
    "InvalidCredentialsError",
    "PermissionDeniedError",
    "RateLimitError",
    "ResourceNotFoundError",
    "ServiceUnavailableError",
    "CommunicationError",
    "TimeoutError",
    "InvalidResponseError",
]
