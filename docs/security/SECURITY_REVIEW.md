# RoadWatch API security review

| | |
|---|---|
| Date | 2026-12-10 |
| Scope | `apps/api/` (all code under `src/rh/`, `migrations/`, `tests/`), `apps/api/Dockerfile`, `apps/api/.env.example`, `docker-compose.yml`, at commit `ed20d72` (Sprint 1: auth, users, report categories, reports, uploads) |
| Baseline | OWASP API Security Top 10 (2023), OWASP ASVS 4.0.3 Level 2, PLAN.md §8 (trust & safety) and §9 (security baseline), Ghana Data Protection Act 2012 (data minimisation) |
| Result | 13 findings fixed (2 High, 2 Medium, 8 Low, 1 Info); 15 items accepted or deferred with recommendations (staff 2FA is the most important open item) |
| Follow-up (2026-12-19) | D-01 (staff two-step login, High), D-02 (shared rate limits), D-04 (upload size and cleanup), D-08 (key reuse), D-09 (token audience), D-07 (breached passwords), D-11 (input bounds), D-18 (lock file) and D-19 (CI) closed. See [Follow-up (2026-12-19)](#follow-up-2026-12-19-deferred-items-closed). |
| Full audit (2026-12-13) | Whole-codebase audit with live black-box testing of all 27 operations (151 checks against a running server + real PostGIS). 5 more findings fixed (RW-SEC-14 .. RW-SEC-18: 4 Medium, 1 Low) plus 6 mypy errors; 6 more items deferred (D-16 .. D-21). See [Full audit (2026-12-13)](#full-audit-2026-12-13). |

## Method and tools

1. **Automated scans** (run again after the fixes; results below):
   * bandit 1.9.4 (`bandit -r src`, triage of every finding; `-ll` for the gate),
   * pip-audit 2.10.1 against the installed environment (PyPI advisory DB),
   * ruff 0.17.6 with the `S` (flake8-bandit) rules (already part of `ruff check`).
2. **Manual review** of every endpoint, service, dependency and the deployment files
   against the OWASP API Top 10 and ASVS L2 (authentication V2, sessions V3, access
   control V4, validation V5, stored data V6/V8, logging V7, files V12, API V13,
   configuration V14).
3. **Proof**: each confirmed issue got a regression test in `apps/api/tests/security/`
   that was run against the unfixed code first (it failed), then fixed, then re-run
   (it passes). Guard tests for behaviour that was already correct pin it for the future.
4. Smoke test of the real server (uvicorn) for headers and the body limit.

Environment: Python 3.12.3, FastAPI 0.166.0, Starlette 1.10.0, PyJWT 2.15.1,
pwdlib 0.4.2 / argon2-cffi 25.1.0, SQLAlchemy 2.0.59, uvicorn 0.56.0, boto3 1.44.22,
PostgreSQL 16 + PostGIS 3.4, pytest 9.2.0.

### Scan results (after the fixes)

| Tool | Result |
|---|---|
| bandit (`-ll`, medium and high) | 0 issues |
| bandit (all) | 7 Low, all accepted: 6 x B101 `assert` used only for type narrowing after an explicit check (never as a security check, so `python -O` changes nothing), 1 x B105 for the documented development placeholder `INSECURE_DEFAULT_JWT_SECRET`, which production refuses at start-up. No `# nosec` was needed. |
| pip-audit | No known vulnerabilities (only the local editable package itself is skipped) |
| ruff `S` rules | All checks passed |

## Findings

Severity reflects likelihood x impact for this deployment (a public citizen app plus
staff accounts that do not have 2FA yet).

| ID | Title | OWASP API 2023 | Severity (why) | Affected files | Status | Tests |
|---|---|---|---|---|---|---|
| RW-SEC-01 | No rate limiting on login, register, refresh, OTP, report and upload endpoints | API4 Unrestricted Resource Consumption, API2 Broken Authentication | **High** - unlimited online password guessing / credential stuffing against staff accounts without 2FA, and unlimited SMS sends from one client | `core/ratelimit.py` (new), `auth/api.py`, `reports/api.py`, `media/api.py`, `core/config.py`, `main.py` | Fixed | `test_sec_ratelimit.py` (all) |
| RW-SEC-02 | OTP attempt limit reset by requesting a new code; no per-phone send cap | API2, API4 | **High** - 5 guesses per code and a new code every 60 s = 7,200 guesses/day per phone (~0.7 %/day per phone, so a few account takeovers per day when many phones are attacked), plus unbounded SMS cost | `auth/service.py`, `core/config.py` | Fixed | `test_sec_otp.py::test_new_codes_do_not_reset_the_failed_attempt_budget`, `::test_sends_per_phone_are_capped_per_window`, `::test_send_cap_resets_after_the_window` |
| RW-SEC-03 | Access tokens stay valid after a password change, and revive when a deactivated account is re-activated | API2 | **Medium** - a stolen access token keeps working for up to 15 min after the victim changes the password; bounded by the access-token lifetime | `users/models.py`, `auth/tokens.py`, `auth/dependencies.py`, `users/service.py`, migration `0003_security_hardening.py` | Fixed | `test_sec_tokens.py::test_password_change_revokes_existing_access_tokens`, `::test_reactivation_does_not_revive_old_access_tokens` |
| RW-SEC-04 | No request body size limit | API4 | **Medium** - any anonymous client can make the API buffer and parse arbitrarily large JSON bodies (memory/CPU exhaustion) | `core/middleware.py` (new), `main.py` | Fixed | `test_sec_http.py::test_oversized_json_body_is_rejected_with_413`, `::test_oversized_chunked_body_without_content_length_is_rejected`, `::test_normal_bodies_still_work` |
| RW-SEC-05 | Upload URL built from the request `Host` header (host-header injection) | API8 Security Misconfiguration | **Low** - the client PUTs the photo *and its bearer token* to that URL, but only the local (development) storage backend returns API URLs and the attacker must control the Host header the victim's request carries | `media/api.py`, `core/config.py` | Fixed | `test_sec_uploads.py::test_upload_url_ignores_spoofed_host_header` |
| RW-SEC-06 | No security headers; auth responses cacheable | API8 | **Low** - JSON API, but token/PII responses could be stored by browsers or shared proxies, MIME sniffing and framing were not prevented | `core/middleware.py`, `main.py` | Fixed | `test_sec_http.py::test_security_headers_on_api_responses`, `::test_api_responses_are_not_cached`, `::test_hsts_in_production`, `::test_docs_still_render_in_development` |
| RW-SEC-07 | Swagger UI, ReDoc and the OpenAPI schema always exposed, also in production | API9 Improper Inventory Management | **Low** - information disclosure only (full endpoint map) | `main.py`, `core/config.py` | Fixed | `test_sec_http.py::test_api_docs_disabled_in_production`, `::test_api_docs_setting_defaults`, `::test_api_docs_can_be_enabled_in_production` |
| RW-SEC-08 | CORS sent `Allow-Credentials: true` and accepted `*` in production; no Host allow-list | API8 | **Low** - auth uses bearer headers, not cookies, so credentials were never needed; with `CORS_ORIGINS=*` Starlette reflects any origin on credentialed requests | `main.py`, `core/config.py` | Fixed | `test_sec_http.py::test_production_refuses_wildcard_cors`, `::test_cors_does_not_allow_credentials`, `::test_cors_rejects_unknown_origin`, `::test_trusted_hosts_rejects_unknown_host` |
| RW-SEC-09 | Failed-login audit rows stored the raw identifier (emails/phones of people without an account, passwords typed into the identifier field) | API3-adjacent data exposure; ASVS V7.1.1, V8.3.4 | **Low** - personal data in a long-lived table, readable by future `audit:read` users | `auth/service.py` | Fixed | `test_sec_audit.py::test_failed_login_audit_masks_identifier`, `::test_mask_identifier` |
| RW-SEC-10 | `JWT_ALGORITHM` accepted any string (`none`, `RS256`, ...) | API8 | **Low** - requires an operator misconfiguration; the default `HS256` was already pinned on decode | `core/config.py` | Fixed | `test_sec_tokens.py::test_only_hmac_jwt_algorithms_are_configurable` (+ guards `::test_alg_none_and_wrong_alg_tokens_are_rejected`, `::test_missing_required_claims_rejected`, `::test_refresh_token_is_not_an_access_token`) |
| RW-SEC-11 | S3 uploads confirmed without checking the stored content (magic bytes) | API8; ASVS V12.2.1 | **Low** - objects are stored with the signed `image/*` Content-Type, so browsers would not render them as HTML, but non-image or polyglot files could reach staff and the ML worker | `media/service.py`, `media/storage.py` | Fixed | `test_sec_uploads.py::test_s3_complete_rejects_content_that_is_not_the_declared_image`, `::test_s3_complete_accepts_real_jpeg` |
| RW-SEC-12 | `docker-compose.yml` published PostgreSQL and the API on all interfaces with public development credentials; `server: uvicorn` banner | API8 | **Low** - development file, but anyone on the same network could log in to the database or forge tokens with the public dev JWT secret | `docker-compose.yml`, `apps/api/Dockerfile` | Fixed | Verified with `docker compose config` (ports `127.0.0.1:5432` / `127.0.0.1:8000`) and a uvicorn smoke test |
| RW-SEC-13 | Dependency minimums allowed vulnerable versions (`fastapi>=0.115` permits Starlette < 0.40, `pyjwt>=2.9` permits 2.10.0) | API8 (vulnerable components) | **Info** - the installed environment is clean (pip-audit); only a fresh install that resolves old versions would be affected | `apps/api/pyproject.toml` | Fixed | `uv pip check` + pip-audit |

### RW-SEC-01 Rate limiting

**Impact.** Nothing limited password guessing (per IP or per account), registrations,
refresh calls, OTP sends to many different phone numbers from one client (SMS pumping:
each SMS costs money), OTP guesses spread across phones, or report/upload creation
(PLAN.md §8 asks for e.g. 10 reports/hour).

**Fix.** `rh/core/ratelimit.py` adds a pluggable `RateLimiter` protocol (`hit`, `peek`,
`reset`) with an in-memory sliding-window backend and `enforce()` / `record()` helpers
that raise `429 RATE_LIMITED` with `Retry-After`. The limiter lives on
`app.state.rate_limiter`. Limits are settings (`"<count>/<seconds>"`):

| Setting | Default | Key |
|---|---|---|
| `RATE_LIMIT_LOGIN_IP` | 20 / 5 min | client IP |
| `RATE_LIMIT_LOGIN_ACCOUNT` | 10 wrong passwords / 15 min | normalised email/phone (only failures count; while over the limit even the right password gets 429) |
| `RATE_LIMIT_REGISTER_IP` | 10 / hour | client IP |
| `RATE_LIMIT_OTP_REQUEST_IP` | 10 / hour | client IP (any phone) |
| `RATE_LIMIT_OTP_VERIFY_IP` | 30 / 15 min | client IP |
| `RATE_LIMIT_REFRESH_IP` | 60 / 5 min | client IP |
| `RATE_LIMIT_REPORTS_USER` | 20 / hour | user id |
| `RATE_LIMIT_UPLOADS_USER` | 60 / hour | user id |

**Honest limits of this fix:** the in-memory backend is per process. With N uvicorn
workers or N replicas the effective limit is N times higher, and counters reset on
restart. That is fine for development and a single-process deployment; for more, use the Redis backend (D-02, fixed). The
key is `request.client.host`, which is only the real client IP when uvicorn runs with
`--proxy-headers --forwarded-allow-ips=<proxy IP>` behind the reverse proxy.

### RW-SEC-02 OTP guess budget and send caps

**Impact.** `OTP_MAX_ATTEMPTS` was counted per code and a new code could be requested
every 60 s, each with 5 fresh attempts. Per-phone sends were unlimited over time.

**Fix.** Per-phone limits over a sliding window (`OTP_WINDOW_SECONDS`, default 1 h),
computed from the `otp_codes` table so they hold across processes and restarts:
at most `OTP_MAX_SENDS_PER_WINDOW` (5) codes (`429 OTP_RATE_LIMITED` + `Retry-After`)
and at most `OTP_MAX_FAILED_PER_WINDOW` (10) wrong codes across all codes
(`429 OTP_ATTEMPTS_EXCEEDED`; further guesses, even the right code, are not evaluated
until the window passes). Worst case for an attacker is now 240 guesses/day per phone
(~0.02 % per day), before the per-IP limits of RW-SEC-01.

### RW-SEC-03 Access-token revocation

**Impact.** Access tokens are stateless JWTs (15 min). Password change revoked refresh
tokens only, so a stolen access token kept working; deactivate + re-activate within the
lifetime made old tokens valid again.

**Fix.** New column `users.token_version` (migration `0003_security_hardening`; upgrade,
downgrade, upgrade and `alembic check` verified). Access tokens carry it as the `ver`
claim; `load_user_from_token` rejects a mismatch with `401 INVALID_TOKEN`
(tokens without the claim count as version 0, so existing sessions survive the
deployment). `POST /users/me/password` and deactivation bump it. Deactivated users still
get `403 ACCOUNT_DISABLED` first, as documented. Note the contract change: after a
password change the client must sign in again (docs/api/AUTH.md updated).

### RW-SEC-04 Request body limit

**Fix.** `BodySizeLimitMiddleware` (pure ASGI): a `Content-Length` above
`MAX_REQUEST_BODY_BYTES` (1 MiB) is answered with `413 PAYLOAD_TOO_LARGE` before the app
runs; chunked bodies are counted as they are read and stopped at the limit (no
buffering). `PUT /uploads/{id}/content` uses `MAX_UPLOAD_BYTES` instead (and the route
still caps the stream at the declared size).

### RW-SEC-05 Host-header injection

**Fix.** Local upload URLs are built from the new `PUBLIC_BASE_URL` setting (validated to
be scheme + host), never from `request.base_url`. Optional `TRUSTED_HOSTS` adds
Starlette's `TrustedHostMiddleware` (400 for other hosts); set it in production.

### RW-SEC-06 Security headers

**Fix.** `SecurityHeadersMiddleware` adds `X-Content-Type-Options: nosniff`,
`X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`,
`Cross-Origin-Resource-Policy: same-site`, a strict CSP
(`default-src 'none'; frame-ancestors 'none'; ...`) on API responses (only
`frame-ancestors 'none'` on `/docs` and `/redoc`, which load Swagger/ReDoc from a CDN),
`Cache-Control: no-store` on API responses, and `Strict-Transport-Security`
(`HSTS_MAX_AGE_SECONDS`, 1 year) in production. Route-set headers win.

### RW-SEC-07 API docs in production

**Fix.** `ENABLE_API_DOCS` (empty = on except in production). When off, `/docs`, `/redoc`
and `/api/v1/openapi.json` return 404.

### RW-SEC-08 CORS and hosts

**Fix.** `allow_credentials=False` (bearer tokens only), explicit methods and headers,
`Retry-After` exposed, and the production settings guard refuses `*` in `CORS_ORIGINS`.

### RW-SEC-09 Audit-log PII

**Fix.** `auth.login_failed` stores `mask_identifier()`: `k***@example.com`,
`+233******567`, or `***` for anything that is not an email/phone (e.g. a password
typed into the wrong field). The domain is kept for abuse analysis. Other audit details
were reviewed: none contain passwords, codes, tokens or phone numbers.

### RW-SEC-10 JWT algorithm

**Fix.** `JWT_ALGORITHM` is now `Literal["HS256", "HS384", "HS512"]`. Guard tests prove
that `alg: none`, a different algorithm, a wrong key, missing required claims and refresh
tokens used as access tokens are all rejected.

### RW-SEC-11 S3 upload content

**Fix.** `StorageBackend.read_prefix()` (S3: ranged `GetObject` of 32 bytes; local: file
read). `POST /uploads/{id}/complete` now applies the same magic-byte check as the local
upload path; a mismatch deletes the object, marks the media `rejected` and returns
`415 UNSUPPORTED_MEDIA_TYPE`.

### RW-SEC-12 Deployment files

**Fix.** Compose ports bound to `127.0.0.1` (with a note on exposing the API temporarily
for phone testing), a prominent DEVELOPMENT ONLY header, `--no-server-header` in the
Dockerfile and compose. Reviewed and fine: the image runs as a non-root user, no secrets
are copied or baked in (`.dockerignore` excludes `.env`), `.env` is git-ignored and not
tracked.

### RW-SEC-13 Dependency minimums

**Fix.** `starlette>=0.49.1` (imported directly by the middleware; CVE-2024-47874,
CVE-2025-54121, CVE-2025-62727) and `pyjwt>=2.10.1` (CVE-2024-53861). `uv pip check`
passes.

## Full audit (2026-12-13)

Scope: everything on `main` + PR #16 (the repository contains the backend only; no
frontend has been committed yet). Method: line-by-line reading of all 55 modules,
migrations, seed, Docker/compose; `mypy`, `ruff`, `bandit`, `pip-audit`, `alembic check`;
a black-box script exercising all 27 operations (happy path, invalid input, missing /
wrong / revoked tokens, other users' objects, role checks, rate limits, CORS, headers,
body limits, log contents) against `uvicorn` + PostgreSQL 16 / PostGIS 3.4; targeted
fuzzing of every text input with NUL bytes and of numeric parameters with overflow
values. Each finding below failed a regression test before its fix
(`tests/security/test_sec_full_audit.py`) and was re-verified live afterwards.

| ID | Title | OWASP API 2023 | Severity (why) | Affected files | Status | Tests |
|---|---|---|---|---|---|---|
| RW-SEC-14 | A NUL character (`\u0000`) in any text input - body, query or path - made PostgreSQL reject the statement and the API answer **500** with a logged traceback (register, login, profile, user search, report fields, upload filename, staff list filters, report reference) | API4 / API8 | **Medium** - unauthenticated, trivially repeatable 500s and log flooding on ~10 endpoints; no data exposure | `core/schemas.py`, `core/middleware.py`, `main.py` | Fixed | `test_nul_bytes_in_public_bodies_are_rejected_not_500`, `test_nul_bytes_in_authenticated_bodies_are_rejected`, `test_nul_bytes_in_url_are_rejected` |
| RW-SEC-15 | `?page=` had no upper bound: `page * page_size` overflowed PostgreSQL's 64-bit `OFFSET` -> 500 | API4 | **Low** - authenticated, no impact beyond the error | `core/schemas.py` | Fixed | `test_huge_page_number_is_a_validation_error_not_500` |
| RW-SEC-16 | Phone-number squatting: `POST /auth/register` stores an *unverified* phone; the real owner's later SMS sign-in logged them into the **squatter's** account, so their reports (with locations) went to an account the squatter controls | API2 / API1 | **Medium** - silent account confusion and disclosure of a victim's reports; needs only the victim's number; confirmed live | `auth/service.py`, `users/service.py` | Fixed | `test_unverified_phone_claim_does_not_capture_otp_sign_in`, `test_verified_phone_owner_still_signs_into_their_account` |
| RW-SEC-17 | Staff and administrator accounts with a phone number could sign in with an SMS code alone, bypassing their password (and, later, 2FA) - SIM swap or a shared phone opens a privileged account | API2 | **Medium** - privileged access with a weaker factor than PLAN.md §9 requires for staff | `auth/service.py` | Fixed | `test_staff_accounts_cannot_sign_in_with_sms_only[*]` |
| RW-SEC-18 | `python -m rh.seed` granted the administrator role to an *existing* account with `SEED_ADMIN_EMAIL` without resetting its password: whoever self-registered that address first became administrator | API5 | **Medium** - full takeover, but needs the admin email guessed and registered before the seed runs in production | `seed.py` | Fixed | `test_seed_does_not_promote_an_existing_non_admin_account`, `test_seed_admin_is_idempotent_for_the_admin_account` |

### RW-SEC-14 NUL characters

**Fix.** `RequestModel` (base of every request body) rejects any string - also inside
lists, dicts and nested models - containing U+0000 with `422 VALIDATION_ERROR`; the new
`NulCharacterGuardMiddleware` answers `400 BAD_REQUEST` for `%00` in the path or query
string before routing. Legitimate Unicode (accents, emoji) is unaffected (verified live).

### RW-SEC-15 Page bound

**Fix.** `page` is limited to 1..1,000,000 (`MAX_PAGE`), keeping `OFFSET` far below 2^63.

### RW-SEC-16 Unverified phone claims

**Fix.** On `POST /auth/otp/verify`, if the number belongs to an account that only
*claimed* it (no `phone_verified_at`, account has an email), the number is released from
that account (`user.phone_released` audit row, masked number) and the verified owner gets
their own citizen account. Accounts created by an administrator now get
`phone_verified_at` (the administrator vouches, like `is_verified`). Trade-off: a person
who registered with email + their own phone and later signs in by SMS gets a second
account; linking will come with a phone-verification step for email accounts.

### RW-SEC-17 SMS sign-in for staff

**Fix.** `verify_otp` refuses accounts with any role other than `citizen` with
`403 OTP_LOGIN_NOT_ALLOWED` (the code is consumed; a staff member's phone is never
released).

### RW-SEC-18 Seeded administrator

**Fix.** `seed_admin_user` raises (the seed exits non-zero, nothing is committed) when
the email belongs to a non-administrator; it is a no-op for an existing administrator.
Promote existing accounts with `PUT /users/{id}/roles`.

### Other results of the full audit

* **Live black-box run:** 151/151 checks pass after the fixes (the only failures before
  were RW-SEC-16 and a test-ordering artefact of the per-IP login limit). No tracebacks in
  the server log; passwords and tokens never appear in logs.
* **Type checking:** `mypy src` had 6 errors (`users/api.py` OpenAPI `responses` dicts
  typed too narrowly); fixed, now clean.
* **Not reproduced (not changed):** a concurrent burst of six `POST /auth/otp/request` for
  one phone produced exactly one SMS and five `429`s.
* **Packaging:** a non-editable `pip install .` (what the Dockerfile runs) imports and
  serves all 23 paths. The image itself was not built (no Docker daemon available).

## Follow-up (2026-12-19): deferred items closed

Closes the most important open item (D-01) and others below. Each is covered by tests
named in the table. D-01 was re-run live against uvicorn +
PostgreSQL 16 / PostGIS: 186/186 black-box checks pass (the 151 from the full audit,
adjusted so staff sign in with two steps, plus 35 new ones for the two-step flow).

| ID | Item | Status | What changed | Tests |
|---|---|---|---|---|
| D-01 | Staff 2FA (PLAN.md §9) | **Fixed** | Every role except `citizen` must use TOTP (RFC 6238, SHA-1, 6 digits, 30 s, ±1 step). A correct staff password returns a 5-minute challenge token (new JWT type `mfa_challenge`, bound to the stage and the account's `token_version`) instead of tokens. First sign-in enrols (`/auth/2fa/setup` + `/enable`, 10 single-use recovery codes); later ones verify (`/auth/2fa/verify`). Access and refresh tokens carry `mfa: true`; `get_current_user` refuses staff tokens without it (`401 MFA_REQUIRED`), so a citizen promoted to staff must sign in again. Accepted time steps are stored and never accepted twice (replay), under a row lock. Secrets are AES-256-GCM encrypted, bound to the user id; recovery codes stored as HMAC-SHA256. Wrong codes: 5 per account / 15 min, 30 two-step calls per IP / 15 min. Administrators reset a lost phone (`POST /users/{id}/2fa/reset`, not their own), which also signs the user out everywhere. Everything audited (`auth.mfa_*`, `user.mfa_reset`, `auth.login` with `method`). Migration `0004_staff_two_step_login`. | `test_sec_mfa.py` (RFC 4226/6238 test vectors, drift and replay, enrol/verify, recovery codes single use, refresh keeps `mfa`, `MFA_REQUIRED`, promoted citizen, challenge misuse, re-enrolment blocked, per-account limit, admin reset, regenerate codes) |
| D-02 | Rate-limit counters per process | **Fixed** | `RATE_LIMIT_BACKEND=redis` (`REDIS_URL`): `RedisRateLimiter` keeps the same sliding window as a sorted set per key, checked and updated by one Lua script (atomic across every worker and replica, timed by the Redis clock); keys expire with their window. If Redis is unreachable the limiter **fails closed** (`503 RATE_LIMITER_UNAVAILABLE`) instead of dropping brute-force protection; `/api/v1/health/ready` checks Redis. `docker-compose.yml` now runs Redis and uses it. `redis` is a new dependency (PLAN.md architecture already includes Redis). Verified live: 3 uvicorn workers shared one `6/300` login limit (6 x 401, then 429), and stopping Redis gave 503 on login and readiness while `/health` stayed 200. | `test_sec_ratelimit_redis.py` (12 tests against a real `redis-server`: semantics, sliding window, TTL, two clients sharing counts, 60 concurrent hits with limit 10 -> exactly 10, fail closed, backend selection, login limit and readiness through the API) |
| D-04 | Presigned `PUT` cannot enforce size; abandoned uploads stay forever | **Fixed** | S3 uploads now use a presigned **POST** policy (`STORAGE_UPLOAD_METHOD=post`, default) with `content-length-range` 1..declared size, an exact `Content-Type`, the exact key and bucket, so the store refuses anything else. Presigned `PUT` stays available (`put`) only for stores without POST support (Cloudflare R2), where `/complete` still rejects oversized files. New cleanup job `python -m rh.modules.media.cleanup` deletes (file first, then row) unused slots an hour after they expire, rejected/failed uploads, and photos not attached to a report after `UPLOAD_UNATTACHED_RETENTION_HOURS` (24); attached media is never touched; rows are locked with `SKIP LOCKED` so a concurrent report submission is not raced; a failed file delete keeps the row for the next run. **Limit of the verification:** the POST policy contents are tested, but no S3-compatible server that enforces policies was available here (MinIO's community builds are discontinued, moto does not check policies); test one upload over the limit against the real bucket before launch. The job must be scheduled by the deployment (hourly). | `test_media_storage.py::test_s3_presigned_post_policy_enforces_size_and_type`, `::test_api_upload_with_s3_backend`; `test_sec_upload_cleanup.py` (3 tests); CLI run against the dev database |
| D-09 | No `iss`/`aud` claims | **Fixed** | Every token carries `iss` (`JWT_ISSUER`, default `roadwatch-api`) and `aud` (`JWT_AUDIENCE`, default `roadwatch:<ENVIRONMENT>`); both are required and verified on decode, so a staging token is refused in production even with a shared secret. Deploying this signs everyone out once (older tokens have no `aud`). The forged-token tests now include the new claims and a positive control, so they still fail for the reason they name. | `test_sec_tokens.py::test_tokens_from_another_issuer_or_environment_are_rejected`, `::test_audience_defaults_to_the_environment`, `::test_missing_required_claims_rejected` (now also `iss`, `aud`) |
| D-11 | `captured_at` without lower bound; unlimited `bbox` | **Fixed** | `captured_at` may be at most 30 days old (still at most 5 min in the future); each `bbox` side at most 10 degrees (Ghana is about 3.9 x 6.6). | `test_reports_create.py::test_schema_validation` (2 new cases), `test_reports_read.py::test_staff_list_invalid_bbox` (3 new cases) |
| D-18 | No lock file; the image resolved `>=` minimums at build time | **Fixed** | `requirements.lock` (runtime) and `requirements-dev.lock` (+ dev tools), generated by `make lock` (`uv pip compile --universal --generate-hashes`, one lock for x86-64 and ARM). The Dockerfile installs with `pip install --require-hashes --no-deps -r requirements.lock`, then the app with `--no-deps` and `pip check`; `make install` uses the dev lock. `mypy`, `bandit` and `pip-audit` joined the `dev` extra so everyone runs the same versions. Not done: an image vulnerability scan (e.g. Trivy) - add it once a registry is chosen. | Fresh venvs built from each lock: dev lock -> 347/347 tests, mypy clean, pip-audit clean; runtime lock with plain `pip --require-hashes` -> `pip check` clean, app imports. `make check-lock` regenerates identical files. |
| D-19 | No CI | **Fixed** | `.github/workflows/api.yml` (pull requests and pushes to `main` touching the API): `make check-lock`, `make install`, `make lint` (ruff + mypy), migrations up -> down to base -> up -> `alembic check`, `make test` against PostGIS 16-3.4 and Redis 7 services, `make security`, plus a job that validates `docker-compose.yml`, builds the image and imports the app in it. Read-only token, no secrets. **Not run yet:** GitHub Actions cannot run here; every step except the Docker job was run locally with the same commands (Docker has no daemon here), so watch the first run on the pull request. | Steps replayed locally on a throw-away database |
| D-07 | No breached-password check (ASVS 2.1.7) | **Fixed** | `rh/modules/auth/breached.py`, called on sign-up, password change and admin-created accounts: a built-in list of common passwords (including service words such as `roadwatch2026`), plus in `hibp` mode the Have I Been Pwned range API. Only the first 5 hex characters of the SHA-1 are sent (k-anonymity), with `Add-Padding` so response size reveals nothing; the prefix is checked to be 5 hex characters before the fixed `https://` URL is built. 3-second timeout; on an outage the check fails open (logged) so sign-up keeps working. `PASSWORD_BREACH_CHECK` defaults to `hibp` in production and `local` elsewhere. Refusals are `422 PASSWORD_BREACHED`. | `test_sec_breached.py` (10 tests: list, mode defaults, only the prefix leaves the server, response parsing, fail-open, register/change/admin-create refusals). Live: `Summer2019!` and `football1234` refused (16,249 and 16,479 breaches), a random password accepted (201); the server log does not contain the passwords. |
| D-08 | One secret for JWT signing and the OTP HMAC | **Fixed** | New `DATA_ENCRYPTION_KEY` (required in production, >= 32 chars, must differ from `JWT_SECRET_KEY`). `rh/core/keys.py` derives one key per purpose with HKDF-SHA256 (SMS-code HMAC, TOTP-secret encryption, recovery-code HMAC). Rotating the JWT key no longer touches data at rest. | `test_data_encryption_key_is_independent_of_the_jwt_key`, `test_purpose_keys_are_distinct_and_not_the_jwt_key`, `test_production_requires_a_separate_data_encryption_key` |

Notes for deployment:

* Existing staff accounts have no authenticator yet, so their next sign-in starts with
  enrolment. Tell them before the release.
* The SMS-code hash key changed, so codes requested just before the upgrade stop
  working (they expire after 5 minutes anyway).
* Keep `DATA_ENCRYPTION_KEY` in the secrets manager next to `JWT_SECRET_KEY`. Losing or
  changing it makes stored TOTP secrets unreadable (`409 MFA_RESET_REQUIRED`); an
  administrator then resets each staff member. At least two administrators are needed,
  since nobody can reset their own two-step login.
* `cryptography` is a new direct dependency (it was already present through PyJWT's
  optional extras in many environments); pip-audit reports no known vulnerabilities.
* `mypy` is now configured in `pyproject.toml` (`boto3`/`botocore` have no type
  information); `mypy src` is clean.

## Reviewed and found correct (guard tests added)

* **Object-level access (API1):** reports and history by UUID and by reference (any
  case) return the same `404 REPORT_NOT_FOUND` for other users' reports as for missing
  ones; officers only see reports assigned to an agency where their membership *and*
  the agency are active; unassigned reports are invisible to agency staff; uploads
  (`PUT .../content`, `/complete`) of other users return `404 MEDIA_NOT_FOUND` like
  unknown ids; another user's media cannot be attached (`422 INVALID_MEDIA`);
  idempotency keys (`client_request_id`) are scoped per reporter
  (`test_sec_access.py`, `test_sec_uploads.py`).
* **Function-level access (API5):** every admin route requires `users:read_all` /
  `users:manage` (administrator only); citizens, officers and supervisors get 403 on all
  of them, including self-escalation through `PUT /users/{own id}/roles`. An
  administrator cannot deactivate themself or drop their own administrator role, so the
  acting administrator always remains: the last administrator cannot be removed.
* **Mass assignment / data exposure (API3):** every request model forbids unknown
  fields (role, status, priority, agency, reporter, trust score, verification flags
  are all rejected with 422); responses never contain password/OTP/token hashes; the
  reporter view hides `reporter_id`, staff views never contain reporter names or phones.
* **Authentication:** Argon2id (m=64 MiB, t=3, p=4 - above the OWASP minimum),
  password policy 10-128 chars; login runs a dummy hash for unknown accounts and
  answers `INVALID_CREDENTIALS` uniformly, `ACCOUNT_DISABLED` only after a correct
  password; refresh tokens are single use, rotation is serialised with
  `SELECT ... FOR UPDATE` (real concurrent test: `test_sec_refresh_race.py`), reuse
  revokes the family; deactivated users are rejected on every request.
* **OTP:** codes from `secrets.randbelow`, stored as HMAC-SHA256 (phone + purpose bound),
  compared with `hmac.compare_digest`, never returned by the API; the console SMS sender
  (which logs codes) is refused in production.
* **Injection:** no raw SQL with user input (`text()` only for the static readiness
  probe); user search escapes `%`, `_` and `\` for `ILIKE` (guard test); `bbox` parsing
  rejects NaN/inf/out-of-range values; coordinates reject NaN/inf (guard test); sort
  order is fixed in code; `X-Request-ID` is limited to `[A-Za-z0-9._-]{1,128}`;
  `X-Client-Platform` is mapped to an enum; JSON logging escapes CR/LF, so log injection
  is not possible.
* **Files:** local storage keys are generated (`reports/yyyy/mm/<uuid4>.<ext>`), never
  from the client filename, and `path_for` rejects traversal; the original filename is
  reduced to its basename and only stored; uploads are type- and size-checked before
  and after the transfer.
* **Errors:** the 500 handler and the request middleware return a generic body without
  exception text; `DEBUG=true` is refused in production.

## Accepted and deferred items

| ID | Item | Severity | Decision | Recommendation |
|---|---|---|---|---|
| D-01 | Staff (agency/admin) 2FA, mandatory per PLAN.md §9 | High | **Fixed 2026-12-19** | See [Follow-up (2026-12-19)](#follow-up-2026-12-19-deferred-items-closed). |
| D-02 | Rate-limit counters are in process memory (per worker, reset on restart) | Medium | **Fixed 2026-12-19** (`RATE_LIMIT_BACKEND=redis`) | Implement `RedisRateLimiter` (sorted set per key, `ZREMRANGEBYSCORE`/`ZCARD`/`ZADD`/`EXPIRE` in one `MULTI`), select with `RATE_LIMIT_BACKEND=redis`; add edge rate limiting at the CDN/WAF (PLAN.md §9). |
| D-03 | No malware scanning, EXIF/GPS stripping or image re-encoding of uploads | Medium | Deferred (ML worker) | Re-encode every image server-side (strips EXIF incl. GPS, defeats polyglots) before anything is served; ClamAV or a cloud scanner on arrival; serve only processed/blurred keys to non-staff. |
| D-04 | Presigned `PUT` cannot enforce the size; uploads that are never confirmed stay in the bucket and as `pending` rows | Medium | **Fixed 2026-12-19** (presigned POST policy + cleanup job) | Use presigned `POST` with a `content-length-range` condition, or upload to an `incoming/` prefix with a bucket lifecycle rule (delete after 1 day) and move on `/complete`; a periodic job deleting `pending` rows older than `UPLOAD_URL_TTL_SECONDS`. |
| D-05 | Account enumeration through `409 EMAIL_TAKEN` / `PHONE_TAKEN` on register (and its faster response) | Low | Accepted (UX) | Mitigated by `RATE_LIMIT_REGISTER_IP`. When email verification exists, answer registration generically and send "you already have an account" by email. |
| D-06 | The per-account login limit can be used to lock a user out for 15 min | Low | Accepted | Standard soft-lockout trade-off (ASVS 2.2.1). Later: CAPTCHA after N failures, or exempt known devices (device cookie) from the account limit. |
| D-07 | No breached-password check (ASVS 2.1.7) | Low | **Fixed 2026-12-19** | `rh/modules/auth/breached.py` (HIBP range API + local list). |
| D-08 | OTP HMAC key is `JWT_SECRET_KEY` (key reuse) | Info | **Fixed 2026-12-19** | `DATA_ENCRYPTION_KEY` + per-purpose HKDF keys (`rh/core/keys.py`). |
| D-09 | No `iss`/`aud` claims: a token is valid in every environment sharing the secret | Info | **Fixed 2026-12-19** | Use a different `JWT_SECRET_KEY` per environment (required anyway); add `iss`/`aud` with the next token change. |
| D-10 | Two legitimate concurrent refreshes (client race) trigger reuse detection and sign the user out | Info | Accepted (secure default) | Clients must serialise refresh calls; optionally allow a few seconds of grace for the immediate predecessor token. |
| D-11 | `captured_at` has no lower bound; staff `bbox` area is unlimited | Info | **Fixed 2026-12-19** | Both are paginated/validated enough for now; add a minimum date and maximum bbox area when the public map ships. |
| D-12 | `SMS_PROVIDER=console` logs codes in development/test | Info | Accepted | Refused in production (503). Never expose a development-mode API publicly. |
| D-13 | Email verification, password reset and email/phone change are not implemented | Info | Out of scope | Build with single-use, hashed, short-lived tokens; rate limit them like OTP. |
| D-14 | TLS termination, WAF/CDN, secrets manager, encrypted backups | Info | Deployment (PLAN.md §9) | Terminate TLS at the proxy, set `ENVIRONMENT=production`, `TRUSTED_HOSTS`, `PUBLIC_BASE_URL`, `CORS_ORIGINS`, `FORWARDED_ALLOW_IPS`, inject secrets at runtime. |
| D-15 | No audit-log retention policy or read endpoint | Info | Deferred | Define retention (Ghana DPA: no longer than necessary), restrict `audit:read`, consider pseudonymising IPs after N days. |
| D-16 | Report photos are served to the owner and to staff as the **original** image (S3 presigned GET of `storage_key`); faces and number plates are not blurred yet | Medium | Deferred (ML worker) | Serve `blurred_key` to everyone except moderators/administrators once the ML worker writes it (`media_out` TODO); until then do not expose report photos on any public surface. |
| D-17 | Per-IP login limit (20 / 5 min) is shared by everyone behind one NAT - e.g. a campus network during the University of Ghana pilot | Low | Accepted, configure per deployment | Raise `RATE_LIMIT_LOGIN_IP` for the pilot network (the per-account limit still stops guessing), or key the IP limit on the real client address behind the proxy. |
| D-18 | Production image installs unpinned dependency versions (`pip install .` resolves `>=` minimums at build time; no lock file) | Low | **Fixed 2026-12-19** (image scan still to add) | Commit a lock file (`uv lock` / `pip-compile --generate-hashes`) and install from it in the Dockerfile; scan the image (e.g. Trivy) in CI. |
| D-19 | No CI pipeline: tests, lint, type check, migrations check and security scans only run when someone runs them | Low | **Fixed 2026-12-19** (first run pending) | GitHub Actions workflow with a PostGIS service running `make lint test check-migrations security` and `mypy src` on every pull request. |
| D-20 | `GET /health` and `/api/v1/health/ready` disclose app version, environment and PostGIS version without authentication | Info | Accepted | Useful for operations; restrict `/api/v1/health/ready` to the internal network at the proxy in production. |
| D-21 | No password reset: users who forget their password can only use SMS sign-in (citizens) or ask an administrator | Info | Out of scope (Sprint 2) | See D-13. |

## Production checklist (from this review)

* `ENVIRONMENT=production`, a random `JWT_SECRET_KEY` and a different random
  `DATA_ENCRYPTION_KEY` (each >= 32 chars, from a secrets manager).
* At least two administrator accounts, each with two-step login set up.
* `CORS_ORIGINS` = the dashboard origin(s); `TRUSTED_HOSTS` = the API host;
  `PUBLIC_BASE_URL` = `https://<api host>`.
* uvicorn behind the proxy with `--proxy-headers` and `FORWARDED_ALLOW_IPS=<proxy IP>`.
* `RATE_LIMIT_BACKEND=redis` with a private, password-protected Redis (`rediss://`)
  whenever more than one API process runs.
* `STORAGE_BACKEND=s3`, a private bucket, `STORAGE_UPLOAD_METHOD=post` where the store
  supports it; `python -m rh.modules.media.cleanup` scheduled hourly; a bucket lifecycle
  rule aborting incomplete multipart uploads as a backstop.
* `ENABLE_API_DOCS` left empty (off).
* Outbound HTTPS from the API to `api.pwnedpasswords.com` (breached-password check;
  `PASSWORD_BREACH_CHECK` defaults to `hibp` in production). Without it the check fails
  open and only the built-in common-password list applies.

## Re-running the checks

From `apps/api` (`make install` installs the scanners from the dev lock file; CI runs all of
this on every pull request, `.github/workflows/api.yml`):

```bash
make security          # bandit -r src -ll, pip-audit, pytest tests/security
make test              # whole suite (security tests included)
make lint              # ruff check (incl. S rules) + ruff format --check
make check-migrations  # alembic check
```

Regression tests live in `apps/api/tests/security/test_sec_<area>.py`; each finding
above names its tests. Test counts at the time of this review: 223 before, 282 after
(59 new security tests, three existing tests updated for the intended behaviour changes:
masked audit identifiers, `PUBLIC_BASE_URL` upload URLs, S3 magic-byte check). After the
full audit: 297 (15 more in `test_sec_full_audit.py`; no existing test changed). After
the 2026-12-19 follow-up: 323 (25 in `test_sec_mfa.py`, 1 in `test_security.py`; four
existing tests updated for the intended changes: the new `UserOut` fields, a staff login
now returning a challenge, production settings needing `DATA_ENCRYPTION_KEY`). D-02 added
12 more (`test_sec_ratelimit_redis.py`): 335. D-04 added 5 (`test_sec_upload_cleanup.py`,
two storage tests) and updated one (the S3 upload test now expects a POST form): 340.
D-09/D-11 added 7 (2 token tests, 5 validation cases): 347. D-07 added 10
(`test_sec_breached.py`): 357.

Type checking is part of `make lint` (`mypy src`, configured in `pyproject.toml`).

## Web alignment changes (2026-12-20)

Changes made to match the web frontend (audit in the project files,
`web-backend-alignment-phase1-2026-12-20`). None of them relaxes D-02, D-04, D-07, D-09
or D-11. Each entry says what was checked.

### WA-01 Small additive changes (work package 1)

* **Optional `full_name` on `POST /auth/register` (F-08).** Only the name became
  optional. The password policy, breached-password check (D-07), `roles` rejection and
  register rate limit are unchanged and covered by tests.
* **Observation and assessment columns (F-16, F-31).** All nullable, with CHECK
  constraints on the enumerated ones. `severity` and `priority_reason` are staff-only:
  a reporter sending them gets 422 (`extra="forbid"`).
* **`Idempotency-Key` header (F-18).** Max 64 chars, scoped per user exactly like
  `client_request_id` (one user's key never returns another user's report). Header and
  body disagreeing is a 422, not a silent choice. Added to the CORS allow-list.
* **`X-Correlation-ID` (F-24).** Mirrors `X-Request-ID`; no new input is trusted.
* **`Retry-After: 5` on `503 RATE_LIMITER_UNAVAILABLE` (F-35).** Still fails closed (D-02).

### WA-02 Web contract layer (work package 2)

* **Separate router, shared services.** `/api/v1/web/*` only changes the wire shape
  (camelCase, cursor envelope). Report creation, the Ghana bounds check, media locking,
  the photo rule, rate limits and the audit log run through the same service function as
  the mobile route, so no check exists on one side only.
* **Owner and organisation never come from the body (F-32).** Request models use
  `extra="forbid"`, so `ownerId`, `organizationId`, `severity` or snake_case keys get 422.
  The owner is the token's subject.
* **`X-Organization-Id` (decision 6).** Checked on every request against the caller's
  active memberships in an active agency; anything else is `403 ORGANIZATION_FORBIDDEN`.
  The header can only narrow what the caller already sees, never widen it (admins too
  need a membership to use it). Added to the CORS allow-list.
* **Stages vs statuses (F-06).** New stages were added to the shared PG enum with
  `ALTER TYPE ... ADD VALUE` in an autocommit block (avoids the earlier transaction bug).
  CHECK constraints keep `reports.status` and the status-history columns on the 10
  legacy values, so the mobile API cannot return a new value even by mistake.
* **Idempotency conflict (decision 5).** Web routes store a SHA-256 fingerprint of the
  canonical body; the same key with a different body is `409 IDEMPOTENCY_CONFLICT`.
  Keys stay per user. Mobile behaviour is unchanged (200 with the original report).
* **Cursor.** Opaque base64url JSON, decoded strictly; a tampered cursor is
  `422 INVALID_CURSOR`, and it can only move within rows the caller may already see.
* **Map bounding box.** The web list reuses the existing 10 degree limit (D-11).

### WA-03 Staff actions (work package 3)

* **Permissions.** Only the existing 4 roles: actions need `reports:update_status`;
  routing, resuming a pause, priority overrides and assignment need `reports:assign`.
  The report must also be in the caller's staff scope (agency membership, or
  `reports:read_all`) and inside `X-Organization-Id`; otherwise 404.
* **Assignment.** Non-administrators can only assign within an agency they are an
  active member of (a cross-agency move is a transfer). Teams must belong to the
  agency; officers must be active staff members of it.
* **Independence.** Whoever recorded `Repair completed` cannot record `Resolution
  verified`; staff cannot verify, reject or merge a report they submitted.
* **Concurrency.** The report row is locked (`SELECT ... FOR UPDATE`) and the client's
  `version` must match; a stale version changes nothing (409).
* **Retry keys** are unique per actor (partial unique index) and bound to a SHA-256 of
  action + report + body; a reused key with another body is 409.
* **Audit.** Every applied action writes an `audit_logs` row (`report.<action>`, actor,
  IP, user agent, reason, before/after) and a `report_events` row.
* **Reporter privacy of staff reasons.** Staff reasons and actor ids are hidden from
  reporters in the web history; `priority_reason` is now also hidden from reporters on
  the mobile report (a field added in WA-01, not yet released).
* **Unapproved transitions are closed.** The web lifecycle matrix is proposed only, so
  reopen, merge reversal, transfer and expiry are refused until it is approved.

### WA-04 Incidents and the citizen map (work package 4)

* **No reporter data or media to citizens (D-03/D-16).** Citizen-facing incident
  responses are built from a separate model with no reporter id, report ids, media ids
  or URLs; tests walk the whole JSON for forbidden keys. Coordinates are rounded to
  4 decimals so a reporter's exact GPS fix is not published.
* **Staff scope.** Staff incident detail and lists use the same scope as reports
  (agency membership or `reports:read_all`, narrowed by `X-Organization-Id`); outside it
  the answer is 404, not 403.
* **Matching cannot attach to arbitrary incidents.** A confirmed match must be open,
  of the same RW category and within the category radius (PostGIS `ST_DWithin`); the
  check runs inside the report-creation transaction, so a bad match saves nothing.
* **Map bounding box.** The 10-degree limit (D-11) applies; text filters are bound
  parameters with `LIKE` wildcards escaped.
* **No ML.** Matching is distance and category only; the planned ML worker can add
  suggestions later without changing these routes.

### WA-05 Email verification, password reset, staff invitations (work package 5)

* **Codes.** 6 digits from `secrets`, stored as HMAC-SHA256 with a key derived for
  this purpose only (`ACCOUNT_CODE_HMAC`), bound to address and purpose. Single use,
  expiring, dead after 5 wrong tries, replaced by a new request. Wrong codes are also
  counted per address across codes, so requesting new codes does not reset the
  guessing budget (10 per hour by default).
* **No account enumeration.** Request routes always answer `202 accepted`; every
  failed confirmation is the same `400 INVALID_CODE`. An unavailable email provider is
  refused before the address is looked up, so it answers the same for every address.
* **Password reset** uses the same length policy and breached-password check (D-07) as
  sign-up, then revokes every refresh token and bumps the access-token version. Staff
  still need two-step login after a reset.
* **Invitations** can only grant `authority_officer` or `supervisor`, need
  `users:manage`, reject unknown keys (no `organizationId` from the body) and end in the
  same two-step enrolment challenge as a staff login: no token is issued before 2FA is
  set up (F-11 unchanged).
* **Console provider** logs codes, so it is refused in production (503).
* **Not done:** registration does not send a verification email by itself, and an
  unverified email does not block sign-in (that would change existing behaviour).

### WA-06 Preferences and notifications (work package 6)

* **Own data only.** Every route works on the token's user; ids belonging to someone
  else answer 404. Request bodies reject unknown keys (so no `ownerId`).
* **Data minimisation.** Device-only settings (large text, reduced motion, save data,
  local saving) are not accepted or stored. Follows and saved areas are capped (200,
  20). Data export and account deletion are not built (privacy decision pending).
* **No staff reasons in notifications.** Notification text is built from fixed citizen
  wording or the explicit message to the reporter; tests check a staff reason never
  appears. Followers learn only the incident's public stage, never reporter details.

### WA-07 Public enquiry form (work package 7)

* Unauthenticated, so it is limited per IP and per address, rejects unknown keys,
  caps the message (2000 characters, 2 links), strips control characters, and has a
  honeypot field that silently drops bot submissions.
* Stored only: no email is sent, so the form cannot be used to relay mail. The client
  IP is stored as an HMAC (purpose-specific key), not in clear.
* Not built: a staff view of enquiries and a retention rule (suggest 12 months).
