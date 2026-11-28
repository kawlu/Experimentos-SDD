"""Enums do domínio de pesquisa."""

from __future__ import annotations

from enum import Enum


class ResourceType(str, Enum):
    """Recursos pesquisáveis do módulo Search do GitHub."""

    REPOSITORIES = "repositories"
    CODE = "code"
    COMMITS = "commits"
    ISSUES = "issues"
    PULL_REQUESTS = "pull_requests"
    LABELS = "labels"
    TOPICS = "topics"
    USERS = "users"


class SortOrder(str, Enum):
    """Direção de ordenação."""

    ASC = "asc"
    DESC = "desc"


class SortOption(str, Enum):
    """Opções de ordenação aceitas pela API (validadas por recurso)."""

    STARS = "stars"
    FORKS = "forks"
    HELP_WANTED_ISSUES = "help-wanted-issues"
    UPDATED = "updated"
    INDEXED = "indexed"
    AUTHOR_DATE = "author-date"
    COMMITTER_DATE = "committer-date"
    COMMENTS = "comments"
    REACTIONS = "reactions"
    REACTIONS_PLUS_ONE = "reactions-+1"
    REACTIONS_MINUS_ONE = "reactions--1"
    REACTIONS_SMILE = "reactions-smile"
    REACTIONS_THINKING_FACE = "reactions-thinking_face"
    REACTIONS_HEART = "reactions-heart"
    REACTIONS_TADA = "reactions-tada"
    INTERACTIONS = "interactions"
    CREATED = "created"
    FOLLOWERS = "followers"
    REPOSITORIES = "repositories"
    JOINED = "joined"
