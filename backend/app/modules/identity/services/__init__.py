"""
Identity service — orchestrates user, role, and permission operations.
All business rules and state transitions live here.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.core.security import hash_password, password_needs_rehash, verify_password
from app.modules.identity.models.enums import UserStatus
from app.modules.identity.models.user import Permission, Role, User
from app.modules.identity.repositories import (
    PermissionRepository,
    RoleRepository,
    UserRepository,
    UserRoleRepository,
)
from app.modules.identity.schemas import (
    RoleCreate,
    RolePatch,
    UserCreate,
)
from app.modules.platform.services.audit_service import AuditService
from app.shared.exceptions import ERPException

logger = get_logger(__name__)

# Account lock threshold — configurable in future
MAX_FAILED_ATTEMPTS = 5
LOCK_DURATION_MINUTES = 30


class IdentityService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._users = UserRepository(session)
        self._roles = RoleRepository(session)
        self._perms = PermissionRepository(session)
        self._user_roles = UserRoleRepository(session)
        self._audit = AuditService(session)

    # ------------------------------------------------------------------
    # User operations
    # ------------------------------------------------------------------
    async def create_user(
        self,
        data: UserCreate,
        *,
        actor_id: uuid.UUID | None = None,
        request_id: str | None = None,
    ) -> User:
        if await self._users.get_by_email(data.email):
            raise ERPException(status_code=409, code="RESOURCE_CONFLICT", message="Email already registered.")
        if data.username and await self._users.get_by_username(data.username):
            raise ERPException(status_code=409, code="RESOURCE_CONFLICT", message="Username already taken.")

        user = User(
            email=data.email.lower(),
            username=data.username,
            password_hash=hash_password(data.password),
            user_type=data.user_type.value,
            status=UserStatus.ACTIVE.value,
            employee_id=data.employee_id,
            customer_id=data.customer_id,
            supplier_id=data.supplier_id,
            created_by=actor_id,
        )
        user = await self._users.create(user)
        await self._audit.log(
            action="USER_CREATED",
            entity_type="user",
            entity_id=user.id,
            actor_user_id=actor_id,
            new_values={"email": user.email, "user_type": user.user_type},
            request_id=request_id,
        )
        return user

    async def activate_user(self, user_id: uuid.UUID, actor_id: uuid.UUID, request_id: str | None = None) -> None:
        user = await self._get_user_or_404(user_id)
        old_status = user.status
        await self._users.set_status(user_id, UserStatus.ACTIVE.value, actor_id)
        await self._audit.log(
            action="USER_ACTIVATED",
            entity_type="user",
            entity_id=user_id,
            actor_user_id=actor_id,
            old_values={"status": old_status},
            new_values={"status": UserStatus.ACTIVE.value},
            request_id=request_id,
        )

    async def deactivate_user(self, user_id: uuid.UUID, actor_id: uuid.UUID, request_id: str | None = None) -> None:
        user = await self._get_user_or_404(user_id)
        old_status = user.status
        await self._users.set_status(user_id, UserStatus.INACTIVE.value, actor_id)
        await self._audit.log(
            action="USER_DEACTIVATED",
            entity_type="user",
            entity_id=user_id,
            actor_user_id=actor_id,
            old_values={"status": old_status},
            new_values={"status": UserStatus.INACTIVE.value},
            request_id=request_id,
        )

    async def assign_roles(
        self,
        user_id: uuid.UUID,
        role_ids: list[uuid.UUID],
        actor_id: uuid.UUID,
        request_id: str | None = None,
    ) -> None:
        await self._get_user_or_404(user_id)
        for role_id in role_ids:
            role = await self._roles.get_by_id(role_id)
            if not role:
                raise ERPException(status_code=404, code="RESOURCE_NOT_FOUND", message=f"Role {role_id} not found.")
        await self._user_roles.assign_roles(user_id, role_ids, actor_id)
        await self._audit.log(
            action="USER_ROLES_ASSIGNED",
            entity_type="user",
            entity_id=user_id,
            actor_user_id=actor_id,
            new_values={"role_ids": [str(r) for r in role_ids]},
            request_id=request_id,
        )

    async def get_user(self, user_id: uuid.UUID) -> User:
        return await self._get_user_or_404(user_id)

    async def list_users(self, page: int = 1, page_size: int = 25) -> tuple[list[User], int]:
        return await self._users.list_users(page, page_size)

    # ------------------------------------------------------------------
    # Role operations
    # ------------------------------------------------------------------
    async def create_role(
        self,
        data: RoleCreate,
        actor_id: uuid.UUID | None = None,
        request_id: str | None = None,
    ) -> Role:
        if await self._roles.get_by_code(data.code):
            raise ERPException(status_code=409, code="RESOURCE_CONFLICT", message=f"Role '{data.code}' already exists.")
        role = Role(code=data.code, name=data.name, description=data.description, created_by=actor_id)
        role = await self._roles.create(role)
        await self._audit.log(
            action="ROLE_CREATED",
            entity_type="role",
            entity_id=role.id,
            actor_user_id=actor_id,
            new_values={"code": role.code, "name": role.name},
            request_id=request_id,
        )
        return role

    async def patch_role(
        self, role_id: uuid.UUID, data: RolePatch, actor_id: uuid.UUID, request_id: str | None = None
    ) -> Role:
        role = await self._get_role_or_404(role_id)
        old = {"name": role.name, "description": role.description, "status": role.status}
        if data.name is not None:
            role.name = data.name
        if data.description is not None:
            role.description = data.description
        if data.status is not None:
            role.status = data.status.value
        role.updated_by = actor_id
        await self._session.flush()
        await self._audit.log(
            action="ROLE_UPDATED",
            entity_type="role",
            entity_id=role_id,
            actor_user_id=actor_id,
            old_values=old,
            new_values={"name": role.name, "status": role.status},
            request_id=request_id,
        )
        return role

    async def assign_permissions_to_role(
        self,
        role_id: uuid.UUID,
        permission_ids: list[uuid.UUID],
        actor_id: uuid.UUID,
        request_id: str | None = None,
    ) -> None:
        await self._get_role_or_404(role_id)
        perms = await self._perms.get_by_ids(permission_ids)
        found_ids = {p.id for p in perms}
        missing = set(permission_ids) - found_ids
        if missing:
            raise ERPException(status_code=404, code="RESOURCE_NOT_FOUND", message=f"Permissions not found: {missing}")
        for perm_id in permission_ids:
            await self._roles.add_permission(role_id, perm_id)
        await self._audit.log(
            action="ROLE_PERMISSIONS_ASSIGNED",
            entity_type="role",
            entity_id=role_id,
            actor_user_id=actor_id,
            new_values={"permission_ids": [str(p) for p in permission_ids]},
            request_id=request_id,
        )

    async def list_roles(self) -> list[Role]:
        return await self._roles.list_roles()

    async def list_permissions(self) -> list[Permission]:
        return await self._perms.list_permissions()

    # ------------------------------------------------------------------
    # Auth operations
    # ------------------------------------------------------------------
    async def authenticate(
        self,
        email: str,
        password: str,
        *,
        request_id: str | None = None,
        ip_address: str | None = None,
    ) -> User:
        """Validate credentials. Returns the User on success or raises ERPException."""
        user = await self._users.get_by_email(email)
        if not user:
            raise ERPException(status_code=401, code="INVALID_CREDENTIALS", message="Invalid email or password.")

        # Check account status
        if user.status == UserStatus.INACTIVE.value:
            raise ERPException(status_code=401, code="INVALID_CREDENTIALS", message="Account is inactive.")

        # Check lock
        if user.locked_until and user.locked_until > datetime.now(timezone.utc):
            raise ERPException(status_code=401, code="INVALID_CREDENTIALS", message="Account is temporarily locked.")

        # Verify password
        if not verify_password(password, user.password_hash):
            await self._users.increment_failed_login(user.id)
            # Auto-lock after threshold
            if user.failed_login_count + 1 >= MAX_FAILED_ATTEMPTS:
                lock_until = datetime.now(timezone.utc) + timedelta(minutes=LOCK_DURATION_MINUTES)
                await self._users.lock_user(user.id, lock_until)
                logger.warning("User account locked", extra={"event": "account_locked", "user_id": str(user.id)})
            await self._audit.log(
                action="LOGIN_FAILED",
                entity_type="user",
                entity_id=user.id,
                ip_address=ip_address,
                request_id=request_id,
            )
            raise ERPException(status_code=401, code="INVALID_CREDENTIALS", message="Invalid email or password.")

        # Rehash if needed
        if password_needs_rehash(user.password_hash):
            await self._users.set_password(user.id, hash_password(password))

        await self._users.update_last_login(user.id)
        await self._audit.log(
            action="LOGIN_SUCCESS",
            entity_type="user",
            entity_id=user.id,
            actor_user_id=user.id,
            ip_address=ip_address,
            request_id=request_id,
        )
        # Re-fetch to reflect updated_at / last_login_at changes made via UPDATE
        refreshed = await self._users.get_by_email(email)
        return refreshed or user

    async def change_password(
        self,
        user_id: uuid.UUID,
        current_password: str,
        new_password: str,
        request_id: str | None = None,
    ) -> None:
        user = await self._get_user_or_404(user_id)
        if not verify_password(current_password, user.password_hash):
            raise ERPException(status_code=400, code="INVALID_CREDENTIALS", message="Current password is incorrect.")
        await self._users.set_password(user_id, hash_password(new_password))
        await self._audit.log(
            action="PASSWORD_CHANGED",
            entity_type="user",
            entity_id=user_id,
            actor_user_id=user_id,
            request_id=request_id,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    async def _get_user_or_404(self, user_id: uuid.UUID) -> User:
        user = await self._users.get_by_id(user_id)
        if not user:
            raise ERPException(status_code=404, code="RESOURCE_NOT_FOUND", message="User not found.")
        return user

    async def _get_role_or_404(self, role_id: uuid.UUID) -> Role:
        role = await self._roles.get_by_id(role_id)
        if not role:
            raise ERPException(status_code=404, code="RESOURCE_NOT_FOUND", message="Role not found.")
        return role

    # ------------------------------------------------------------------
    # RBAC helper — get all permission codes for a user
    # ------------------------------------------------------------------
    async def get_user_permissions(self, user_id: uuid.UUID) -> set[str]:
        user = await self._users.get_by_id(user_id)
        if not user:
            return set()
        codes: set[str] = set()
        for ur in user.user_roles:
            for rp in ur.role.role_permissions:
                codes.add(rp.permission.code)
        return codes
