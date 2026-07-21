from __future__ import annotations

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Normalise HTTPException to the standard ERP error format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": _status_to_code(exc.status_code),
            "message": exc.detail,
            "details": {},
            "request_id": getattr(request.state, "request_id", None),
        },
    )


def _status_to_code(status_code: int) -> str:
    mapping = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        429: "TOO_MANY_REQUESTS",
        500: "INTERNAL_ERROR",
        503: "SERVICE_UNAVAILABLE",
    }
    return mapping.get(status_code, "ERROR")


class ERPException(HTTPException):
    """
    Domain-aware HTTP exception for the ERP.

    Usage::

        raise ERPException(
            status_code=409,
            code="INSUFFICIENT_STOCK",
            message="Requested quantity exceeds available stock.",
            details={"available": 50, "requested": 100},
        )
    """

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        self.erp_code = code
        self.erp_details = details or {}
        super().__init__(status_code=status_code, detail=message)


async def erp_exception_handler(request: Request, exc: ERPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.erp_code,
            "message": exc.detail,
            "details": exc.erp_details,
            "request_id": getattr(request.state, "request_id", None),
        },
    )
