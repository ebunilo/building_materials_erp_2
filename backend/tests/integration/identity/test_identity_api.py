"""Integration tests for identity API endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.modules.identity.models.enums import UserType
from app.modules.identity.schemas import UserCreate
from app.modules.identity.services import IdentityService


@pytest.mark.asyncio
async def test_login_endpoint_success(client: AsyncClient, db: AsyncSession) -> None:
    svc = IdentityService(db)
    await svc.create_user(UserCreate(email="api_login@example.com", password="ValidPass1", user_type=UserType.EMPLOYEE))
    resp = await client.post("/api/v1/auth/login", json={"email": "api_login@example.com", "password": "ValidPass1"})
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_endpoint_wrong_credentials(client: AsyncClient) -> None:
    resp = await client.post("/api/v1/auth/login", json={"email": "nobody@test.com", "password": "BadPass1"})
    assert resp.status_code == 401
    assert resp.json()["code"] == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_me_endpoint(client: AsyncClient, db: AsyncSession) -> None:
    svc = IdentityService(db)
    user = await svc.create_user(
        UserCreate(email="me_test@example.com", password="ValidPass1", user_type=UserType.EMPLOYEE)
    )
    token = create_access_token(user.id)
    resp = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["email"] == "me_test@example.com"


@pytest.mark.asyncio
async def test_me_endpoint_unauthenticated(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_livez(client: AsyncClient) -> None:
    resp = await client.get("/livez")
    assert resp.status_code == 200
