"""
Common API schemas.

Generic response envelope, pagination, and error detail models used
across all endpoints.
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorDetail(BaseModel):
    """Structured error detail for API responses."""

    error_type: str = Field(..., description="Machine-readable error type.")
    message: str = Field(..., description="Human-readable error message.")
    details: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional context about the error.",
    )


class APIResponse(BaseModel, Generic[T]):
    """
    Standard API response envelope.

    All endpoints return this structure for consistency. Clients can always
    check ``success`` and read either ``data`` or ``error``.
    """

    success: bool = Field(..., description="Whether the request succeeded.")
    message: str = Field(default="", description="Human-readable status message.")
    data: T | None = Field(default=None, description="Response payload.")
    error: ErrorDetail | None = Field(default=None, description="Error details on failure.")


class PaginationParams(BaseModel):
    """Pagination parameters for list endpoints."""

    page: int = Field(default=1, ge=1, description="Page number (1-indexed).")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page.")

    @property
    def offset(self) -> int:
        """Calculate SQL offset from page and page_size."""
        return (self.page - 1) * self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""

    items: list[T] = Field(default_factory=list, description="Page items.")
    total: int = Field(default=0, description="Total item count.")
    page: int = Field(default=1, description="Current page number.")
    page_size: int = Field(default=20, description="Items per page.")
    total_pages: int = Field(default=0, description="Total number of pages.")
