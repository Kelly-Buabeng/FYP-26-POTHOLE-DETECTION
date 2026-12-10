"""Database engine, sessions, declarative ``Base`` and reusable model mixins.

Where models live
-----------------
* ORM models live in ``rh/modules/<module>/models.py`` and subclass :class:`Base`
  (plus the mixins below as needed)::

      from sqlalchemy import String
      from sqlalchemy.orm import Mapped, mapped_column

      from rh.core.db import Base, TimestampMixin, UUIDPrimaryKeyMixin

      class ReportCategory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
          __tablename__ = "report_categories"   # plural snake_case
          name: Mapped[str] = mapped_column(String(100), unique=True)

* Every models module MUST be imported in ``rh/models.py`` - the single import
  point used by Alembic autogenerate (and by the test-suite's ``create_all``).
  A model that is not imported there is invisible to migrations.

Sessions
--------
Routes get a session through the :func:`get_session` dependency (or the
``SessionDep`` alias). Sessions do **not** auto-commit: the service layer calls
``await session.commit()`` when its unit of work is complete. Uncommitted work
is rolled back when the request ends (and on any exception).
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from datetime import datetime
from enum import Enum
from typing import Annotated

from fastapi import Depends
from sqlalchemy import DateTime, MetaData, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from rh.core.config import Settings, get_settings

# Deterministic constraint names -> stable, reviewable Alembic migrations.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base for every ORM model.

    ``eager_defaults=True`` makes the ORM fetch server-generated values (e.g.
    ``created_at`` on INSERT and ``updated_at`` on UPDATE) with ``RETURNING`` during
    the flush, so reading them afterwards never triggers a lazy load (which would
    fail under asyncio).
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    __mapper_args__ = {"eager_defaults": True}  # noqa: RUF012


def pg_enum(enum_cls: type[Enum], name: str) -> SAEnum:
    """A native PostgreSQL ENUM type storing the Python enum's *values*.

    All enums in the schema use this helper so the database labels are the
    lowercase string values (``"submitted"``), not the member names::

        status: Mapped[ReportStatus] = mapped_column(pg_enum(ReportStatus, "report_status"))

    Reuse the same type object when one enum backs several columns. Adding a value
    later needs a hand-written migration (``ALTER TYPE ... ADD VALUE``).
    """
    return SAEnum(
        enum_cls,
        name=name,
        values_callable=lambda members: [member.value for member in members],
        validate_strings=True,
    )


class UUIDPrimaryKeyMixin:
    """``id`` UUID primary key generated application-side (uuid4)."""

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)


class TimestampMixin:
    """Timezone-aware ``created_at`` / ``updated_at`` maintained by the database."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


# ----------------------------------------------------------------------------- engine

_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def create_engine(settings: Settings) -> AsyncEngine:
    return create_async_engine(
        settings.database_url,
        echo=settings.db_echo,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=True,
    )


def get_engine() -> AsyncEngine:
    """Return the process-wide engine, creating it lazily from settings."""
    global _engine, _sessionmaker
    if _engine is None:
        _engine = create_engine(get_settings())
        _sessionmaker = async_sessionmaker(_engine, expire_on_commit=False, autoflush=False)
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    get_engine()
    assert _sessionmaker is not None  # noqa: S101
    return _sessionmaker


async def dispose_engine() -> None:
    """Close all pooled connections (called on application shutdown)."""
    global _engine, _sessionmaker
    if _engine is not None:
        await _engine.dispose()
    _engine = None
    _sessionmaker = None


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding an :class:`AsyncSession` for one request."""
    async with get_sessionmaker()() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


SessionDep = Annotated[AsyncSession, Depends(get_session)]
"""Type alias for route signatures: ``session: SessionDep``."""
