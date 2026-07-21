"""Tests for shared Pydantic schemas."""

from __future__ import annotations

from app.shared.schemas import ErrorResponse, PaginatedResponse


def test_paginated_response_build() -> None:
    result = PaginatedResponse.build(
        items=[1, 2, 3],
        total=10,
        page=1,
        page_size=3,
    )
    assert result.total == 10
    assert result.pages == 4
    assert result.page == 1
    assert len(result.items) == 3


def test_paginated_response_single_page() -> None:
    result = PaginatedResponse.build(items=["a", "b"], total=2, page=1, page_size=10)
    assert result.pages == 1


def test_paginated_response_empty() -> None:
    result = PaginatedResponse.build(items=[], total=0, page=1, page_size=10)
    assert result.pages == 1  # min pages is 1


def test_error_response() -> None:
    err = ErrorResponse(
        code="INSUFFICIENT_STOCK",
        message="Not enough stock.",
        details={"available": 0},
        request_id="abc-123",
    )
    assert err.code == "INSUFFICIENT_STOCK"
    assert err.request_id == "abc-123"
