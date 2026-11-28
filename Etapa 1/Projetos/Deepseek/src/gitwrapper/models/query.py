"""Modelos de entrada de pesquisa."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, field_validator

from gitwrapper.enums import ResourceType, SortOption, SortOrder
from gitwrapper.exceptions import ValidationError

MAX_TERM_LENGTH = 256
MAX_RESULTS = 1000


class SearchQuery(BaseModel):
    """Entrada de toda operação de pesquisa."""

    model_config = ConfigDict(extra="ignore")

    term: str
    resource: ResourceType
    page: int = 1
    per_page: int = 30
    sort: SortOption | None = None
    order: SortOrder = SortOrder.DESC

    @field_validator("term")
    @classmethod
    def _validate_term(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValidationError("Search term must not be empty.", field="term")
        if len(normalized) > MAX_TERM_LENGTH:
            raise ValidationError(
                f"Search term must be at most {MAX_TERM_LENGTH} characters.",
                field="term",
            )
        return normalized

    @field_validator("page")
    @classmethod
    def _validate_page(cls, value: int) -> int:
        if value < 1:
            raise ValidationError("Page must be greater than or equal to 1.", field="page")
        return value

    @field_validator("per_page")
    @classmethod
    def _validate_per_page(cls, value: int) -> int:
        if not 1 <= value <= 100:
            raise ValidationError("per_page must be between 1 and 100.", field="per_page")
        return value

    @field_validator("sort", mode="before")
    @classmethod
    def _coerce_sort(cls, value: object) -> object:
        if isinstance(value, str):
            try:
                return SortOption(value)
            except ValueError:
                raise ValidationError(
                    f"Unknown sort option: {value}.",
                    field="sort",
                    allowed=[option.value for option in SortOption],
                ) from None
        return value

    @field_validator("order", mode="before")
    @classmethod
    def _coerce_order(cls, value: object) -> object:
        if isinstance(value, str):
            try:
                return SortOrder(value)
            except ValueError:
                raise ValidationError(
                    f"Unknown sort order: {value}.",
                    field="order",
                    allowed=[option.value for option in SortOrder],
                ) from None
        return value

    def model_post_init(self, __context: object) -> None:
        if self.page * self.per_page > MAX_RESULTS:
            raise ValidationError(
                f"page * per_page must not exceed {MAX_RESULTS}.",
                field="page",
            )


__all__ = ["MAX_RESULTS", "MAX_TERM_LENGTH", "SearchQuery"]
