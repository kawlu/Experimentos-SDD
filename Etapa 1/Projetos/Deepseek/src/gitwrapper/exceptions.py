"""Hierarquia de exceções do GitWrapper.

Nenhuma exceção de ``httpx`` escapa do núcleo: todas são convertidas em uma destas
classes. As mensagens são seguras (sem token, URL interna ou stack trace).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class GitWrapperError(Exception):
    """Base de todas as exceções do GitWrapper."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}

    def __str__(self) -> str:
        return self.message


class ValidationError(GitWrapperError):
    """Entrada inválida (term, page, per_page, sort)."""

    def __init__(
        self,
        message: str,
        *,
        field: str,
        allowed: list[str] | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code=status_code, details=details)
        self.field = field
        self.allowed = allowed


class SearchSyntaxError(GitWrapperError):
    """Sintaxe de busca rejeitada pelo GitHub."""


class AuthenticationError(GitWrapperError):
    """401 sem credenciais fornecidas."""


class InvalidCredentialsError(GitWrapperError):
    """401 com credenciais fornecidas inválidas."""


class PermissionDeniedError(GitWrapperError):
    """403 sem rate limit esgotado."""


class RateLimitError(GitWrapperError):
    """403/429 com rate limit esgotado."""

    def __init__(
        self,
        message: str,
        *,
        retry_after: int | None = None,
        reset_at: datetime | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code=status_code, details=details)
        self.retry_after = retry_after
        self.reset_at = _to_utc(reset_at)


class ResourceNotFoundError(GitWrapperError):
    """404."""


class ServiceUnavailableError(GitWrapperError):
    """5xx."""


class CommunicationError(GitWrapperError):
    """Falha de transporte/conexão."""


class TimeoutError(GitWrapperError):  # noqa: A001 - nome exigido pelo contrato
    """Timeout de requisição."""


class InvalidResponseError(GitWrapperError):
    """JSON inválido ou contrato violado."""

    def __init__(
        self,
        message: str,
        *,
        missing_fields: list[str] | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code=status_code, details=details)
        self.missing_fields = missing_fields or []


def _to_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
