"""
Identity repositories — thin data-access layer over SQLAlchemy.
Business logic lives in the service layer.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.identity.models.user import (
    Permission,
    Role,
    RolePermission,
    User,
    UserRole,
)


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self._session.execute(
            select(User)
            .options(
                selectinload(User.user_roles)
                .selectinload(UserRole.role)
                .selectinload(Role.role_permissions)
                .selectinload(RolePermission.permission)
            )
            .where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.execute(
            select(User)
            .options(
                selectinload(User.user_roles)
                .selectinload(UserRole.role)
                .selectinload(Role.role_permissions)
                .selectinload(RolePermission.permission)
            )
            .where(User.email == email.lower())
        )
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> User | None:
        result = await self._session.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def list_users(self, page: int = 1, page_size: int = 25) -> tuple[list[User], int]:
        from sqlalchemy import func

        count_q = select(func.count(User.id))
        count = (await self._session.execute(count_q)).scalar_one()
        q = select(User).order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        users = list((await self._session.execute(q)).scalars())
        return users, count

    async def create(self, user: User) -> User:
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def update_last_login(self, user_id: uuid.UUID) -> None:
        await self._session.execute(
            update(User)
            .where(User.id == user_id)
            .values(last_login_at=datetime.now(timezone.utc), failed_login_count=0)
        )

    async def increment_failed_login(self, user_id: uuid.UUID) -> None:
        from sqlalchemy import text

        await self._session.execute(
            text("UPDATE users SET failed_login_count = failed_login_count + 1 WHERE id = :id"),
            {"id": str(user_id)},
        )

    async def lock_user(self, user_id: uuid.UUID, until: datetime) -> None:
        await self._session.execute(update(User).where(User.id == user_id).values(locked_until=until, status="LOCKED"))

    async def set_status(self, user_id: uuid.UUID, status: str, updated_by: uuid.UUID) -> None:
        await self._session.execute(
            update(User)
            .where(User.id == user_id)
            .values(status=status, updated_by=updated_by, updated_at=datetime.now(timezone.utc))
        )

    async def set_password(self, user_id: uuid.UUID, password_hash: str) -> None:
        await self._session.execute(
            update(User)
            .where(User.id == user_id)
            .values(password_hash=password_hash, password_changed_at=datetime.now(timezone.utc))
        )


class RoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, role_id: uuid.UUID) -> Role | None:
        result = await self._session.execute(
            select(Role)
            .options(selectinload(Role.role_permissions).selectinload(RolePermission.permission))
            .where(Role.id == role_id)
        )
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Role | None:
        result = await self._session.execute(select(Role).where(Role.code == code))
        return result.scalar_one_or_none()

    async def list_roles(self) -> list[Role]:
        result = await self._session.execute(
            select(Role)
            .options(selectinload(Role.role_permissions).selectinload(RolePermission.permission))
            .order_by(Role.code)
        )
        return list(result.scalars())

    async def create(self, role: Role) -> Role:
        self._session.add(role)
        await self._session.flush()
        await self._session.refresh(role)
        return role

    async def add_permission(self, role_id: uuid.UUID, permission_id: uuid.UUID) -> None:
        rp = RolePermission(role_id=role_id, permission_id=permission_id)
        self._session.add(rp)
        await self._session.flush()

    async def remove_permission(self, role_id: uuid.UUID, permission_id: uuid.UUID) -> None:
        result = await self._session.execute(
            select(RolePermission).where(
                RolePermission.role_id == role_id, RolePermission.permission_id == permission_id
            )
        )
        rp = result.scalar_one_or_none()
        if rp:
            await self._session.delete(rp)


class PermissionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, perm_id: uuid.UUID) -> Permission | None:
        result = await self._session.execute(select(Permission).where(Permission.id == perm_id))
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Permission | None:
        result = await self._session.execute(select(Permission).where(Permission.code == code))
        return result.scalar_one_or_none()

    async def list_permissions(self) -> list[Permission]:
        result = await self._session.execute(select(Permission).order_by(Permission.code))
        return list(result.scalars())

    async def get_by_ids(self, ids: list[uuid.UUID]) -> list[Permission]:
        result = await self._session.execute(select(Permission).where(Permission.id.in_(ids)))
        return list(result.scalars())

    async def upsert(self, permission: Permission) -> Permission:
        existing = await self.get_by_code(permission.code)
        if existing:
            return existing
        self._session.add(permission)
        await self._session.flush()
        return permission


class UserRoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def assign_roles(self, user_id: uuid.UUID, role_ids: list[uuid.UUID], assigned_by: uuid.UUID) -> None:
        for role_id in role_ids:
            existing = await self._session.execute(
                select(UserRole).where(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
            if existing.scalar_one_or_none() is None:
                ur = UserRole(user_id=user_id, role_id=role_id, assigned_by=assigned_by)
                self._session.add(ur)
        await self._session.flush()

    async def remove_roles(self, user_id: uuid.UUID, role_ids: list[uuid.UUID]) -> None:
        result = await self._session.execute(
            select(UserRole).where(UserRole.user_id == user_id, UserRole.role_id.in_(role_ids))
        )
        for ur in result.scalars():
            await self._session.delete(ur)
