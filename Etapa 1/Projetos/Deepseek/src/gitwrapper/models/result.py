"""Resultado padronizado de pesquisa e item base."""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, HttpUrl

from gitwrapper.enums import ResourceType

T = TypeVar("T", bound="SearchItem")


class SearchItem(BaseModel):
    """Base comum a todos os itens de pesquisa."""

    model_config = ConfigDict(extra="ignore")

    id: str
    title: str
    url: HttpUrl
    kind: ResourceType


class SearchResult(BaseModel, Generic[T]):
    """Saída padronizada de qualquer pesquisa (imutável)."""

    model_config = ConfigDict(frozen=True, extra="ignore")

    total: int
    incomplete: bool
    items: list[T]
    resource: ResourceType
    page: int
    per_page: int
