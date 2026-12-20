# Reports & media API (v1)

The report request/response contract between the backend and the citizen app / authority
dashboard (PLAN.md §14, Shared Task 1). General rules (base URL `/api/v1`, snake_case,
pagination envelope, error envelope, auth header) are in [CONVENTIONS.md](CONVENTIONS.md).
Interactive docs: `/docs`; machine-readable: `/api/v1/openapi.json`.

## Submitting a report: the flow

```
1. GET  /api/v1/report-categories              -> category picker
2. POST /api/v1/uploads                        -> media_id + upload URL     (per photo, max 3)
3. POST <upload.url> (form: fields + file)     -> file stored            (S3 storage)
   or PUT <upload.url> (raw bytes)            -> file stored            (local / R2)
   POST /api/v1/uploads/{media_id}/complete    -> media "uploaded"           (S3 storage)
4. POST /api/v1/reports {..., media_ids}       -> 201 report (status "submitted")
5. GET  /api/v1/reports/me                     -> track my reports
```

Photos are optional in Sprint 1 (the server setting `REPORTS_REQUIRE_PHOTO` is off). When
it is turned on, categories with `requires_photo: true` need at least one `media_id`.

## Identifiers

* `id` - UUID, the primary identifier for API calls.
* `reference` - human-readable, shown to users and quoted on the phone:
  `RW-{YYYY}-{NNNNNN}`, e.g. `RW-2026-000123`. `YYYY` is the (Ghana = UTC) year of
  submission; the number is a global counter (it does not restart each year, and gaps are
  possible). Treat it as an opaque string; it may grow beyond 6 digits.
* `GET /reports/{report_ref}` accepts either the UUID or the reference (case-insensitive).

## Statuses

| `status` | Meaning |
|---|---|
| `submitted` | Received; initial status of every new report |
| `under_review` | Being checked by a moderator / the ML pipeline |
| `verified` | Confirmed as a real hazard |
| `assigned` | Assigned to an agency / team / officer |
| `in_progress` | Work started |
| `resolved` | Fixed (`resolved_at` set) |
| `closed` | Done; terminal |
| `rejected` | Spam / not a hazard; terminal |
| `duplicate` | Same hazard as another report; terminal |
| `expired` | Transient hazard past its lifetime (e.g. obstruction 6 h); terminal |

