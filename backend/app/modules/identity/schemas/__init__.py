"""Pydantic schemas for the identity module."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.modules.identity.models.enums import RoleStatus, UserType


# ---------------------------------------------------------------------------
# Permission schemas
# ---------------------------------------------------------------------------
class PermissionOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    code: str
    module: str
    resource: str
    action: str
    description: str | None = None


# ---------------------------------------------------------------------------
# Role schemas
# ---------------------------------------------------------------------------
class RoleCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=100, pattern=r"^[A-Z0-9_]+$")
    name: str = Field(..., min_length=2, max_length=200)
    description: str | None = None


class RolePatch(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=200)
    description: str | None = None
    status: RoleStatus | None = None


class RoleOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    code: str
    name: str
    description: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime


class RoleWithPermissions(RoleOut):
    permissions: list[PermissionOut] = []


# ---------------------------------------------------------------------------
# User schemas
# ---------------------------------------------------------------------------
class UserCreate(BaseModel):
    email: EmailStr
    username: str | None = Field(None, min_length=3, max_length=100)
    password: str = Field(..., min_length=8, max_length=128)
    user_type: UserType
    employee_id: uuid.UUID | None = None
    customer_id: uuid.UUID | None = None
    supplier_id: uuid.UUID | None = None

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit.")
        return v


class UserPatch(BaseModel):
    username: str | None = Field(None, min_length=3, max_length=100)
    employee_id: uuid.UUID | None = None
    customer_id: uuid.UUID | None = None
    supplier_id: uuid.UUID | None = None


class UserOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    email: str
    username: str | None
    user_type: str
    status: str
    last_login_at: datetime | None
    created_at: datetime
    updated_at: datetime


class UserWithRoles(UserOut):
    roles: list[RoleOut] = []


# ---------------------------------------------------------------------------
# Auth schemas
# ---------------------------------------------------------------------------
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"  # noqa: S105
    user: UserOut


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit.")
        return v


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit.")
        return v


class MeResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    email: str
    username: str | None
    user_type: str
    status: str
    roles: list[str] = []  # role codes
    permissions: list[str] = []  # permission codes


# ---------------------------------------------------------------------------
# Role assignment
# ---------------------------------------------------------------------------
class AssignRolesRequest(BaseModel):
    role_ids: list[uuid.UUID]


class AssignPermissionsRequest(BaseModel):
    permission_ids: list[uuid.UUID]
