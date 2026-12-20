# RoadWatch API: authentication and users (v1)

Reference for client developers (web dashboard, mobile app). General rules (base URL,
error envelope, pagination) are in [CONVENTIONS.md](CONVENTIONS.md); the live schema
is at `/docs` and `/api/v1/openapi.json`.

## Overview

| Who | How they sign in |
|---|---|
| Citizen | Email + password (`/auth/register`, `/auth/login`) **or** phone + SMS code (`/auth/otp/request`, `/auth/otp/verify`) |
| Authority officer, supervisor, administrator | Email + password (`/auth/login`) **and** an authenticator-app code (two-step login, see below). Accounts are created by an administrator (`POST /users`). SMS sign-in is refused for them. |

Every successful sign-in (for staff: after the second step) returns a **token pair**:

* `access_token`: send as `Authorization: Bearer <access_token>`. Lifetime
  `expires_in` seconds (15 minutes).
* `refresh_token`: exchange it at `POST /auth/refresh` for a new pair before or after
  the access token expires. Lifetime `refresh_expires_in` seconds (7 days).
  **Single use:** always store the new `refresh_token` from the response. Sending an
  old one again is treated as theft. The server signs the user out on every device
  and answers `401 TOKEN_REUSED`.

Recommended client flow:

1. Call the API with the access token.
2. On `401 TOKEN_EXPIRED`, call `/auth/refresh` once, then retry the request.
3. If refresh fails with any `401` (`TOKEN_EXPIRED`, `TOKEN_REUSED`, `INVALID_TOKEN`),
   drop both tokens and show the sign-in screen.
4. If you get `403 ACCOUNT_DISABLED`, the account has been deactivated. Sign the user out.
5. If you get `401 MFA_REQUIRED`, the account became staff (or its two-step login was
   reset) since this session started. Show the sign-in screen.

Make sure two refreshes never run at the same time with the same refresh token (for
example, use one shared in-flight promise). Otherwise the second refresh looks like
token reuse.

### The `AuthResponse` object

Returned by register, login, refresh and OTP verify (OTP verify also has `is_new_user`):

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 900,
  "refresh_expires_in": 604800,
  "user": { "...": "a User object, see below" }
}
```

### The `User` object

```json
{
  "id": "0b8f6a52-8a3e-4c1e-9d6b-2f1a4c7e9b10",
  "email": "ama@example.com",
  "phone": "+233241234567",
  "full_name": "Ama Mensah",
  "is_active": true,
  "is_verified": false,
  "roles": ["citizen"],
  "permissions": ["reports:create", "reports:read_own"],
  "memberships": [],
  "mfa_required": false,
  "mfa_enabled": false,
  "created_at": "2026-12-10T10:08:18.464925Z",
  "last_login_at": "2026-12-10T10:08:18.512003Z"
}
```

* `roles` and `permissions` are codes. Use `permissions` to show or hide UI. The
  server enforces them anyway.
* `memberships` lists staff agency links:
  `{"agency_id", "agency_name", "agency_code", "team_id", "team_name", "position", "is_active"}`
  where `position` is `officer` | `supervisor` | `manager`.
* `email` or `phone` may be `null` (an OTP-only citizen has no email).
* `mfa_required` is `true` for staff; `mfa_enabled` says whether an authenticator app is
  set up (administrators can see who has not enrolled yet).
* No password, hash or token data is ever returned.

Role codes: `citizen`, `authority_officer`, `supervisor`, `administrator`.
Permission codes: `reports:create`, `reports:read_own`, `reports:read_agency`,
`reports:read_all`, `reports:assign`, `reports:update_status`, `users:read_all`,
`users:manage`, `agencies:manage`, `categories:manage`, `audit:read`.

### Input formats

* **Phone numbers** use international E.164 format: `+233241234567`. Spaces, dashes
  and brackets are removed (`+233 24 123 4567` is accepted). Local formats such as
  `0241234567` are rejected. Convert them in the app.
* **Email** is trimmed and lowercased.
* **Passwords** are 10-128 characters, not only digits, and are compared exactly.
  Whitespace is not trimmed.

---

## Auth endpoints (`/api/v1/auth`)

### `POST /auth/register` (201)

Citizen sign-up. The account always gets the `citizen` role. A `roles` field is
rejected (422). Common passwords, and passwords found in known data breaches, are
refused with `422 PASSWORD_BREACHED` (see `PASSWORD_BREACH_CHECK`).

```http
POST /api/v1/auth/register
Content-Type: application/json

