"""Unit tests for identity service — user and role operations."""

from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models.enums import UserType
from app.modules.identity.schemas import RoleCreate, UserCreate
from app.modules.identity.services import IdentityService
from app.shared.exceptions import ERPException


@pytest.mark.asyncio
async def test_create_user_success(db: AsyncSession) -> None:
    svc = IdentityService(db)
    user = await svc.create_user(
        UserCreate(email="alice@example.com", password="SecureP4ss", user_type=UserType.EMPLOYEE)
    )
    assert user.email == "alice@example.com"
    assert user.password_hash != "SecureP4ss"


@pytest.mark.asyncio
async def test_create_user_duplicate_email(db: AsyncSession) -> None:
    svc = IdentityService(db)
    await svc.create_user(UserCreate(email="bob@example.com", password="SecureP4ss", user_type=UserType.EMPLOYEE))
    with pytest.raises(ERPException) as exc:
        await svc.create_user(UserCreate(email="bob@example.com", password="SecureP4ss", user_type=UserType.EMPLOYEE))
    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_create_role_success(db: AsyncSession) -> None:
    svc = IdentityService(db)
    role = await svc.create_role(RoleCreate(code="TEST_ROLE", name="Test Role"))
    assert role.code == "TEST_ROLE"


@pytest.mark.asyncio
async def test_create_role_duplicate(db: AsyncSession) -> None:
    svc = IdentityService(db)
    await svc.create_role(RoleCreate(code="DUP_ROLE", name="Dup"))
    with pytest.raises(ERPException) as exc:
        await svc.create_role(RoleCreate(code="DUP_ROLE", name="Dup Again"))
    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_activate_deactivate_user(db: AsyncSession) -> None:
    import uuid

    svc = IdentityService(db)
    actor_id = uuid.uuid4()
    user = await svc.create_user(
        UserCreate(email="charlie@example.com", password="SecureP4ss", user_type=UserType.EMPLOYEE)
    )
    await svc.deactivate_user(user.id, actor_id)
    updated = await svc.get_user(user.id)
    assert updated.status == "INACTIVE"
    await svc.activate_user(user.id, actor_id)
    reactivated = await svc.get_user(user.id)
    assert reactivated.status == "ACTIVE"


@pytest.mark.asyncio
async def test_user_not_found(db: AsyncSession) -> None:
    import uuid

    svc = IdentityService(db)
    with pytest.raises(ERPException) as exc:
        await svc.get_user(uuid.uuid4())
    assert exc.value.status_code == 404
