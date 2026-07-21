from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.database import get_db
from app.core.redis_client import get_redis

health_router = APIRouter(tags=["health"])


@health_router.get("/health", include_in_schema=True)
async def health_check() -> JSONResponse:
    """
    Basic liveness + dependency health check.
    Returns 200 when the API is running.
    Returns 503 when a critical dependency is unavailable.
    """
    checks: dict[str, str] = {}
    status_code = 200

    # PostgreSQL — get a session directly to avoid dependency injection issues here
    try:
        async for session in get_db():
            await session.execute(text("SELECT 1"))
        checks["postgres"] = "ok"
    except Exception as exc:  # noqa: BLE001
        checks["postgres"] = f"error: {exc}"
        status_code = 503

    # Redis
    try:
        redis = await get_redis()
        await redis.ping()
        checks["redis"] = "ok"
    except Exception as exc:  # noqa: BLE001
        checks["redis"] = f"error: {exc}"
        status_code = 503

    return JSONResponse(
        status_code=status_code,
        content={"status": "ok" if status_code == 200 else "degraded", "checks": checks},
    )


@health_router.get("/readyz", include_in_schema=True)
async def readiness_check() -> dict[str, Any]:
    """Kubernetes-style readiness probe. Returns 200 if the process is ready."""
    return {"status": "ready"}


@health_router.get("/livez", include_in_schema=True)
async def liveness_check() -> dict[str, Any]:
    """Kubernetes-style liveness probe. Returns 200 if the process is alive."""
    return {"status": "alive"}