These 10 values are the only ones these routes ever return. The web client tracks 21
finer *stages* (see [WEB.md](WEB.md#stages)); each stage maps to the nearest status
here (for example `acknowledged` and `prioritized` show as `verified`, `repair_completed`
as `in_progress`), and a database constraint stops a stage value from ever appearing in
`status`.

Categories: this route offers and accepts only the 7 codes above. Reports filed on the
web use the web taxonomy `RW01`..`RW22`; here they show the nearest of the 7 codes
(e.g. `RW10` street lighting shows as `infrastructure`).

`priority`: `low` | `medium` | `high` | `critical` (from the subcategory, else category, default).

`source`: `mobile` | `web` | `api` - from the `X-Client-Platform` request header
(`mobile` or `web`; anything else or missing is `api`). Apps should always send it.

Media `upload_status`: `pending` (slot created, waiting for the file) -> `uploaded` ->
`processing` -> `ready` (later sprints: ML worker) | `rejected` | `failed`.

## Endpoints

### `GET /report-categories` - public

Active categories in display order, each with its active `subcategories`. Not paginated.

```json
[
  {
    "id": "6b0b7a52-...",
    "code": "pothole",
    "name": "Pothole",
    "description": "Holes and surface failures in the road.",
    "requires_photo": true,
    "expires_after_hours": null,
    "default_priority": "medium",
    "subcategories": [
      {"id": "...", "code": "pothole.small", "name": "Small pothole", "description": null,
       "requires_photo": true, "expires_after_hours": null, "default_priority": "low"},
      {"id": "...", "code": "pothole.large", "name": "Large pothole", "description": null,
       "requires_photo": true, "expires_after_hours": null, "default_priority": "high"}
    ]
  },
  {"code": "traffic_signal", "...": "..."}
]
```

`expires_after_hours: null` means "until resolved".

### `POST /uploads` - requires `reports:create`

Registers one photo before the report is submitted.

Request:

```json
{"filename": "IMG_0042.jpg", "content_type": "image/jpeg", "size_bytes": 482133}
```

* `content_type`: `image/jpeg`, `image/png` or `image/webp`.
* `size_bytes`: exact file size, at most 10 MiB (10485760).

Response `201`:

```json
{
  "media_id": "0d819caa-1a01-4cd8-bc22-07a007ae65e2",
  "upload_status": "pending",
  "upload": {
    "url": "https://s3.af-south-1.amazonaws.com/<bucket>",
    "method": "POST",
    "headers": {},
    "fields": {
      "Content-Type": "image/jpeg",
      "key": "reports/2026/12/0d81...jpg",
      "x-amz-algorithm": "AWS4-HMAC-SHA256",
      "x-amz-credential": "...",
      "x-amz-date": "20261210T103713Z",
      "policy": "eyJleHBpcmF0aW9u...",
      "x-amz-signature": "..."
    },
    "expires_at": "2026-12-10T10:47:13.848052Z"
  }
}
```

Then upload the file before `expires_at` (10 minutes), according to `upload.method`:

* **`POST`** (S3 storage, staging/production): send a `multipart/form-data` request to
  `upload.url` containing every entry of `upload.fields` as a form field, followed by the
  file as the **last** field, named `file`. Do *not* send the `Authorization` header.
  The store refuses a file larger than the declared `size_bytes` or with another
  `Content-Type` (HTTP 400 from the store, `EntityTooLarge` / policy error). Afterwards
  call `POST /uploads/{media_id}/complete`.
* **`PUT`** with an absolute object-storage URL (S3-compatible stores without POST
  support, e.g. Cloudflare R2, `STORAGE_UPLOAD_METHOD=put`): send the raw bytes with
  exactly `upload.headers`, no `Authorization`, then call `complete`.
* **Local storage (development):** the URL is the API's own
  `PUT /api/v1/uploads/{media_id}/content` on `PUBLIC_BASE_URL` (never derived from the
  request's `Host` header); send your `Authorization: Bearer` header too.
  The upload is complete when it returns 200 (calling `complete` afterwards is harmless).

A client supports every case by branching on `upload.method` (form `POST` with `fields`,
or raw `PUT` with `headers`, adding `Authorization` only when the URL is on the API host)
and then always calling `complete`.

Upload slots that are never used, rejected files, and photos never attached to a report
are deleted by a cleanup job (`python -m rh.modules.media.cleanup`): unused slots about an
hour after they expire, unattached photos after `UPLOAD_UNATTACHED_RETENTION_HOURS` (24 h).
Submit the report soon after uploading.

### `PUT /uploads/{media_id}/content` - owner; local storage only

Body: the raw file. `Content-Type` must equal the declared type; the body must not be
larger than the declared `size_bytes` and must really be a JPEG/PNG/WebP. Returns `200`
with a [media object](#media-object). Returns 404 when the server uses S3 storage.

### `POST /uploads/{media_id}/complete` - owner

Checks the file is in storage, not larger than declared, and really a file of the
declared type (magic bytes), then marks it `uploaded`. Idempotent. Returns `200` with a
[media object](#media-object). A file that fails a check is deleted and the media becomes
`rejected` (`413 FILE_TOO_LARGE` / `415 UNSUPPORTED_MEDIA_TYPE`); register a new upload.

### `POST /reports` - requires `reports:create`

Headers: `Authorization: Bearer <token>`, `X-Client-Platform: mobile` (or `web`), optional
`Idempotency-Key` (alias for `client_request_id`).

Request:

```json
{
  "category": "pothole",
  "subcategory": "pothole.large",
  "description": "Deep pothole at the Legon main gate",
  "location": {"latitude": 5.6505, "longitude": -0.1962, "accuracy_m": 8.5},
  "location_description": "Main gate, University of Ghana",
  "captured_at": "2026-12-10T10:30:00Z",
  "media_ids": ["0d819caa-1a01-4cd8-bc22-07a007ae65e2"],
  "client_request_id": "5f0e8c1e-2b8f-4d8e-9a43-0c6a0b7f6b11"
}
```

| Field | Required | Rules |
|---|---|---|
| `category` | yes | Active top-level category `code` |
| `subcategory` | no | A subcategory of `category`: full code (`pothole.large`) or short form (`large`) |
| `description` | no | Max 1000 chars, trimmed; empty = `null` |
| `location.latitude` / `.longitude` | yes | WGS84 degrees; must be inside Ghana |
| `location.accuracy_m` | no | GPS accuracy in metres, >= 0 |
| `location_description` | no | Max 255 chars |
| `captured_at` | no | ISO-8601 (no offset = UTC); at most 5 min in the future and at most 30 days ago |
| `media_ids` | no | Up to 3, no duplicates; each from `POST /uploads` by the same user, `uploaded`, not attached yet |
| `client_request_id` | no | Max 64 chars. Idempotency key, see below |
| `road`, `landmark` | no | Max 200 chars each |
| `reported_region`, `reported_district` | no | Max 100 chars; as typed by the reporter (`region`/`district` in the response are derived separately) |
| `recurrence` | no | `Unknown`, `First noticed`, `Recurring` |
| `traffic_impact` | no | `Unknown`, `None seen`, `Slower traffic`, `Blocked route` |
| `obstruction` | no | Max 200 chars |
| `location_source` | no | `gps`, `manual`, `derived`, `device`, `adjusted` |
| `match_decision` | no | `different`, `uncertain`, `confirm`, `none` (stored only on this route) |

The optional fields above were added for the web report form (Dec 2026). Older clients
can ignore them: they are never required and are `null` when not sent. `severity` and
`priority_reason` appear in responses but are set by staff only; sending them is a 422. `priority_reason` is `null` for the reporter (staff-only reason).

Unknown fields are rejected (422 `VALIDATION_ERROR`).

**Idempotency / retries:** generate a `client_request_id` (e.g. a UUID) once per report the
user submits and reuse it for every retry. If a report with that key already exists for
this user, the API returns it with **`200`** instead of `201` and creates nothing. The key
can also be sent as an `Idempotency-Key` header; header and body must match if both are
sent (`422 IDEMPOTENCY_KEY_MISMATCH`). On this route a retry with a changed body still
returns the original report with `200` (unchanged behaviour); the web route answers `409`.

Response `201` (the report, owner view):

```json
{
  "id": "025bfaa3-f2cf-4755-8f5e-d77502e1d35c",
  "reference": "RW-2026-000001",
  "status": "submitted",
  "priority": "high",
  "source": "mobile",
  "category": {"code": "pothole", "name": "Pothole"},
  "subcategory": {"code": "pothole.large", "name": "Large pothole"},
  "description": "Deep pothole at the Legon main gate",
  "location": {"latitude": 5.6505, "longitude": -0.1962, "accuracy_m": 8.5},
  "location_description": "Main gate, University of Ghana",
  "region": null,
  "district": null,
  "captured_at": "2026-12-10T10:30:00Z",
  "submitted_at": "2026-12-10T10:37:13.885529Z",
  "updated_at": "2026-12-10T10:37:13.885529Z",
  "resolved_at": null,
  "media": [
    {
      "id": "0d819caa-1a01-4cd8-bc22-07a007ae65e2",
      "media_type": "image",
      "content_type": "image/jpeg",
      "size_bytes": 482133,
      "upload_status": "uploaded",
      "url": null,
      "created_at": "2026-12-10T10:37:13.833056Z"
    }
  ],
  "assigned_agency": null,
  "reporter_id": null,
  "road": null,
  "landmark": null,
  "reported_region": null,
  "reported_district": null,
  "recurrence": null,
  "traffic_impact": null,
  "obstruction": null,
  "location_source": null,
  "match_decision": null,
  "severity": null,
  "priority_reason": null
}
```

* `assigned_agency` becomes `{"id", "code", "name"}` once a report is assigned (later sprint).
* `region` / `district` are filled in a later sprint (boundary data).
* `reporter_id` is **only non-null in staff views** (`GET /reports`, or `GET /reports/{ref}`
  by agency staff / admins). The reporter's own views always show `null`. Reporter names,
  emails and phone numbers are never returned by these endpoints.

### `GET /reports/me` - requires `reports:read_own`

The caller's reports, newest first. Query: `page`, `page_size`, `status` (optional).

```json
{"items": [{"id": "...", "reference": "RW-2026-000001", "...": "..."}],
 "total": 1, "page": 1, "page_size": 20}
```

### `GET /reports/{report_ref}`

`report_ref` = UUID or reference. Visible to: the reporter; users with `reports:read_all`;
users with `reports:read_agency` who are active members of the report's assigned agency.
Anyone else gets **404 `REPORT_NOT_FOUND`** (existence is not revealed).

### `GET /reports/{report_ref}/history`

Status transitions, oldest first, same visibility as above. Not paginated.

```json
[
  {"id": "bb6160d2-...", "from_status": null, "to_status": "submitted", "note": null,
   "created_at": "2026-12-10T10:37:13.885529Z", "changed_by_id": null}
]
```

`changed_by_id` is only non-null in staff views.

### `GET /reports` - staff (`reports:read_agency` or `reports:read_all`)

`reports:read_all` lists every report; `reports:read_agency` only reports assigned to the
caller's active agencies (no membership -> empty page). Citizens get 403
`INSUFFICIENT_PERMISSIONS`. Newest first; page envelope of staff-view reports.

| Query | Example | Notes |
|---|---|---|
| `status` | `submitted` | One status |
| `category` | `pothole` | Category or subcategory code |
| `priority` | `high` | |
| `submitted_from` / `submitted_to` | `2026-12-01T00:00:00Z` | Inclusive, ISO-8601 |
| `bbox` | `-0.30,5.50,-0.05,5.75` | `min_lng,min_lat,max_lng,max_lat` (WGS84), e.g. the map viewport; each side at most 10 degrees (all of Ghana fits) |
| `page`, `page_size` | `1`, `20` | `page_size` max 100 |

## Media object

```json
{"id": "0d81...", "media_type": "image", "content_type": "image/jpeg", "size_bytes": 482133,
 "upload_status": "uploaded", "url": "https://...presigned GET, valid 5 min...",
 "created_at": "2026-12-10T10:37:13.833056Z"}
```

`url` is a short-lived download link with S3 storage (fetch the report again for a fresh
one). It is `null` while the upload is `pending`, and always `null` with local development
storage (serving local files is not implemented).

## Error codes

All errors use the standard envelope `{"error": {"code", "message", "details", "request_id"}}`.

| HTTP | `code` | When |
|---|---|---|
| 401 | `NOT_AUTHENTICATED` | No `Authorization` header |
| 401 | `INVALID_TOKEN` / `TOKEN_EXPIRED` | Bad or expired access token (refresh and retry) |
| 403 | `INSUFFICIENT_PERMISSIONS` | Missing permission (e.g. a citizen calling `GET /reports`) |
| 403 | `ACCOUNT_DISABLED` | Account deactivated |
| 404 | `REPORT_NOT_FOUND` | Unknown report, or one you may not see |
| 404 | `MEDIA_NOT_FOUND` | Unknown media id, or someone else's |
| 409 | `UPLOAD_ALREADY_COMPLETED` | `PUT .../content` on an upload that is already done or attached |
| 409 | `UPLOAD_EXPIRED` | `PUT .../content` after the upload slot expired; request a new one |
| 409 | `UPLOAD_NOT_RECEIVED` | `complete` called before the file was uploaded |
| 413 | `FILE_TOO_LARGE` | Declared or uploaded file larger than allowed / declared |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Not JPEG/PNG/WebP, `Content-Type` differs from the declared type, or the content is not a valid image |
| 422 | `VALIDATION_ERROR` | Schema validation (missing/unknown fields, lengths, ranges, `captured_at` in the future or over 30 days old, > 3 media) |
| 422 | `INVALID_CATEGORY` | Unknown or inactive `category` (or a subcategory code given as `category`) |
| 422 | `INVALID_SUBCATEGORY` | `subcategory` is not an active subtype of `category` |
| 422 | `LOCATION_OUTSIDE_GHANA` | Point outside Ghana (bounding box lat 4.5..11.5, lng -3.5..1.5 for now) |
| 422 | `INVALID_MEDIA` | A `media_ids` entry is unknown, someone else's, not uploaded yet, or already attached (`details[].field` = `body.media_ids.<index>`) |
| 422 | `PHOTO_REQUIRED` | Only when `REPORTS_REQUIRE_PHOTO=true` and the category requires a photo |
| 422 | `IDEMPOTENCY_KEY_MISMATCH` | `Idempotency-Key` header and `client_request_id` both sent with different values |
| 422 | `EMPTY_FILE` | `PUT .../content` with an empty body |
| 422 | `INVALID_BBOX` | Malformed `bbox`, or a side longer than 10 degrees |
| 429 | `RATE_LIMITED` | `POST /reports` (default 20/hour per user) or `POST /uploads` (60/hour per user); wait `Retry-After` seconds |

## Not in Sprint 1

Per-IP report limits and trust-score-based limits (PLAN.md §8; per-user limits exist),
GPS-accuracy policy, report editing / status change / assignment
endpoints, the public incident map, `202 Accepted` + ML analysis (`PENDING_ANALYSIS` in
PLAN.md §3 is represented by `submitted` for now), thumbnails, face/plate blurring and
EXIF checks (ML worker), serving local files.
