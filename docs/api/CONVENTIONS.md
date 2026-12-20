# RoadWatch API conventions (v1)

The contract between the backend and its clients (web dashboard, mobile app, ML
worker). Interactive docs: `http://localhost:8000/docs` (Swagger) and `/redoc`;
machine-readable spec: `/api/v1/openapi.json` (use it to generate the TypeScript client).

## Base URL and versioning

* Every endpoint is under **`/api/v1`**, e.g. `GET /api/v1/health`.
* Breaking changes ship as `/api/v2`. v1 only gets additive changes (new endpoints,
  new optional request fields, new response fields) - clients must ignore unknown
  response fields.
* Exceptions: `GET /health` (load balancer), `/docs`, `/redoc`.

## Naming

* Paths use **plural kebab-case nouns**: `/api/v1/reports`, `/api/v1/report-categories`,
  `/api/v1/reports/{report_id}`.
* JSON fields are **snake_case**: `{"category_id": "...", "created_at": "..."}`.
  **Exception:** routes under `/api/v1/web/...` are for the web client and use
  camelCase and a cursor envelope instead; see [WEB.md](WEB.md). They share the same
  services and rules; nothing about the snake_case routes changed.
* IDs are UUID strings. Timestamps are ISO-8601 in UTC with offset
  (`2026-12-10T10:08:18.464925Z`).

## Requests

* Bodies are JSON (`Content-Type: application/json`) unless an endpoint says otherwise.
* Unknown fields in a request body are rejected with `422 VALIDATION_ERROR`.
* Strings have maximum lengths; see each schema in the OpenAPI spec.
* Text may not contain the NUL character (`\u0000`): in a body it is a
  `422 VALIDATION_ERROR`, in the URL path or query string (`%00`) a `400 BAD_REQUEST`.
* Authentication: `Authorization: Bearer <access_token>`. Access tokens live 15
  minutes; refresh tokens 7 days (exchange via the auth endpoints).
* Optional `X-Request-ID` header (`[A-Za-z0-9._-]{1,128}`); the server echoes it, or
  generates one, in the `X-Request-ID` response header. The same value is also sent as
  `X-Correlation-ID` (the name the web client reads). Both are exposed to browsers.
* Optional `Idempotency-Key` header on routes that support retries (`POST /reports`,
  `POST /web/reports`): an alias for the body's `client_request_id`. If both are sent
  they must be equal, otherwise `422 IDEMPOTENCY_KEY_MISMATCH`.

## Responses

| Operation | Status | Body |
|---|---|---|
| Read one | `200` | the resource object |
| List | `200` | page envelope (below) |
| Create | `201` | the created resource |
| Accepted for async processing | `202` | resource with its pending status |
| Update (`PATCH`) | `200` | the updated resource |
| Delete | `204` | empty |

### Pagination

Query: `?page=1&page_size=20` (`page` 1-1,000,000, `page_size` 1-100, default 20).

```json
{"items": [ ... ], "total": 42, "page": 1, "page_size": 20}
```

## Errors

All errors share one shape:

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Report not found",
    "details": null,
    "request_id": "6f1c0e2a9b..."
  }
}
```

* Switch on `code` (stable), not on `message` (human text, may change).
* `details` is `null` or a list of `{"field": "body.title", "message": "...", "type": "..."}`.
  For validation errors, `field` is the dotted location (`body.x`, `query.page_size`,
  `path.report_id`).
* Quote `request_id` when reporting a bug.

| HTTP | code |
|---|---|
| 400 | `BAD_REQUEST` |
| 401 | `UNAUTHORIZED`, `NOT_AUTHENTICATED` (no token), `INVALID_TOKEN`, `TOKEN_EXPIRED` (refresh and retry) |
| 403 | `FORBIDDEN`, `ACCOUNT_DISABLED`, `INSUFFICIENT_PERMISSIONS` |
| 404 | `NOT_FOUND` |
| 405 | `METHOD_NOT_ALLOWED` |
| 409 | `CONFLICT` (or a specific code such as `PHONE_TAKEN`) |
| 422 | `VALIDATION_ERROR` |
| 429 | `RATE_LIMITED` |
| 500 | `INTERNAL_ERROR` |
| 503 | `SERVICE_UNAVAILABLE`; `RATE_LIMITER_UNAVAILABLE` (Redis down, fail closed) comes with `Retry-After: 5` |

## Health

* `GET /api/v1/health` - liveness: `{"status": "ok", "app", "version", "environment", "timestamp"}`.
* `GET /api/v1/health/ready` - readiness: checks the database, PostGIS and (with
  `RATE_LIMIT_BACKEND=redis`) Redis; `503 SERVICE_UNAVAILABLE` if any is down.
  `checks.rate_limiter` is `"ok"` (Redis) or `"in-process"` (memory backend).
