"""Security tests for identity endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, create_refresh_token
from app.modules.identity.models.enums import UserType
from app.modules.identity.schemas import UserCreate
from app.modules.identity.services import IdentityService


@pytest.mark.asyncio
async def test_protected_endpoint_requires_auth(client: AsyncClient) -> None:
    """Listing users without a token must return 401."""
    resp = await client.get("/api/v1/users")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token_cannot_access_protected(client: AsyncClient, db: AsyncSession) -> None:
    """A refresh token presented as an access token must be rejected."""
    svc = IdentityService(db)
    user = await svc.create_user(
        UserCreate(email="sec_refresh@example.com", password="ValidPass1", user_type=UserType.EMPLOYEE)
    )
    refresh_tok = create_refresh_token(user.id)
    resp = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {refresh_tok}"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_invalid_jwt_rejected(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not.a.real.token"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_cannot_access_user_list_without_permission(client: AsyncClient, db: AsyncSession) -> None:
    """Authenticated user without the right permission gets 403."""
    svc = IdentityService(db)
    user = await svc.create_user(
        UserCreate(email="noperm@example.com", password="ValidPass1", user_type=UserType.EMPLOYEE)
    )
    # No roles/permissions assigned
    token = create_access_token(user.id)
    resp = await client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_password_enumeration_safe(client: AsyncClient) -> None:
    """Login with unknown email returns same 401 as wrong password — no user enumeration."""
    resp_unknown = await client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "ValidPass1"},
    )
    assert resp_unknown.status_code == 401
    assert resp_unknown.json()["code"] == "INVALID_CREDENTIALS"
