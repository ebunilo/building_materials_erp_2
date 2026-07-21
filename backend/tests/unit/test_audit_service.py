"""Unit tests for audit service."""

from __future__ import annotations

import uuid

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base
from app.modules.identity.models import Permission, Role, RolePermission, User, UserRole  # noqa: F401
from app.modules.platform.models import AuditLog, OutboxEvent  # noqa: F401
from app.modules.platform.services.audit_service import AuditService

_TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="module")
async def _engine():  # type: ignore[misc]
    eng = create_async_engine(_TEST_DB_URL, echo=False)
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await eng.dispose()


@pytest_asyncio.fixture
async def db(_engine):  # type: ignore[misc]
    factory = async_sessionmaker(_engine, expire_on_commit=False)
    async with factory() as session:
        yield session
        await session.rollback()


@pytest.mark.asyncio
async def test_audit_log_created(db: AsyncSession) -> None:
    svc = AuditService(db)
    actor = uuid.uuid4()
    entry = await svc.log(
        action="TEST_ACTION",
        entity_type="user",
        entity_id=uuid.uuid4(),
        actor_user_id=actor,
        new_values={"key": "value"},
    )
    assert entry.action == "TEST_ACTION"
    assert entry.actor_user_id == actor


@pytest.mark.asyncio
async def test_audit_log_no_actor(db: AsyncSession) -> None:
    svc = AuditService(db)
    entry = await svc.log(
        action="SYSTEM_EVENT",
        entity_type="system",
    )
    assert entry.action == "SYSTEM_EVENT"
    assert entry.actor_user_id is None


@pytest.mark.asyncio
async def test_audit_log_with_old_new_values(db: AsyncSession) -> None:
    svc = AuditService(db)
    entry = await svc.log(
        action="USER_STATUS_CHANGED",
        entity_type="user",
        entity_id=uuid.uuid4(),
        old_values={"status": "ACTIVE"},
        new_values={"status": "INACTIVE"},
    )
    assert entry.old_values == {"status": "ACTIVE"}
    assert entry.new_values == {"status": "INACTIVE"}
