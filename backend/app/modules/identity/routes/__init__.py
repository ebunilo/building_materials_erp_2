"""
Identity API routes — Auth, Users, Roles, Permissions.
All endpoints follow API_SPECIFICATION.md §9-10.
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.modules.identity.dependencies import get_current_user_id, require_permission
from app.modules.identity.schemas import (
    AssignPermissionsRequest,
    AssignRolesRequest,
    LoginRequest,
    MeResponse,
    PasswordChangeRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    PermissionOut,
    RefreshRequest,
    RoleCreate,
    RolePatch,
    RoleWithPermissions,
    TokenResponse,
    UserCreate,
    UserOut,
)
from app.modules.identity.services import IdentityService
from app.shared.exceptions import ERPException
from app.shared.schemas import PaginatedResponse

router = APIRouter()


def _request_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None)


def _ip(request: Request) -> str | None:
    fwd = request.headers.get("X-Forwarded-For")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else None


# ===========================================================================
# Auth endpoints
# ===========================================================================
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def login(
    body: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> TokenResponse:
    svc = IdentityService(db)
    user = await svc.authenticate(
        body.email,
        body.password,
        request_id=_request_id(request),
        ip_address=_ip(request),
    )
    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        user=UserOut.model_validate(user),
    )


@auth_router.post("/refresh", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def refresh_token(
    body: RefreshRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> TokenResponse:
    payload = decode_token(body.refresh_token)
    if payload.get("type") != "refresh":
        raise ERPException(status_code=401, code="INVALID_CREDENTIALS", message="Invalid refresh token.")
    user_id = uuid.UUID(str(payload["sub"]))
    svc = IdentityService(db)
    user = await svc.get_user(user_id)
    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        user=UserOut.model_validate(user),
    )


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def logout() -> Response:
    # JWT is stateless — client discards the token.
    # Future: add token blocklist via Redis for immediate revocation.
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@auth_router.get("/me", response_model=MeResponse)
async def get_me(
    user_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> MeResponse:
    svc = IdentityService(db)
    user = await svc.get_user(user_id)
    perms = await svc.get_user_permissions(user_id)
    roles = [ur.role.code for ur in user.user_roles]
    return MeResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        user_type=user.user_type,
        status=user.status,
        roles=roles,
        permissions=sorted(perms),
    )


@auth_router.post("/password/change", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def change_password(
    body: PasswordChangeRequest,
    request: Request,
    user_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> Response:
    svc = IdentityService(db)
    await svc.change_password(user_id, body.current_password, body.new_password, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@auth_router.post("/password/reset/request", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def request_password_reset(
    body: PasswordResetRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> Response:
    # Stub: In a real implementation, generate a signed reset token and email it.
    # Return 204 regardless to avoid user enumeration.
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@auth_router.post("/password/reset/confirm", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def confirm_password_reset(
    body: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> Response:
    # Stub: validate token and update password.
    # Full implementation in ERP-I001-E01-S002.
    raise ERPException(status_code=501, code="NOT_IMPLEMENTED", message="Password reset not yet implemented.")


# ===========================================================================
# User endpoints
# ===========================================================================
users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.get("", response_model=dict[str, Any])
async def list_users(
    page: int = 1,
    page_size: int = 25,
    _: None = require_permission("identity.user.view"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    users, total = await svc.list_users(page, page_size)
    pr = PaginatedResponse.build(
        items=[UserOut.model_validate(u) for u in users],
        total=total,
        page=page,
        page_size=page_size,
    )
    return {"data": pr.items, "meta": {"page": pr.page, "page_size": pr.page_size, "total": pr.total}}


@users_router.post("", response_model=dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_user(
    body: UserCreate,
    request: Request,
    actor_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    _: None = require_permission("identity.user.create"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    user = await svc.create_user(body, actor_id=actor_id, request_id=_request_id(request))
    return {"data": UserOut.model_validate(user)}


@users_router.get("/{user_id}", response_model=dict[str, Any])
async def get_user(
    user_id: uuid.UUID,
    _: None = require_permission("identity.user.view"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    user = await svc.get_user(user_id)
    return {"data": UserOut.model_validate(user)}


@users_router.post("/{user_id}/activate", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def activate_user(
    user_id: uuid.UUID,
    request: Request,
    actor_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    _: None = require_permission("identity.user.edit"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> Response:
    svc = IdentityService(db)
    await svc.activate_user(user_id, actor_id, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@users_router.post("/{user_id}/deactivate", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def deactivate_user(
    user_id: uuid.UUID,
    request: Request,
    actor_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    _: None = require_permission("identity.user.edit"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> Response:
    svc = IdentityService(db)
    await svc.deactivate_user(user_id, actor_id, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@users_router.post("/{user_id}/roles", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def assign_roles_to_user(
    user_id: uuid.UUID,
    body: AssignRolesRequest,
    request: Request,
    actor_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    _: None = require_permission("identity.user.edit"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> Response:
    svc = IdentityService(db)
    await svc.assign_roles(user_id, body.role_ids, actor_id, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ===========================================================================
# Role endpoints
# ===========================================================================
roles_router = APIRouter(prefix="/roles", tags=["roles"])


@roles_router.get("", response_model=dict[str, Any])
async def list_roles(
    _: None = require_permission("identity.role.view"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    roles = await svc.list_roles()
    return {"data": [RoleWithPermissions.model_validate(r) for r in roles]}


@roles_router.post("", response_model=dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_role(
    body: RoleCreate,
    request: Request,
    actor_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    _: None = require_permission("identity.role.create"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    role = await svc.create_role(body, actor_id=actor_id, request_id=_request_id(request))
    return {"data": RoleWithPermissions.model_validate(role)}


@roles_router.get("/{role_id}", response_model=dict[str, Any])
async def get_role(
    role_id: uuid.UUID,
    _: None = require_permission("identity.role.view"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    role = await svc._get_role_or_404(role_id)
    return {"data": RoleWithPermissions.model_validate(role)}


@roles_router.patch("/{role_id}", response_model=dict[str, Any])
async def patch_role(
    role_id: uuid.UUID,
    body: RolePatch,
    request: Request,
    actor_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    _: None = require_permission("identity.role.edit"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    role = await svc.patch_role(role_id, body, actor_id, _request_id(request))
    return {"data": RoleWithPermissions.model_validate(role)}


@roles_router.post("/{role_id}/permissions", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def assign_permissions_to_role(
    role_id: uuid.UUID,
    body: AssignPermissionsRequest,
    request: Request,
    actor_id: uuid.UUID = Depends(get_current_user_id),  # noqa: B008
    _: None = require_permission("identity.role.edit"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> Response:
    svc = IdentityService(db)
    await svc.assign_permissions_to_role(role_id, body.permission_ids, actor_id, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ===========================================================================
# Permission endpoints
# ===========================================================================
permissions_router = APIRouter(prefix="/permissions", tags=["permissions"])


@permissions_router.get("", response_model=dict[str, Any])
async def list_permissions(
    _: None = require_permission("identity.permission.view"),
    db: AsyncSession = Depends(get_db),  # noqa: B008
) -> dict[str, Any]:
    svc = IdentityService(db)
    perms = await svc.list_permissions()
    return {"data": [PermissionOut.model_validate(p) for p in perms]}


# ===========================================================================
# Combine all sub-routers
# ===========================================================================
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(roles_router)
router.include_router(permissions_router)
