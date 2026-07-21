from __future__ import annotations

import time
import uuid
from collections.abc import AsyncGenerator, Callable, Coroutine
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from app.api.health import health_router
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import engine
from app.core.logging import configure_logging, get_logger
from app.shared.exceptions import ERPException, erp_exception_handler, http_exception_handler

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Prometheus metrics
# ---------------------------------------------------------------------------
REQUEST_COUNT = Counter(
    "erp_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)
REQUEST_LATENCY = Histogram(
    "erp_http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
)


# ---------------------------------------------------------------------------
# Application lifespan
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    configure_logging()
    logger.info(
        "Starting ERP API",
        extra={"event": "app_startup", "version": settings.APP_VERSION, "env": settings.APP_ENV},
    )
    yield
    logger.info("Shutting down ERP API", extra={"event": "app_shutdown"})
    await engine.dispose()


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------
def create_app() -> FastAPI:
    from fastapi import HTTPException

    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )

    # Exception handlers
    application.add_exception_handler(ERPException, erp_exception_handler)  # type: ignore[arg-type]
    application.add_exception_handler(HTTPException, http_exception_handler)  # type: ignore[arg-type]

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed.",
                "details": exc.errors(),
                "request_id": getattr(request.state, "request_id", None),
            },
        )

    # CORS
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request ID + Correlation ID middleware
    @application.middleware("http")
    async def request_id_middleware(
        request: Request,
        call_next: Callable[[Request], Coroutine[Any, Any, Response]],
    ) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        correlation_id = request.headers.get("X-Correlation-ID") or request_id
        request.state.request_id = request_id
        request.state.correlation_id = correlation_id

        start = time.perf_counter()
        try:
            response: Response = await call_next(request)
        except Exception as exc:
            logger.error(
                "Unhandled exception",
                extra={
                    "event": "unhandled_exception",
                    "request_id": request_id,
                    "correlation_id": correlation_id,
                    "error": str(exc),
                },
                exc_info=True,
            )
            return JSONResponse(
                status_code=500,
                content={
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred.",
                    "request_id": request_id,
                },
            )

        duration = time.perf_counter() - start
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Correlation-ID"] = correlation_id

        # Prometheus instrumentation
        if settings.PROMETHEUS_ENABLED:
            endpoint = request.url.path
            REQUEST_COUNT.labels(method=request.method, endpoint=endpoint, status_code=response.status_code).inc()
            REQUEST_LATENCY.labels(method=request.method, endpoint=endpoint).observe(duration)

        logger.info(
            "HTTP request",
            extra={
                "event": "http_request",
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2),
                "request_id": request_id,
                "correlation_id": correlation_id,
            },
        )
        return response

    # Prometheus metrics endpoint
    if settings.PROMETHEUS_ENABLED:

        @application.get(settings.METRICS_PATH, include_in_schema=False)
        async def metrics() -> Response:
            return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

    # Routers
    application.include_router(health_router)
    application.include_router(api_router, prefix=settings.API_PREFIX)

    return application


app = create_app()
