"""Unit tests for authentication service — login, password management."""

from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models.enums import UserType
from app.modules.identity.schemas import UserCreate
from app.modules.identity.services import IdentityService
from app.shared.exceptions import ERPException


@pytest.mark.asyncio
async def test_login_success(db: AsyncSession) -> None:
    svc = IdentityService(db)
    await svc.create_user(UserCreate(email="login_ok@example.com", password="ValidPass1", user_type=UserType.EMPLOYEE))
    user = await svc.authenticate("login_ok@example.com", "ValidPass1")
    assert user.email == "login_ok@example.com"


@pytest.mark.asyncio
async def test_login_wrong_password(db: AsyncSession) -> None:
    svc = IdentityService(db)
    await svc.create_user(
        UserCreate(email="login_fail@example.com", password="ValidPass1", user_type=UserType.EMPLOYEE)
    )
    with pytest.raises(ERPException) as exc:
        await svc.authenticate("login_fail@example.com", "WrongPass1")
    assert exc.value.status_code == 401
    assert exc.value.erp_code == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_login_unknown_email(db: AsyncSession) -> None:
    svc = IdentityService(db)
    with pytest.raises(ERPException) as exc:
        await svc.authenticate("nobody@example.com", "Irrelevant1")
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_login_inactive_user(db: AsyncSession) -> None:
    import uuid

    svc = IdentityService(db)
    user = await svc.create_user(
        UserCreate(email="inactive@example.com", password="ValidPass1", user_type=UserType.EMPLOYEE)
    )
    await svc.deactivate_user(user.id, uuid.uuid4())
    with pytest.raises(ERPException) as exc:
        await svc.authenticate("inactive@example.com", "ValidPass1")
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_change_password_success(db: AsyncSession) -> None:
    svc = IdentityService(db)
    user = await svc.create_user(
        UserCreate(email="pwchange@example.com", password="OldPass123", user_type=UserType.EMPLOYEE)
    )
    await svc.change_password(user.id, "OldPass123", "NewPass456")
    # New password works
    logged_in = await svc.authenticate("pwchange@example.com", "NewPass456")
    assert logged_in.id == user.id


@pytest.mark.asyncio
async def test_change_password_wrong_current(db: AsyncSession) -> None:
    svc = IdentityService(db)
    user = await svc.create_user(
        UserCreate(email="pwbad@example.com", password="OldPass123", user_type=UserType.EMPLOYEE)
    )
    with pytest.raises(ERPException) as exc:
        await svc.change_password(user.id, "WrongCurrent1", "NewPass456")
    assert exc.value.status_code == 400