{"email": "ama@example.com", "password": "correct horse battery", "full_name": "Ama Mensah", "phone": "+233241234567"}
```

`full_name` and `phone` are optional (the web form sends only `email` and `password`;
`user.full_name` is then `null`). `phone` is not verified by this call. Response: `201` +
`AuthResponse`.

| Status | code | When |
|---|---|---|
| 409 | `EMAIL_TAKEN` | Email already registered |
| 409 | `PHONE_TAKEN` | Phone already registered |
| 422 | `VALIDATION_ERROR` | Weak password, bad email/phone, unknown field, ... (`details[].field`, e.g. `body.password`) |
| 422 | `PASSWORD_BREACHED` | The password is on the common-password list or has appeared in a known data breach (`details[].field` = `body.password`). Ask for a different one. |

### `POST /auth/login` (200)

```json
{"identifier": "ama@example.com", "password": "correct horse battery"}
```

`identifier` is an email or an E.164 phone number. Response: `AuthResponse` for
citizens. For staff accounts (any role other than `citizen`) the response is a
**challenge** instead, still `200`, without tokens:

```json
{"mfa_required": true, "mfa_token": "eyJhbGciOi...", "mfa_stage": "enroll", "expires_in": 300}
```

Check `mfa_required` and continue with [two-step login](#two-step-login-staff).

| Status | code | When |
|---|---|---|
| 401 | `INVALID_CREDENTIALS` | Unknown account, wrong password, or an OTP-only account without a password. The same message for all three. |
| 403 | `ACCOUNT_DISABLED` | Correct password, but the account is deactivated |
| 429 | `RATE_LIMITED` | Too many attempts from this IP (default 20 per 5 min), or 10 wrong passwords for this account within 15 min (then even the right password is refused until the window passes). Wait `Retry-After` seconds. |

## Two-step login (staff)

Required for every authority officer, supervisor and administrator (PLAN.md §9). Use any
TOTP authenticator app (Google Authenticator, Microsoft Authenticator, Authy, 1Password):
6 digits, 30 seconds, SHA-1. The `mfa_token` from `/auth/login` lives `expires_in`
seconds (5 min) and works for one stage only; on `401 MFA_CHALLENGE_INVALID` go back to
the password screen.

**`mfa_stage: "enroll"`** (first sign-in, or after an administrator reset):

1. `POST /auth/2fa/setup` `{"mfa_token": "..."}` -> `{"secret": "JBSWY3DP...", "otpauth_uri": "otpauth://totp/RoadWatch:officer%40...?secret=...&issuer=RoadWatch&..."}`.
   Show `otpauth_uri` as a QR code and `secret` for manual entry. Calling it again
   replaces the pending secret.
2. `POST /auth/2fa/enable` `{"mfa_token": "...", "code": "123456"}` -> `AuthResponse`
   plus `"recovery_codes": ["abcde-fghjk", ...]` (10). **Show the recovery codes once and
   ask the user to store them**; the server keeps only hashes.

**`mfa_stage: "verify"`** (every later sign-in):

* `POST /auth/2fa/verify` `{"mfa_token": "...", "code": "123456"}` -> `AuthResponse`.
  `code` may also be an unused recovery code (case and the dash are ignored); each
  recovery code works once.

Each authenticator code is accepted once (a code cannot be replayed within its 30-second
window). Tokens from this flow carry `"mfa": true`, and `/auth/refresh` keeps it.

| Status | code | When |
|---|---|---|
| 400 | `MFA_CODE_INVALID` | Wrong, expired, reused or recovery code already used |
| 401 | `MFA_CHALLENGE_INVALID` | `mfa_token` expired, malformed, for the other stage, or the password changed / account was deactivated since |
| 409 | `MFA_ALREADY_ENABLED` | `setup`/`enable` with an enrol challenge after the app is already set up |
| 409 | `MFA_RESET_REQUIRED` | The stored secret cannot be read (server key changed). An administrator must reset it |
| 422 | `VALIDATION_ERROR` | `code` not 6 digits (`enable`) or not 6-32 characters (`verify`) |
| 429 | `RATE_LIMITED` | 5 wrong codes per account per 15 min, or 30 two-step calls per IP per 15 min (`RATE_LIMIT_MFA_*`) |

Related endpoints:

* `POST /users/me/2fa/recovery-codes` `{"code": "123456"}` (signed-in staff) ->
  `{"recovery_codes": [...]}`. Needs a current authenticator code; the old codes stop
  working. `409 MFA_NOT_SET_UP` for accounts without two-step login.
* `POST /users/{user_id}/2fa/reset` (`users:manage`, 204): for a lost phone. Clears the
  secret and recovery codes and signs the user out everywhere; they enrol again at their
  next sign-in. `403 CANNOT_RESET_OWN_MFA`: another administrator must do it.

### `POST /auth/refresh` (200)

```json
{"refresh_token": "eyJhbGciOiJIUzI1NiIs..."}
```

Response: a new `AuthResponse`. The refresh token you sent is now invalid.

| Status | code | When |
|---|---|---|
| 401 | `INVALID_TOKEN` | Malformed, forged, an access token, or never issued |
| 401 | `TOKEN_EXPIRED` | Older than 7 days |
| 401 | `TOKEN_REUSED` | Already used or logged out. All sessions of the user are revoked. |
| 403 | `ACCOUNT_DISABLED` | Account deactivated |
| 429 | `RATE_LIMITED` | More than 60 refreshes per 5 min from this IP |

### `POST /auth/logout` (204)

```json
{"refresh_token": "eyJhbGciOiJIUzI1NiIs..."}
```

Revokes the refresh token. Idempotent: an already revoked or expired token also
returns `204`. Discard the access token on the client (it stays valid for at most
15 minutes). Errors: `401 INVALID_TOKEN` for a forged or malformed token.

### `POST /auth/otp/request` (202)

```json
{"phone": "+233241234567"}
```

```json
{"expires_in": 300, "resend_after": 60}
```

Sends a 6-digit code by SMS. The response is the same for new and existing numbers.
A new request replaces the previous code.

| Status | code | When |
|---|---|---|
| 429 | `OTP_RATE_LIMITED` | A code was sent to this phone less than 60 s ago, or 5 codes were sent to it in the last hour. Wait `Retry-After` seconds (response header). |
| 429 | `RATE_LIMITED` | More than 10 code requests per hour from this IP (any phone numbers) |
| 503 | `SMS_UNAVAILABLE` | SMS gateway not available |
| 422 | `VALIDATION_ERROR` | Phone not in E.164 format |

> Development: with `SMS_PROVIDER=console` the code is printed in the API log
> (`console SMS (not sent): Your RoadWatch code is 123456...`).

### `POST /auth/otp/verify` (200)

```json
{"phone": "+233241234567", "code": "123456"}
```

Response: `AuthResponse` plus `"is_new_user": true|false`. If the phone is new, a
verified `citizen` account is created with no email, password or name. Prompt the user
for their name and save it with `PATCH /users/me`.

* **Citizens only.** Staff accounts (officer, supervisor, administrator) sign in with
  email + password; for them the code is used up and the answer is
  `403 OTP_LOGIN_NOT_ALLOWED`.
* **Verified numbers win over claims.** A phone number typed at `POST /auth/register` is
  not verified. If someone else then proves they own that number by SMS, the number is
  removed from the registering account (audited as `user.phone_released`) and the SMS
  user gets their own new account (`is_new_user: true`). Accounts created by an
  administrator have their phone marked verified.

| Status | code | When |
|---|---|---|
| 400 | `OTP_EXPIRED` | No usable code: expired (5 min), already used, replaced, or never requested |
| 400 | `OTP_INVALID` | Wrong code. `details[0].message` says how many attempts are left. |
| 429 | `OTP_ATTEMPTS_EXCEEDED` | 5 wrong attempts for this code (request a new one), or 10 wrong codes for this phone in the last hour across all its codes (requesting new codes does not help; wait for the window to pass). |
| 429 | `RATE_LIMITED` | More than 30 verifications per 15 min from this IP |
| 403 | `ACCOUNT_DISABLED` | Account deactivated |
| 403 | `OTP_LOGIN_NOT_ALLOWED` | The number belongs to a staff account: sign in with email + password |

---

## Current user (`/api/v1/users/me`)

All three require `Authorization: Bearer <access_token>`.

| Endpoint | Body | Response |
|---|---|---|
| `GET /users/me` | none | `User` |
| `PATCH /users/me` | `{"full_name": "Ama Mensah"}` | `User` |
| `POST /users/me/password` | `{"current_password": "...", "new_password": "..."}` | `204` |

* `PATCH /users/me` can only change `full_name` for now. Email and phone changes need
  a verification flow (later sprint), so sending them returns `422`.
* Changing the password signs out every device, including the current one: all refresh
  tokens are revoked and every access token issued so far (also the one used for the
  request) returns `401 INVALID_TOKEN` from then on. Sign in again with the new
  password. Errors:
  `422 INVALID_CURRENT_PASSWORD` (wrong password, or an OTP-only account with no
  password), `422 PASSWORD_UNCHANGED`, `422 VALIDATION_ERROR` (weak new password),
  `422 PASSWORD_BREACHED` (common or breached new password; field `body.new_password`).

## Administration

Requires the permission shown (administrators have both). Without a token the response
is `401 NOT_AUTHENTICATED`. Without the permission it is `403 INSUFFICIENT_PERMISSIONS`.

| Endpoint | Permission | Notes |
|---|---|---|
| `GET /users?page=&page_size=&role=&is_active=&search=` | `users:read_all` | `Page[User]`, newest first. `search` matches a substring of name, email or phone. `role` is a role code. |
| `GET /users/{user_id}` | `users:read_all` | `404 NOT_FOUND` |
| `POST /users` | `users:manage` | Create a staff account (201) |
| `PATCH /users/{user_id}` | `users:manage` | `{"full_name"?, "is_active"?}` |
| `PUT /users/{user_id}/roles` | `users:manage` | `{"roles": [...]}` replaces the full set |
| `GET /roles` | `users:read_all` | `[{"id", "code", "name", "description", "permissions": [...]}]` |

### `POST /users`

```json
{
  "email": "officer@ug.edu.gh",
  "full_name": "Kofi Owusu",
  "password": "a long initial password",
  "phone": "+233201234567",
  "roles": ["authority_officer"],
  "membership": {"agency_id": "<uuid>", "team_id": "<uuid or null>", "position": "officer"}
}
```

`phone` and `membership` are optional. The account is marked verified. Errors:
`409 EMAIL_TAKEN` / `PHONE_TAKEN`; `422 VALIDATION_ERROR` for an unknown agency
(`body.membership.agency_id`), a team from another agency (`body.membership.team_id`),
an empty or unknown role list, or a weak password; `422 PASSWORD_BREACHED` for a common
or breached password.

### `PATCH /users/{user_id}` and `PUT /users/{user_id}/roles`

* Deactivating (`"is_active": false`) revokes the user's refresh tokens. Their next
  request returns `403 ACCOUNT_DISABLED`; their old access tokens stay invalid
  (`401 INVALID_TOKEN`) if the account is re-activated. Errors: `409 CANNOT_DEACTIVATE_SELF`.
* Role changes apply to the user's next request. Errors:
  `409 CANNOT_REMOVE_OWN_ADMIN_ROLE` when an administrator tries to drop their own
  `administrator` role.

---

## Account emails: verification, password reset, staff invitations

Added for the web app (audit F-09, F-10). Usable by the mobile app too: the bodies use
`email`, `code`, `password` and `full_name` only. Email goes through a provider
interface (`EMAIL_PROVIDER`); only `console` (logs the message, refused in production
with `503 EMAIL_UNAVAILABLE`) exists until a real provider is chosen.

Codes are 6 digits, single use, stored only as an HMAC, and expire
(`EMAIL_VERIFICATION_TTL_SECONDS` 30 min, `PASSWORD_RESET_TTL_SECONDS` 15 min,
`STAFF_INVITATION_TTL_SECONDS` 72 h). A code dies after `ACCOUNT_CODE_MAX_ATTEMPTS` (5)
wrong tries; asking for a new code replaces the old one, and wrong codes are also
counted per address across codes (`RATE_LIMIT_ACCOUNT_FAILURES_EMAIL`, then 429).
Requests are limited per IP and per address; code submissions per IP.

| Route | Body | Answer |
|---|---|---|
| `POST /auth/email-verification/request` | `{email}` | `202 {"status": "accepted"}` always. Sends a code only to an active, unverified account. |
| `POST /auth/email-verification/confirm` | `{email, code}` | `200 {"status": "verified"}` (sets `is_verified`), or `400 INVALID_CODE`. |
| `POST /auth/password/forgot` | `{email}` | `202 {"status": "accepted"}` always. Sends a code only to an active account (citizen or staff). |
| `POST /auth/password/reset` | `{email, code, password}` | `200 {"status": "password_reset"}`. Same password rules as register (`422 VALIDATION_ERROR`, `422 PASSWORD_BREACHED`; a refused password leaves the code usable). Revokes every refresh token and access token of the account. Staff still need their two-step code at the next sign-in. |
| `POST /auth/invitations/check` | `{email, code}` | `200 {"status": "valid"}` or `400 INVALID_CODE`. Does not use the code. |
| `POST /auth/invitations/accept` | `{email, code, password, full_name?}` | Creates the staff account and membership, then answers like a staff login: `{"mfa_required": true, "mfa_token", "mfa_stage": "enroll", "expires_in"}`. No tokens until two-step login is set up. `409 EMAIL_TAKEN`, `422` as for reset. |

Nothing in these answers says whether an address has an account. Registration itself
is unchanged: it does not send a verification email; the client calls
`/auth/email-verification/request` after sign-up.

Administrators invite staff with `POST /api/v1/web/staff-invitations` (camelCase, see
[WEB.md](WEB.md)).

## Error codes in this area

| HTTP | code | Endpoint(s) |
|---|---|---|
| 400 | `OTP_EXPIRED`, `OTP_INVALID` | `/auth/otp/verify` |
| 401 | `NOT_AUTHENTICATED` | any protected endpoint without a token |
| 401 | `INVALID_TOKEN`, `TOKEN_EXPIRED` | protected endpoints, `/auth/refresh`, `/auth/logout` |
| 401 | `INVALID_CREDENTIALS` | `/auth/login` |
| 401 | `TOKEN_REUSED` | `/auth/refresh` |
| 401 | `MFA_REQUIRED` | protected endpoints, staff token without two-step login |
| 401 | `MFA_CHALLENGE_INVALID` | `/auth/2fa/*` |
| 400 | `MFA_CODE_INVALID` | `/auth/2fa/*`, `/users/me/2fa/recovery-codes` |
| 403 | `CANNOT_RESET_OWN_MFA` | `/users/{user_id}/2fa/reset` |
| 409 | `MFA_ALREADY_ENABLED`, `MFA_NOT_SET_UP`, `MFA_RESET_REQUIRED` | two-step login endpoints |
| 403 | `ACCOUNT_DISABLED` | sign-in endpoints and any protected endpoint |
| 403 | `INSUFFICIENT_PERMISSIONS` | admin endpoints |
| 404 | `NOT_FOUND` | `/users/{user_id}` |
| 409 | `EMAIL_TAKEN`, `PHONE_TAKEN` | `/auth/register`, `POST /users` |
| 409 | `CANNOT_DEACTIVATE_SELF`, `CANNOT_REMOVE_OWN_ADMIN_ROLE` | admin updates |
| 422 | `VALIDATION_ERROR`, `INVALID_CURRENT_PASSWORD`, `PASSWORD_UNCHANGED`, `PASSWORD_BREACHED` | bodies, password change, register, admin create |
| 429 | `OTP_RATE_LIMITED` (with `Retry-After`), `OTP_ATTEMPTS_EXCEEDED` | OTP endpoints |
| 429 | `RATE_LIMITED` (with `Retry-After`) | register, login, refresh, OTP and two-step login endpoints (limits: `RATE_LIMIT_*` settings) |
| 400 | `INVALID_CODE` | account email confirmations (verification, reset, invitations) |
| 404 | `INVITATION_NOT_FOUND` | `/web/staff-invitations/{id}/*` |
| 409 | `INVITATION_CLOSED` | `/web/staff-invitations/{id}/*` |
| 503 | `SMS_UNAVAILABLE` | `/auth/otp/request` |
| 503 | `EMAIL_UNAVAILABLE` | account email routes when no email provider is available |
| 503 | `RATE_LIMITER_UNAVAILABLE` | rate-limited endpoints, when the shared rate-limit store (Redis) is down. Retry later. |

## Not yet implemented

* Changing email or phone. A real email provider (only the console provider exists).
