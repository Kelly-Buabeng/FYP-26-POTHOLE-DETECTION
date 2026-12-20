# RoadWatch API

Core backend for the RoadWatch road hazard reporting platform: a **FastAPI modular
monolith** on Python 3.12, PostgreSQL 16 + PostGIS, SQLAlchemy 2 (async) and Alembic.
See [`PLAN.md`](../../PLAN.md) for the architecture and
[`docs/api/CONVENTIONS.md`](../../docs/api/CONVENTIONS.md) for the client-facing contract.

## Quick start

### Without Docker (local Python + local PostGIS)

Requirements: Python 3.12, PostgreSQL 16 with PostGIS 3.4, and optionally [uv](https://docs.astral.sh/uv/).

```bash
cd apps/api
make install                 # creates .venv from the hashed lock file (app + dev deps)
cp .env.example .env         # adjust DATABASE_URL / TEST_DATABASE_URL if needed
make migrate                 # alembic upgrade head (PostGIS + Sprint 1 schema)
make seed                    # roles, permissions, hazard categories, demo agency
make run                     # http://localhost:8000  (Swagger UI at /docs)
```

Create the databases once (as a Postgres superuser):

```sql
CREATE ROLE roadwatch LOGIN PASSWORD 'roadwatch';
CREATE DATABASE roadwatch OWNER roadwatch;
CREATE DATABASE roadwatch_test OWNER roadwatch;
-- in each database:
CREATE EXTENSION IF NOT EXISTS postgis;
```

### With Docker

From the repository root:

```bash
docker compose up --build    # db (postgis/postgis:16-3.4) + api on :8000
```

The `api` container waits for the database healthcheck, runs `alembic upgrade head`,
then starts uvicorn.

### Commands

| Command | What it does |
|---|---|
| `make install` | Create `.venv` and install app + dev deps from `requirements-dev.lock` |
| `make lock` | Re-resolve `requirements.lock` / `requirements-dev.lock` (hashed) after editing dependencies in `pyproject.toml`; commit both |
| `make check-lock` | Fail if the lock files are out of date (CI) |
| `make run` | Dev server with reload on :8000 |
| `make test` | `pytest -q` against `TEST_DATABASE_URL` |
| `make lint` | `ruff check` + `ruff format --check` + `mypy src` (CI gate) |
| `make format` | Auto-fix + format |
| `make migrate` | `alembic upgrade head` |
| `make seed` | Idempotent reference data (`python -m rh.seed`), see [Seed data](#seed-data) |
| `make makemigration m="add reports"` | Autogenerate the next sequential migration |
| `make check-migrations` | `alembic check` - fails if models and migrations differ |
| `make downgrade` | Roll back one migration |
| `make security` | bandit + pip-audit + the security regression tests ([Security](#security)) |

Without `make`, call the tools in `.venv/bin/` directly (e.g. `.venv/bin/pytest -q`).

## Configuration

All settings come from environment variables or `apps/api/.env` and are typed in
`rh.core.config.Settings`. [`.env.example`](.env.example) documents every variable.

| Variable | Default | Notes |
|---|---|---|
| `ENVIRONMENT` | `development` | `development` \| `test` \| `production` |
| `DEBUG` | `false` | Must be false in production |
| `APP_NAME` | `RoadWatch API` | |
| `API_V1_PREFIX` | `/api/v1` | |
| `LOG_LEVEL` | `INFO` | JSON logs to stdout |
| `DATABASE_URL` | `postgresql+asyncpg://roadwatch:roadwatch@localhost:5432/roadwatch` | Must use `+asyncpg` |
| `TEST_DATABASE_URL` | `.../roadwatch_test` | Used by pytest only |
| `DB_POOL_SIZE` / `DB_MAX_OVERFLOW` / `DB_ECHO` | `10` / `10` / `false` | |
| `CORS_ORIGINS` | `http://localhost:3000,http://localhost:8081` | Comma list or JSON list; `*` refused in production |
| `TRUSTED_HOSTS` | `*` | Host header allow-list; set the API host name(s) in production |
| `PUBLIC_BASE_URL` | `http://localhost:8000` | Base of absolute URLs in responses (never the request `Host`) |
| `ENABLE_API_DOCS` | on, off in production | `/docs`, `/redoc`, OpenAPI JSON |
| `MAX_REQUEST_BODY_BYTES` | `1048576` | Larger bodies get `413` (uploads use `MAX_UPLOAD_BYTES`) |
| `RATE_LIMIT_*` | see `.env.example` | `"<count>/<seconds>"` per IP / account / user |
| `RATE_LIMIT_BACKEND` | `memory` | `memory` (per process) or `redis` (shared; required with more than one worker). Redis down = `503 RATE_LIMITER_UNAVAILABLE` |
| `REDIS_URL` | `redis://localhost:6379/0` | Used by `RATE_LIMIT_BACKEND=redis`; also checked by `/api/v1/health/ready` |
| `JWT_SECRET_KEY` | insecure dev value | **Required** (>= 32 chars) in production; app refuses to start otherwise |
| `DATA_ENCRYPTION_KEY` | empty (derived from `JWT_SECRET_KEY`) | **Required** in production (>= 32 chars, not the JWT key). Encrypts staff 2FA secrets and keys the recovery-code and SMS-code hashes (`rh/core/keys.py`). Changing it forces staff to set up 2FA again |
| `PASSWORD_BREACH_CHECK` | empty (`hibp` in production, `local` elsewhere) | Refuse common/breached passwords (`422 PASSWORD_BREACHED`). `hibp` queries api.pwnedpasswords.com with only a 5-character hash prefix and fails open if it is unreachable; `local` uses a built-in list; `off` disables it |
| `MFA_CHALLENGE_TTL_SECONDS` | `300` | Time between a staff password and their 2FA code |
| `JWT_ALGORITHM` | `HS256` | `HS256` \| `HS384` \| `HS512` only |
| `JWT_ISSUER` / `JWT_AUDIENCE` | `roadwatch-api` / `roadwatch:<ENVIRONMENT>` | `iss` / `aud` claims, checked on every token (a token from another environment is refused) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` | |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | |
| `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD` | unset | Optional; `make seed` creates an administrator when both are set |

Never commit `.env`; production secrets come from a secrets manager (PLAN.md §9).

## Project structure

```
apps/api/
├── alembic.ini, migrations/        # Alembic (async); 0001 PostGIS, 0002 Sprint 1 schema
├── src/rh/
│   ├── main.py                     # create_app() factory + module-level `app`
│   ├── models.py                   # imports every module's models (Alembic/tests/app)
│   ├── seed.py                     # python -m rh.seed - idempotent reference data
│   ├── api/v1/router.py            # api_router - every module router is included here
│   ├── core/
│   │   ├── config.py               # Settings, get_settings()
│   │   ├── db.py                   # engine, get_session/SessionDep, Base, mixins
│   │   ├── errors.py               # AppError hierarchy + global exception handlers
│   │   ├── logging.py              # JSON logging, request-ID + access-log middleware
│   │   ├── middleware.py           # body-size limit + security headers
│   │   ├── ratelimit.py            # rate limiter (in-memory or Redis backend)
│   │   ├── schemas.py              # APIModel, RequestModel, Page[T], Pagination, ErrorResponse
│   │   └── security.py             # password hashing, JWT create/decode
│   └── modules/
│       ├── README.md               # the module pattern and its rules
│       ├── health/                 # reference module: api.py, service.py, schemas.py
│       ├── users/                  # User, Role, Permission models; rbac.py role/permission codes
│       ├── auth/                   # RefreshToken, OtpCode; dependencies.py (get_current_user, RBAC)
│       ├── agencies/               # Agency, Team, AgencyMembership
│       ├── reports/                # ReportCategory, Report, ReportStatusHistory, reference sequence
│       ├── media/                  # ReportMedia
│       └── audit/                  # AuditLog; service.record_audit()
└── tests/                          # pytest (conftest.py: client + db_session; factories.py)
```

### Module pattern

Each feature is a package `rh/modules/<module>/` with `api.py` (routes),
`service.py` (business logic), `models.py` (ORM), `schemas.py` (Pydantic) and
optionally `events.py`. Modules talk to each other through services, never through
each other's models (shared `User`/`Role` models are the exception). Full rules:
[`src/rh/modules/README.md`](src/rh/modules/README.md).

Adding a module, in short:

```python
# rh/modules/reports/api.py
router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("", response_model=Page[ReportOut])
async def list_reports(pagination: Pagination, session: SessionDep) -> Page[ReportOut]:
    items, total = await service.list_reports(session, pagination)
    return Page[ReportOut].create(items, total=total, params=pagination)


# rh/api/v1/router.py
from rh.modules.reports.api import router as reports_router

api_router.include_router(reports_router)

# rh/models.py
from rh.modules.reports import models as reports_models  # noqa: F401
```

## API conventions

These are the rules every endpoint follows. The short client-facing version is
[`docs/api/CONVENTIONS.md`](../../docs/api/CONVENTIONS.md).

### Versioning and paths

* All business endpoints live under **`/api/v1`**. Breaking changes go to `/api/v2`;
  additive changes (new optional fields, new endpoints) stay in v1.
* Unversioned: `GET /health` (load balancer), `/docs`, `/redoc`. OpenAPI JSON is at
  `/api/v1/openapi.json`. The docs and OpenAPI JSON are disabled in production unless
  `ENABLE_API_DOCS=true`.
* Resources are **plural, kebab-case nouns**: `/api/v1/reports`,
  `/api/v1/report-categories`, `/api/v1/reports/{report_id}/media`.
  Path parameters are snake_case (`{report_id}`).
* Actions that are not CRUD are sub-resources named as nouns:
  `POST /api/v1/incidents/{incident_id}/votes`.
* Methods: `GET` read, `POST` create (201 + body), `PATCH` partial update,
  `PUT` full replace (rarely), `DELETE` remove (204, no body).
  Use 202 for work accepted for async processing.

### Requests and responses

* JSON field names are **snake_case** (same as Python attributes) - no aliasing.
* Timestamps are ISO-8601 with timezone, stored and returned in UTC. IDs are UUIDs.
* Single resources are returned as a bare object (no `data` wrapper).
* Request bodies subclass `rh.core.schemas.RequestModel` (`extra="forbid"`, whitespace
  stripped). Response schemas subclass `APIModel` (`from_attributes=True`).
* Authenticated requests send `Authorization: Bearer <access_token>`.
* Every response carries `X-Request-ID`; clients may send their own
  (`[A-Za-z0-9._-]{1,128}`) to correlate logs.

### Pagination

List endpoints take `?page=1&page_size=20` (`page >= 1`, `1 <= page_size <= 100`)
via the `Pagination` dependency and return `Page[T]`:

```json
{"items": [...], "total": 42, "page": 1, "page_size": 20}
```

Filters are plain query parameters (`?status=open&category=pothole`); sorting uses
`?sort=-created_at` (prefix `-` for descending) where supported.

### Errors

Every error - raised by our code, by validation, by routing, or unhandled - returns:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [{"field": "body.title", "message": "Field required", "type": "missing"}],
    "request_id": "6f1c0e..."
  }
}
```

`details` is `null` or a list of `{field, message, type}` objects. 500 responses
never include exception text; look the `request_id` up in the logs.

| HTTP | `code` | Raised by |
|---|---|---|
| 400 | `BAD_REQUEST` | `AppError` |
| 401 | `UNAUTHORIZED` / `NOT_AUTHENTICATED` / `INVALID_TOKEN` / `TOKEN_EXPIRED` | `UnauthorizedError`, `decode_token`, `get_current_user` |
| 403 | `FORBIDDEN` / `ACCOUNT_DISABLED` / `INSUFFICIENT_PERMISSIONS` | `ForbiddenError`, auth dependencies |
| 404 | `NOT_FOUND` | `NotFoundError`, unknown routes |
| 405 | `METHOD_NOT_ALLOWED` | wrong method on a route |
| 409 | `CONFLICT` | `ConflictError` |
| 422 | `VALIDATION_ERROR` | Pydantic validation, `ValidationAppError` |
| 413 | `PAYLOAD_TOO_LARGE` | `BodySizeLimitMiddleware` (`MAX_REQUEST_BODY_BYTES`) |
| 429 | `RATE_LIMITED` | `rh.core.ratelimit.enforce` (with `Retry-After`) |
| 500 | `INTERNAL_ERROR` | any unhandled exception |
| 503 | `SERVICE_UNAVAILABLE` | `ServiceUnavailableError` (e.g. DB down) |

Modules may add specific codes by passing `code=`, e.g.
`ConflictError("Phone already registered", code="PHONE_TAKEN")`. Codes are
UPPER_SNAKE_CASE, stable, and documented in the module's endpoint docstrings.

### Validation standards

* Validate at the edge with Pydantic schemas; business rules that need the DB
  raise `ValidationAppError` / `ConflictError` from the service.
* Request bodies use `RequestModel` (`extra="forbid"`): unknown fields are a 422.
* Every `str` field has an explicit `max_length` (and `min_length=1` if required).
  Numbers have bounds (`ge`/`le`). Use `Literal`/`StrEnum` for fixed choices.
* Coordinates: `lat` in `[-90, 90]`, `lng` in `[-180, 180]`; geometry stored as
  SRID 4326.
* Never accept IDs of the acting user from the body - take them from the token.

## Logging

Logs are JSON lines on stdout (`timestamp`, `level`, `logger`, `message`,
`request_id`, plus `extra=` fields). Each request produces one `rh.access` line with
`method`, `path`, `status`, `duration_ms`, `request_id`. Use
`logging.getLogger(__name__)` and pass structured context via `extra={...}`.
Never log passwords, tokens, OTPs or full phone numbers.

## Database and migrations

* Models: `rh/modules/<module>/models.py`, subclass `rh.core.db.Base` and use
  `UUIDPrimaryKeyMixin` / `TimestampMixin`. Table names are plural snake_case
  (`report_categories`). Constraint names come from the naming convention in
  `rh/core/db.py`.
* Import every models module in `rh/models.py`.
* Create a migration:

  ```bash
  make makemigration m="add reports"   # -> migrations/versions/0002_add_reports.py
  # review the generated file (autogenerate is not perfect), then
  make migrate
  make check-migrations                # should print "No new upgrade operations detected."
  ```

* Revision ids are sequential 4-digit strings (`0001`, `0002`, ...). If two branches
  both add `0002`, renumber one and fix its `down_revision` before merging.
* PostGIS/tiger/topology system tables are ignored by autogenerate. Geometry columns
  and spatial indexes are rendered via GeoAlchemy2's Alembic helpers.
* Enums are native PostgreSQL ENUM types declared with `rh.core.db.pg_enum(MyStrEnum,
  "type_name")` (stores the lowercase values). Autogenerate does not detect new enum
  values or standalone sequences: add `ALTER TYPE ... ADD VALUE` / `CreateSequence`
  by hand (see `0002_initial_schema.py` for the pattern).

## Data model

Full ER diagram, enums and integrity rules: [`docs/api/DATA_MODEL.md`](../../docs/api/DATA_MODEL.md).

| Table | Module (`rh.modules.*`) | Purpose |
|---|---|---|
| `users` | `users.models.User` | Citizens, agency staff, admins. Email and/or E.164 phone; optional password (OTP-only citizens) |
| `roles` / `permissions` | `users.models.Role` / `Permission` | RBAC; codes in `users.rbac` (`RoleCode`, `PermissionCode`) |
| `user_roles` / `role_permissions` | `users.models` association tables | Many-to-many links (composite PKs) |
| `refresh_tokens` | `auth.models.RefreshToken` | Issued refresh tokens (`id` = `jti`), rotation chain, revocation |
| `otp_codes` | `auth.models.OtpCode` | Hashed SMS one-time codes (`login`, `verify_phone`) |
| `agencies` | `agencies.models.Agency` | GHA, DUR, MMDAs, ... (`agency_type` enum) |
| `teams` | `agencies.models.Team` | Teams inside an agency |
| `agency_memberships` | `agencies.models.AgencyMembership` | Staff user -> agency (+ optional team of the *same* agency) |
| `report_categories` | `reports.models.ReportCategory` | Hazard categories and subtypes (`parent_id`), expiry, dedup radius |
| `reports` | `reports.models.Report` | A citizen report: reference, category, `geography(Point)` location, status, priority, assignment |
| `report_status_history` | `reports.models.ReportStatusHistory` | Append-only status transitions |
| `report_media` | `media.models.ReportMedia` | Photos/videos in object storage and their upload/processing state |
| `audit_logs` | `audit.models.AuditLog` | Who did what to which entity (`audit.service.record_audit`) |

Sequence `report_reference_seq` feeds human-readable report references
(`RW-2026-000123`): `await session.scalar(report_reference_seq.next_value())`.

## Seed data

`make seed` (= `python -m rh.seed`, against `DATABASE_URL`) upserts reference data and is
safe to re-run:

* the four roles, the permissions and the role -> permission mapping from
  `rh/modules/users/rbac.py` (the mapping is authoritative: stale grants are removed);
* every hazard category and subtype of PLAN.md §4 with `requires_photo`, default priority,
  `expires_after_hours` (obstruction 6, accident 3, flooding 24) and `dedup_radius_m`
  (pothole 15, obstruction 50, accident 100, flooding 150, infrastructure/pedestrian 25,
  traffic signal none);
* the demo agency `UG-ESTATES` (University of Ghana Estates, Greater Accra) with a
  "Roads Maintenance" team;
* an administrator account, only when `SEED_ADMIN_EMAIL` and `SEED_ADMIN_PASSWORD` are
  set. Re-running only ensures the role; an existing password is never overwritten.

```bash
SEED_ADMIN_EMAIL=admin@example.com SEED_ADMIN_PASSWORD='a-long-password' make seed
```

In code/tests: `from rh.seed import seed_reference_data` (or `seed_rbac`,
`seed_categories`, `seed_demo_agency`, `seed_admin_user`) - they flush, the caller commits.

## Authentication

Endpoint reference with examples and every error code (for client developers):
[`docs/api/AUTH.md`](../../docs/api/AUTH.md).

* **Citizens** sign up with email + password (`POST /api/v1/auth/register`) or with
  their phone number and an SMS code (`POST /api/v1/auth/otp/request` then
  `/otp/verify`, which creates the account on first use). **Staff** accounts are
  created by an administrator (`POST /api/v1/users`) and sign in with email + password
  (`POST /api/v1/auth/login`) **plus two-step login** (TOTP authenticator app,
  `rh/modules/auth/mfa.py`): the password returns a 5-minute challenge, the first
  sign-in enrols an app (`/auth/2fa/setup` + `/enable`, 10 recovery codes), later ones
  send a code to `/auth/2fa/verify`. Staff tokens without the `mfa` claim are refused
  (`401 MFA_REQUIRED`). Administrators reset a lost phone with
  `POST /api/v1/users/{id}/2fa/reset`.
* **Tokens:** JWT access token (15 min, `Authorization: Bearer`) + refresh token
  (7 days). Each refresh token has a `refresh_tokens` row (`id` = `jti`; the token
  itself is never stored). `POST /auth/refresh` is single use and rotates the pair;
  presenting an already-used token revokes all of the user's refresh tokens
  (`401 TOKEN_REUSED`). Logout, password change and deactivation revoke refresh tokens;
  access tokens are re-checked against the database on every request, so deactivation
  and role changes apply immediately, and carry a `ver` claim compared with
  `users.token_version`, which password change and deactivation bump (old access
  tokens then get `401 INVALID_TOKEN`).
* **Rate limits:** login (per IP, and per account after wrong passwords), register,
  refresh, OTP request/verify (per IP), report and upload creation (per user); `429
  RATE_LIMITED` + `Retry-After`. See [Security](#security).
* **Passwords:** Argon2id (`rh.core.security`); 10-128 characters, not only digits
  (`rh.modules.auth.validators`). Login failures return one generic
  `401 INVALID_CREDENTIALS` and run a dummy hash verification for unknown accounts.
* **OTP:** 6 digits, 5-minute expiry, 5 attempts per code, one request per phone per
  60 s and 5 per hour (`429 OTP_RATE_LIMITED` + `Retry-After`), at most 10 wrong codes
  per phone per hour across codes (`429 OTP_ATTEMPTS_EXCEEDED`). Stored as HMAC-SHA256 with a key derived
  from `DATA_ENCRYPTION_KEY` (`rh/core/keys.py`; rationale in `rh/modules/auth/otp.py`). SMS goes through the
  `SmsSender` protocol (`rh/modules/auth/sms.py`): `SMS_PROVIDER=console` logs the code
  in development; Hubtel/Arkesel are documented stubs. Tests replace the sender with
  `tests.factories.FakeSmsSender` via `app.dependency_overrides[get_sms_sender]`.
* **Audit:** `auth.register`, `auth.login` (with `method`), `auth.login_failed` (masked
  identifier), `auth.token_reuse_detected`, `auth.mfa_challenge`,
  `auth.mfa_enrollment_started`, `auth.mfa_enabled`, `auth.mfa_failed`, `user.created`,
  `user.roles_changed`, `user.status_changed`, `user.password_changed`, `user.mfa_reset`,
  `user.mfa_recovery_codes_regenerated`.
* **Module layout:** `auth/api.py` + `service.py` (use cases), `tokens.py` (issue /
  rotate / revoke), `mfa.py` + `totp.py` (two-step login), `otp.py`, `sms.py`, `validators.py` (password policy, email/phone
  normalisation); `users/api.py` + `service.py` (profile, admin, roles).

## Authentication dependencies

`rh/modules/auth/dependencies.py` is the contract every module uses to protect routes:

```python
from rh.modules.auth.dependencies import CurrentUser, OptionalUser, require_permissions, require_roles
from rh.modules.users.rbac import PermissionCode, RoleCode

@router.get("/me")
async def me(user: CurrentUser): ...                       # 401 without a valid token

@router.post("", dependencies=[Depends(require_permissions(PermissionCode.REPORTS_CREATE))])
async def create(...): ...                                 # 403 INSUFFICIENT_PERMISSIONS
```

| Error | When |
|---|---|
| 401 `NOT_AUTHENTICATED` | no `Authorization: Bearer` header |
| 401 `INVALID_TOKEN` / `TOKEN_EXPIRED` | bad/expired/refresh token, or the user no longer exists |
| 403 `ACCOUNT_DISABLED` | `users.is_active` is false |
| 403 `INSUFFICIENT_PERMISSIONS` | `require_roles` (any of) / `require_permissions` (all of) failed |

## Reports & media

Endpoint reference with example JSON, statuses and error codes (the frontend contract):
[`docs/api/REPORTS.md`](../../docs/api/REPORTS.md).

| Endpoint | Auth | Module |
|---|---|---|
| `GET /api/v1/report-categories` | public | `reports.api.categories_router` |
| `POST /api/v1/uploads` | `reports:create` | `media.api` |
| `PUT /api/v1/uploads/{media_id}/content` | owner; **local storage only** | `media.api` |
| `POST /api/v1/uploads/{media_id}/complete` | owner | `media.api` |
| `POST /api/v1/reports` | `reports:create` | `reports.api` |
| `GET /api/v1/reports/me` | `reports:read_own` | `reports.api` |
| `GET /api/v1/reports` | `reports:read_agency` (scoped) or `reports:read_all` | `reports.api` |
| `GET /api/v1/reports/{report_ref}` (+ `/history`) | owner, agency staff, `reports:read_all` | `reports.api` |

* **Reports** (`rh/modules/reports/`): `service.py` holds creation (category/subcategory
  resolution, Ghana check in `geo.py` - a bounding box for now, TODO national polygon -,
  references `RW-{YYYY}-{seq:06d}` in `references.py`, status history + `report.created`
  audit row, idempotency on `(reporter_id, client_request_id)`) and the visibility rules.
  Others' reports return 404 `REPORT_NOT_FOUND`, never 403.
* **Media** (`rh/modules/media/`): `storage.py` defines the `StorageBackend` protocol,
  `LocalStorageBackend` (dev/tests; uploads go through the API) and `S3StorageBackend`
  (boto3 presigned `POST` with a size/type policy by default, or presigned `PUT` with
  `STORAGE_UPLOAD_METHOD=put` for R2). `cleanup.py` deletes abandoned uploads: run
  `python -m rh.modules.media.cleanup` hourly (cron or a scheduled container). Routes get it via the `get_storage` dependency;
  tests override it (`tests.factories.use_local_storage(app, tmp_path)`).
* Settings (`STORAGE_*`, `UPLOAD_URL_TTL_SECONDS`, `MAX_UPLOAD_BYTES`,
  `ALLOWED_UPLOAD_CONTENT_TYPES`, `REPORTS_REQUIRE_PHOTO`) are documented in
  [`.env.example`](.env.example). `REPORTS_REQUIRE_PHOTO` defaults to `false` until the
  apps ship photo capture; when `true`, categories with `requires_photo` need a photo.
* Not yet implemented (Sprint 2+ / ML worker): thumbnails, face/plate blurring, EXIF and
  GPS consistency checks, image moderation, pothole detection, serving local files
  (`media[].url` is `null` with local storage).

## Security

Security review, findings and the deferred items:
[`docs/security/SECURITY_REVIEW.md`](../../docs/security/SECURITY_REVIEW.md). In short:

* Rate limits (`rh/core/ratelimit.py`): pluggable `RateLimiter`. The default in-memory
  backend is **per process** (with N workers the effective limit is N x, counters reset
  on restart); `RATE_LIMIT_BACKEND=redis` shares atomic sliding-window counters across
  all processes (one Lua script per check) and fails closed if Redis is down. Behind a proxy run uvicorn with
  `--proxy-headers --forwarded-allow-ips=<proxy IP>` so the client IP is correct.
* Middleware (`rh/core/middleware.py`): request body limit (413), security headers
  (`nosniff`, `X-Frame-Options: DENY`, strict CSP on API responses, `Referrer-Policy`,
  `Cache-Control: no-store`, HSTS in production). CORS without credentials.
* Production settings guard: strong `JWT_SECRET_KEY` and a separate `DATA_ENCRYPTION_KEY`,
  `DEBUG=false`, no `*` CORS origin;
  API docs off by default. Also set `TRUSTED_HOSTS` and `PUBLIC_BASE_URL`.
* CI: `.github/workflows/api.yml` runs on every pull request touching the API: lock
  check, lint + mypy, migrations (up, down to base, up, drift check), the full test suite
  against PostGIS + Redis, `make security`, and a Docker build. The image installs from
  `requirements.lock` with `--require-hashes`.
* `make security` runs bandit, pip-audit and `tests/security/` (regression tests, one
  file per area, named after the finding IDs).

## Testing

`make test` runs pytest against `TEST_DATABASE_URL` (the dev DB is never touched).
Fixtures in `tests/conftest.py`:

* `client` - `httpx.AsyncClient` against a fresh `create_app()`.
* `db_session` - `AsyncSession` inside a transaction that is rolled back after every
  test (code that calls `commit()` only releases a savepoint). The app's
  `get_session` dependency is overridden to use the same session, so rows inserted
  in a test are visible through `client`.
* Tables (plus enum types and the reference sequence) are created from `Base.metadata`
  once per test session (after enabling PostGIS) and dropped at the end.
* `tests/factories.py`: `create_user(session, roles=["supervisor"], password=None)`
  (ensures roles/permissions exist), `auth_headers(user)` -> `{"Authorization": "Bearer ..."}`,
  `create_category(...)`, `create_report(...)`.

```python
async def test_create_report(client, db_session):
    db_session.add(ReportCategory(name="pothole"))
    await db_session.flush()
    response = await client.post("/api/v1/reports", json={...})
    assert response.status_code == 201
```
