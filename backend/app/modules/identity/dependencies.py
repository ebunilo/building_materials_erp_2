"""
RBAC FastAPI dependency.
Use require_permission("module.resource.action") to protect routes.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.modules.identity.services import IdentityService

_bearer = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),  # noqa: B008
) -> uuid.UUID:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_token(credentials.credentials)
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return uuid.UUID(str(payload["sub"]))


def require_permission(permission_code: str) -> Any:  # noqa: ANN401
    """
    FastAPI dependency factory. Returns a FastAPI Depends() callable.

    Usage::

        @router.post("/invoices/{id}/post")
        async def post_invoice(
            id: UUID,
            _: None = require_permission("sales.invoice.post"),
            db: AsyncSession = Depends(get_db),
        ) -> ...:
    """

    async def _check(
        user_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
        db: AsyncSession = Depends(get_db),  # noqa: B008
    ) -> None:
        svc = IdentityService(db)
        perms = await svc.get_user_permissions(user_id)
        if permission_code not in perms:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission required: {permission_code}",
            )

    return Depends(_check)
