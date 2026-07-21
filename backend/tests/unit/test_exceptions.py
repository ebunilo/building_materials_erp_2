"""Tests for shared exception classes and error handlers."""

from __future__ import annotations

from app.shared.exceptions import ERPException, _status_to_code


def test_status_to_code_known() -> None:
    assert _status_to_code(400) == "BAD_REQUEST"
    assert _status_to_code(401) == "UNAUTHORIZED"
    assert _status_to_code(403) == "FORBIDDEN"
    assert _status_to_code(404) == "NOT_FOUND"
    assert _status_to_code(409) == "CONFLICT"
    assert _status_to_code(422) == "VALIDATION_ERROR"
    assert _status_to_code(500) == "INTERNAL_ERROR"


def test_status_to_code_unknown() -> None:
    assert _status_to_code(418) == "ERROR"


def test_erp_exception_attributes() -> None:
    exc = ERPException(
        status_code=409,
        code="INSUFFICIENT_STOCK",
        message="Requested quantity exceeds available stock.",
        details={"available": 50, "requested": 100},
    )
    assert exc.status_code == 409
    assert exc.erp_code == "INSUFFICIENT_STOCK"
    assert exc.erp_details == {"available": 50, "requested": 100}
    assert exc.detail == "Requested quantity exceeds available stock."


def test_erp_exception_no_details() -> None:
    exc = ERPException(status_code=404, code="NOT_FOUND", message="Not found.")
    assert exc.erp_details == {}
