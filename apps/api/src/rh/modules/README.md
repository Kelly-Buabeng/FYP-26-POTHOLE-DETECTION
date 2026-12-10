# Feature modules

The API is a **modular monolith** (PLAN.md §2, §11). Each business capability
lives in its own package under `rh/modules/`:

```
rh/modules/<module>/
├── __init__.py
├── api.py        # FastAPI routes only: parse input, call service, shape output
├── service.py    # business logic + DB access; raises rh.core.errors.* exceptions
├── models.py     # SQLAlchemy ORM models (subclass rh.core.db.Base)
├── schemas.py    # Pydantic request/response schemas (rh.core.schemas bases)
└── events.py     # (optional) domain events published to other modules / workers
```

Planned modules: `auth`, `users`, `reports`, `incidents`, `media`, `geo`,
`agencies`, `audit`, `moderation`, `notifications`. `health` is the reference example.
Sprint 1 models exist for `users`, `auth`, `agencies`, `reports`, `media` and `audit`.

## Rules

1. **Routes are thin.** `api.py` must not contain SQL or business rules. It
   depends on `SessionDep` (from `rh.core.db`), calls functions in `service.py`
   and returns schemas.
2. **Services own the transaction.** Sessions do not auto-commit; a service
   calls `await session.commit()` when its unit of work is complete.
3. **Errors are exceptions.** Raise `NotFoundError`, `ConflictError`,
   `ForbiddenError`, ... from `rh.core.errors`. Never return error dicts or raise
   `HTTPException` with ad-hoc bodies.
4. **No cross-module model imports.** A module never imports another module's
   `models.py` (or touches its tables) directly - it calls the other module's
   `service.py` functions, which return ORM objects or schemas. This keeps
   module boundaries clean enough to split later.
   *Exception:* the shared identity models (`User`, `Role`, and membership
   models in the `auth`/`users` module) may be imported anywhere, e.g. for
   foreign keys and `get_current_user`.
   SQLAlchemy `ForeignKey("users.id")` by table name is always fine.
5. **Register models.** Every `models.py` is imported in `rh/models.py`,
   otherwise Alembic and the test-suite won't see its tables.
6. **Register routes.** Every `api.py` exposes
   `router = APIRouter(prefix="/<plural-kebab-noun>", tags=["<module>"])`, which
   is included in `rh/api/v1/router.py`; add the tag description to
   `OPENAPI_TAGS` in `rh/main.py`.
7. **Tests** live in `apps/api/tests/<module>/` (or `tests/test_<module>.py`) and
   use the `client` / `db_session` fixtures from `tests/conftest.py`.
