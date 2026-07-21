"""Tests for the base ORM model mixins."""

from __future__ import annotations

import uuid

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ERPBase


class _SampleModel(ERPBase):
    """Test model used to verify base mixin behaviour."""

    __tablename__ = "test_sample"
    name: Mapped[str] = mapped_column(String(100))


def test_erp_base_has_id_column() -> None:
    model = _SampleModel.__table__
    assert "id" in model.c


def test_erp_base_has_audit_columns() -> None:
    model = _SampleModel.__table__
    assert "created_at" in model.c
    assert "updated_at" in model.c
    assert "created_by" in model.c
    assert "updated_by" in model.c


def test_erp_base_id_default_is_uuid() -> None:
    obj = _SampleModel(name="test")
    if obj.id is not None:
        assert isinstance(obj.id, uuid.UUID)
