from __future__ import annotations

from fastapi import APIRouter

from app.modules.identity.routes import router as identity_router

api_router = APIRouter()

# ---------------------------------------------------------------------------
# Identity & RBAC  (ERP-I001)
# ---------------------------------------------------------------------------
api_router.include_router(identity_router)
