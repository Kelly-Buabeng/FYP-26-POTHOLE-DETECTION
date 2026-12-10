"""Alembic environment (async engine).

* The database URL comes from ``rh.core.config.Settings`` (``DATABASE_URL`` env
  var / ``.env``), never from ``alembic.ini``. Override per command with
  ``alembic -x db_url=postgresql+asyncpg://... upgrade head``.
* ``target_metadata`` is ``Base.metadata`` after importing ``rh.models`` - make
  sure every module's models are imported there.
* PostGIS / tiger / topology system tables are ignored by autogenerate.
"""

from __future__ import annotations

import asyncio
from logging.config import fileConfig

from alembic import context
from geoalchemy2 import alembic_helpers
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

import rh.models  # noqa: F401 - registers all models on Base.metadata
from rh.core.config import get_settings
from rh.core.db import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

db_url = context.get_x_argument(as_dictionary=True).get("db_url") or get_settings().database_url
config.set_main_option("sqlalchemy.url", db_url.replace("%", "%%"))

target_metadata = Base.metadata

# Schemas/tables owned by PostGIS and its companion extensions.
IGNORED_SCHEMAS = frozenset({"tiger", "tiger_data", "topology"})
IGNORED_TABLES = frozenset(
    {
        "spatial_ref_sys",
        "geometry_columns",
        "geography_columns",
        "raster_columns",
        "raster_overviews",
        "topology",
        "layer",
        "us_gaz",
        "us_lex",
        "us_rules",
    }
)


def include_object(obj, name, type_, reflected, compare_to):
    if type_ == "table" and (
        name in IGNORED_TABLES or getattr(obj, "schema", None) in IGNORED_SCHEMAS
    ):
        return False
    return alembic_helpers.include_object(obj, name, type_, reflected, compare_to)


def _configure_kwargs() -> dict:
    return {
        "target_metadata": target_metadata,
        "compare_type": True,
        "include_object": include_object,
        # GeoAlchemy2 helpers: correct rendering of geometry columns + spatial indexes.
        "process_revision_directives": alembic_helpers.writer,
        "render_item": alembic_helpers.render_item,
    }


def run_migrations_offline() -> None:
    """Emit SQL to stdout (``alembic upgrade head --sql``)."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        **_configure_kwargs(),
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, **_configure_kwargs())
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
