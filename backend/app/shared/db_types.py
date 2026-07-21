"""
Portable SQLAlchemy column types.

These types work on both PostgreSQL (production) and SQLite (tests).
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import JSON, String, types
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID


class PortableUUID(types.TypeDecorator[uuid.UUID]):
    """
    UUID column type that:
    - uses postgresql.UUID on PostgreSQL (native UUID storage)
    - stores as String(36) on SQLite (for tests)
    """

    impl = types.TypeEngine
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:  # noqa: ANN401
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value: Any, dialect: Any) -> Any:  # noqa: ANN401
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))
        # SQLite: store as string
        return str(value)

    def process_result_value(self, value: Any, dialect: Any) -> uuid.UUID | None:  # noqa: ANN401
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))


class PortableJSONB(types.TypeDecorator[Any]):
    """
    JSONB column type that:
    - uses postgresql.JSONB on PostgreSQL
    - uses JSON (stored as text) on SQLite
    """

    impl = types.TypeEngine
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:  # noqa: ANN401
        if dialect.name == "postgresql":
            return dialect.type_descriptor(JSONB())  # type: ignore[no-untyped-call]
        return dialect.type_descriptor(JSON())

    def process_bind_param(self, value: Any, dialect: Any) -> Any:  # noqa: ANN401
        return value

    def process_result_value(self, value: Any, dialect: Any) -> Any:  # noqa: ANN401
        return value
