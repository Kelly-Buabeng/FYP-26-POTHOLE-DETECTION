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
from sqlalchemy import pool, text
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


# Tables created by extensions in the connected database (filled in online mode). The
# postgis/postgis Docker image installs postgis_tiger_geocoder and postgis_topology and
# puts their schemas on the search_path, so their tables show up as if they were ours.
_extension_tables: set[str] = set()

_EXTENSION_TABLES_SQL = text(
    """
    SELECT c.relname
    FROM pg_depend d
    JOIN pg_class c ON c.oid = d.objid
    WHERE d.classid = 'pg_class'::regclass AND d.deptype = 'e'
    """
)


def _is_foreign(name: str | None, schema: str | None) -> bool:
    return schema in IGNORED_SCHEMAS or name in IGNORED_TABLES or name in _extension_tables


def include_object(obj, name, type_, reflected, compare_to):
    if type_ == "table" and _is_foreign(name, getattr(obj, "schema", None)):
        return False
    table = getattr(obj, "table", None)
    if type_ in {"index", "column", "unique_constraint", "foreign_key_constraint"} and (
        table is not None and _is_foreign(table.name, table.schema)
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
    _extension_tables.update(connection.execute(_EXTENSION_TABLES_SQL).scalars())
    # End the transaction that query opened, so Alembic begins (and commits) its own;
    # otherwise it would treat it as an outer transaction and never commit.
    connection.commit()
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
