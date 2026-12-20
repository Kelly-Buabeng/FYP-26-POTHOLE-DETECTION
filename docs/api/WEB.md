# Web routes (`/api/v1/web`): integration note for the web team

These routes exist so the web app (`apps/web`) can switch from its mocks to the real
API without changing its zod models. They use **camelCase JSON** and the **cursor
envelope** the web's `services/contracts.ts` expects. They call the same services as
the mobile routes, so every rule (permissions, the 30-day observation window, the
10-degree map box, Ghana bounds, rate limits, upload checks) is identical.

Nothing here changes the snake_case routes the mobile app uses.

## Common rules

| Topic | Rule |
|---|---|
| Base | `https://<api>/api/v1/web/...` |
| Auth | `Authorization: Bearer <access token>` from `POST /api/v1/auth/login` (or `/2fa/*` for staff). Token endpoints are shared with mobile and stay snake_case: see [AUTH.md](AUTH.md). |
| Casing | Requests and responses are camelCase. Unknown or snake_case request keys are a 422. |
| Organisation | Optional `X-Organization-Id: <agency uuid>`. Checked against your active memberships on every request; otherwise `403 ORGANIZATION_FORBIDDEN`. Citizens omit it (`personal` is treated as "none"). With it, staff only see and act on that agency's reports. |
| Retries | `Idempotency-Key: <uuid>` header (or `clientRequestId` in the body). Same key + same body = the original result with `200`. Same key + different body = `409 IDEMPOTENCY_CONFLICT`. |
| Correlation | Every response has `X-Correlation-ID` (same as `X-Request-ID`); lists also carry it as `meta.correlationId`. |
| Errors | Always `{"error": {"code", "message", "details", "request_id"}}`. Read `error.code`, not just the status. `429` and `503 RATE_LIMITER_UNAVAILABLE` carry `Retry-After`. |
| Ownership | Never send `ownerId` or `organizationId` in a body: it is a 422. The owner is always the token's user. |

### Lists

```
GET /api/v1/web/reports/mine?limit=20&sort=updatedAt:desc&cursor=<page.nextCursor>
```

```json
{
  "data": [ ... ],
  "page": {"nextCursor": "eyJ1Ijoi...", "total": 42},
  "meta": {"correlationId": "6f1c...", "asOf": "2026-12-20T19:30:00Z",
           "quality": "complete", "source": "service"}
}
```

`limit` 1-100 (default 20); `sort` `updatedAt:desc` (default) or `updatedAt:asc`;
`cursor` is opaque, pass `page.nextCursor` back unchanged (`null` = last page). A
changed or malformed cursor, or a cursor used with the other sort, is
`422 INVALID_CURSOR`.

## Categories

`GET /web/categories` (public) returns `RW01`..`RW22`:

```json
{"id": "RW01", "title": "Road surface defects", "group": "Group A — Structural infrastructure",
 "requiresPhoto": false, "expiresAfterHours": null, "legacyCode": "pothole"}
```

Subtypes are free text (`subtypeLabel`), because the web's subtype ids are not
approved. Mobile reports show on the web with the RW parent of their mobile code.

## Stages

`stage` is the web's label (exactly the values in `incidents/models.ts`), `stageCode`
the machine code. Each stage maps to a mobile status:

| stageCode | stage | mobile `status` |
|---|---|---|
| `reported` | Reported | submitted |
| `under_verification` | Under verification | under_review |
| `verified` | Verified | verified |
| `routed` | Routed | verified |
| `acknowledged` | Acknowledged | verified |
| `assessment_scheduled` | Assessment scheduled | verified |
| `prioritized` | Prioritized | verified |
| `assigned` | Assigned | assigned |
| `repair_scheduled` | Repair scheduled | assigned |
| `in_progress` | In progress | in_progress |
| `repair_completed` | Repair completed | in_progress |
| `resolution_verified` | Resolution verified | resolved |
| `closed` | Closed | closed |
| `rejected` | Rejected | rejected |
| `duplicate` | Duplicate | duplicate |
| `expired` | Expired | expired |
| `transferred` | Transferred | under_review |
| `awaiting_resources` | Awaiting resources | (unchanged) |
| `on_hold` | On hold | (unchanged) |
| `escalated` | Escalated | (unchanged) |
| `reopened` | Reopened | under_review |

`state` (the web's report state) is derived: `reported` = `accepted`,
`under_verification` = `under-review`, `rejected` = `rejected`, anything else =
`approved`.

## Reports

| Method and path | Who | Notes |
|---|---|---|
| `POST /web/reports` | `reports:create` (citizens) | 201 created, 200 retry, 409 key reused with a different body |
| `GET /web/reports/mine` | `reports:read_own` | Cursor list; filters `categoryId`, `stage` (code) |
| `GET /web/reports` | staff (`reports:read_all` or `reports:read_agency`) | Cursor list; filters `categoryId`, `stage`, `bbox` (`minLng,minLat,maxLng,maxLat`, sides at most 10 degrees), `updatedFrom` |
| `GET /web/reports/{id or reference}` | owner or staff | 404 if not visible (also outside your `X-Organization-Id`) |
| `GET /web/reports/{id}/history` | owner or staff | Owners see citizen-safe events only; staff see all, with `actorId` |

### `POST /web/reports`

```json
{
  "categoryId": "RW01",
  "subtypeLabel": "Potholes",
  "description": "Pothole on Castle Road.",
  "location": {"latitude": 5.558, "longitude": -0.184, "accuracyMetres": 30, "source": "device"},
  "locationDescription": "Outer lane, near the castle gate",
  "road": "Castle Road", "landmark": "", "region": "Greater Accra", "district": "",
  "observedAt": "2026-12-20T08:40",
  "recurrence": "Unknown", "traffic": "Slower traffic", "obstruction": "",
  "matchDecision": "none", "matchIncidentId": null,
  "evidenceIds": [],
  "clientRequestId": "6f1c1f6e-8b1e-4c8a-9a59-2b3a1b0d2a11"
}
```

| Field | Rule |
|---|---|
| `categoryId` | `RW01`..`RW22` (`422 INVALID_CATEGORY`) |
| `location.latitude/longitude` | **Required**, inside Ghana (`422 LOCATION_OUTSIDE_GHANA`). A road or landmark alone is not accepted. Convert the form's string `lat`/`lng` to numbers. |
| `location.source` | `gps`, `manual`, `derived`, `device` or `adjusted` (both web vocabularies) |
| `description` | Up to 2000 characters. Required for `RW22` (`422 DESCRIPTION_REQUIRED`) |
| `observedAt` | ISO-8601; no offset means UTC (Ghana time). Not in the future, **at most 30 days ago** (422) |
| `recurrence` | `Unknown`, `First noticed`, `Recurring` |
| `traffic` | `Unknown`, `None seen`, `Slower traffic`, `Blocked route` |
| `road`, `landmark`, `obstruction` | Up to 200 characters; empty string = null |
| `region`, `district` | As typed, up to 100 characters |
| `matchDecision` | `different`, `uncertain`, `confirm`, `none`. `confirm` needs `matchIncidentId` (`422 MATCH_REQUIRED`) |
| `evidenceIds` | Up to 3 media ids from `POST /api/v1/uploads`, uploaded by you and not yet attached (`422 INVALID_MEDIA`). Upload only when the user submits: unattached uploads are deleted after 24 hours. |

### Report object

```json
{
  "id": "6d2c...", "reference": "RW-2026-000123", "version": 1,
  "reporterId": "your-user-id", "categoryId": "RW01", "categoryTitle": "Road surface defects",
  "subtypeLabel": "Potholes", "description": "Pothole on Castle Road.",
  "location": {"latitude": 5.558, "longitude": -0.184, "accuracyMetres": 30.0, "source": "device"},
  "locationDescription": null, "road": "Castle Road", "landmark": null,
  "region": "Greater Accra", "district": null, "recurrence": "Unknown",
  "traffic": "Slower traffic", "obstruction": null, "matchDecision": "none",
  "observedAt": "2026-12-20T08:40:00Z", "acceptedAt": "2026-12-20T10:41:02.1Z",
  "updatedAt": "2026-12-20T10:41:02.1Z", "resolvedAt": null,
  "state": "accepted", "stage": "Reported", "stageCode": "reported",
  "severity": null, "priority": {"label": "Medium", "reason": null},
  "incidentId": null, "evidenceIds": [], "assignedAgency": null, "source": "web"
}
```

* `observedAt` falls back to `acceptedAt` when the reporter gave no time.
* `description` can be `null` (the web form makes it optional, but the web's
  `reportSchema` says `min(1)`: one of the two needs to change on the web side).
* `location.source` can be `null`, `device` or `adjusted`; the web's
  `geospatial/models.ts` only allows `gps | manual | derived`.
* `severity` is `Minor`..`Critical` or `null`. `priority.label` is the web wording
  (`Urgent`, `Next available`, `Planned`) once staff set it; reports prioritised before
  that (mobile or category default) show `Low`..`Critical`. `priority.reason` is
  `null` for reporters (it is a staff reason).
* `reporterId` is your own id in your views and the reporter's id in staff views.

## Staff actions

`POST /api/v1/web/reports/{id}/actions/{action}`: one route per action, all returning
the updated report object (`200`). Needs a staff token (two-step login done) and
`reports:update_status`; some actions need `reports:assign` (supervisor and
administrator). The report must be visible to you as staff (your agency, or every
report for administrators) and inside `X-Organization-Id` when you send it.

Every body carries the web's command fields:

```json
{"version": 3, "reason": "Checked the photo and the location.", "key": "6f1c..."}
```

| Field | Rule |
|---|---|
| `version` | The `version` you last read. If someone changed the report since: `409 VERSION_CONFLICT`, nothing changes, `details[0].message` says the current version. Refresh and compare. |
| `reason` | Required, 1 to 1000 characters, not blank. Staff-only: stored in history and the audit log, never shown to the reporter. |
| `key` | Optional retry key (or `Idempotency-Key` header; both must agree). Same key + same body returns the current report and changes nothing. Same key + other body: `409 IDEMPOTENCY_CONFLICT`. |

| Action | Extra fields | Allowed from | Result | Permission |
|---|---|---|---|---|
| `stage` | `toStage` (label like `Repair scheduled` or code `repair_scheduled`) | see table below | target stage | see below |
| `verify` | none | `Under verification` | `Verified` | update_status; not your own report |
| `reject` | none | `Under verification` | `Rejected` | update_status; not your own report |
| `reclassify` | `categoryId` (`RW01`..`RW22`), `subtypeLabel?` | `Reported`, `Under verification`, `Verified` | stage unchanged | update_status |
| `merge` | `targetReportId` (id or reference) | `Reported`, `Under verification` | `Duplicate`; target must be another open report you can act on | update_status; not your own report |
| `request-evidence` | `messageToReporter` (1 to 500) | `Reported`, `Under verification` | stage unchanged; message shown in the reporter's history | update_status |
| `severity` | `severity`: `Minor`, `Low`, `Moderate`, `High`, `Critical` | any open stage after verification | stage unchanged | update_status |
| `priority` | `priority`: `Urgent`, `Next available`, `Planned` | any open stage after verification | `Assessment scheduled` -> `Prioritized`; otherwise unchanged | update_status; changing an existing priority needs assign |
| `assign` | `agencyId`, `teamId?`, `officerId?` | `Verified` .. `In progress`, pauses | `Prioritized` -> `Assigned`; otherwise a hand over | assign; only administrators can assign outside their own agency |

`stage` rows (the web's lifecycle matrix is still "proposed", so only its forward rows
are open; everything else is `409 TRANSITION_NOT_APPROVED`):

| From | To | Permission |
|---|---|---|
| Reported | Under verification | update_status |
| Verified | Routed | assign |
| Routed | Acknowledged | update_status |
| Acknowledged | Assessment scheduled | update_status |
| Assigned | Repair scheduled | update_status |
| Repair scheduled | In progress | update_status |
| In progress | Repair completed | update_status |
| Repair completed | Resolution verified | update_status, and not the person who recorded completion (`403 INDEPENDENT_REVIEW_REQUIRED`) |
| Resolution verified | Closed | update_status |
| Assigned, Repair scheduled, In progress | On hold, Awaiting resources | update_status |
| any accepted open stage | Escalated | update_status |
| On hold, Awaiting resources, Escalated | the stage it was entered from (only) | assign |

Not open until the lifecycle is approved: `Closed -> Reopened`, merge reversal,
`Transferred`, `Expired`.

Mobile view: the report's legacy `status` follows the stage table above (a pause keeps
the previous status; `Repair completed` stays `in_progress` until resolution is
verified). A status history row is written only when the legacy status changes.

Errors: `403 INSUFFICIENT_PERMISSIONS`, `ORGANIZATION_FORBIDDEN`,
`SELF_REVIEW_FORBIDDEN`, `INDEPENDENT_REVIEW_REQUIRED`; `404 REPORT_NOT_FOUND`
(including reports outside your scope); `409 VERSION_CONFLICT`,
`TRANSITION_NOT_APPROVED`, `IDEMPOTENCY_CONFLICT`; `422 VALIDATION_ERROR`,
`INVALID_STAGE`, `INVALID_CATEGORY`, `INVALID_ASSIGNMENT`, `MERGE_TARGET_INVALID`,
`IDEMPOTENCY_KEY_MISMATCH`.

History (`GET /web/reports/{id}/history`): staff see every event with `actorId` and
`reason`; reporters see only citizen-safe events, with the lifecycle doc's citizen
wording in `note` (for example `Verified issue`) and `reason`/`actorId` as `null`.

## Incidents

An incident is one physical issue; several reports can describe it. It is created when
its first report is **verified** (never on submission). Other reports join it when the
reporter confirms a suggested match, or when staff merge a duplicate. Stage, severity,
priority and assignment come from the incident's primary report, so staff change them
with the report actions above (use the incident's `primaryReportId` and `version`).

| Route | Who | Returns |
|---|---|---|
| `GET /web/incidents?cursor&limit&sort&categoryId` | any signed-in user | Envelope of `{id, title, categoryId, stage, updatedAt}` (exactly the web's pick). Staff: incidents in their scope (and `X-Organization-Id`). Others: all incidents. |
| `GET /web/incidents/{id}` | staff in scope | The web's `incidentSchema` plus `primaryReportId`. `organizationId` is `null` until assigned; `jurisdictionId` and `assetId` are always `null` (no such registers yet). `404 INCIDENT_NOT_FOUND` otherwise. |
| `GET /web/incidents/nearby?latitude&longitude&categoryId` | reporters (`reports:create`) | "Possible matches near here": up to 5 open incidents of the same RW category within its `dedup_radius_m` (default 100 m), nearest first, each with `distanceMetres`. |
| `GET /web/public/incidents?cursor&limit&sort&bbox&categoryId&stage&severity&area&q` | any signed-in user | Citizen map and list. `bbox` sides <= 10 degrees (`422 INVALID_BBOX`). |
| `GET /web/public/incidents/{id}` | any signed-in user | One citizen-safe incident. |

Citizen-safe incident (`public` routes and `nearby`):

```json
{"id": "...", "title": "Potholes · Castle Road", "categoryId": "RW01",
 "categoryTitle": "Road surface defects", "stage": "Verified", "stageCode": "verified",
 "citizenStatus": "Verified issue", "severity": null, "road": "Castle Road",
 "area": "Osu", "location": {"latitude": 5.558, "longitude": -0.184},
 "reportCount": 2, "updatedAt": "2026-12-20T10:41:02Z"}
```

No reporter ids, report ids, photos or media URLs (blurring does not exist yet), and
coordinates are rounded to 4 decimals (about 11 m).

Confirming a match on submit: send `"matchDecision": "confirm"` and
`"matchIncidentId": "<id from nearby>"` with `POST /web/reports`. The incident must be
open, of the same RW category and within its radius of the submitted location, otherwise
`422 INCIDENT_NOT_FOUND` and nothing is saved. The new report still goes through its own
verification; its `incidentId` is set straight away.

Note on radii: `RW01` matches within 15 m (seeded `dedup_radius_m`). Phone GPS is often
less accurate than that, so the web should still offer "Unsure" when nothing is found.

## Accounts

Sign-up, sign-in, refresh and sign-out use the shared `/api/v1/auth` routes (snake_case,
see [AUTH.md](AUTH.md)). The web's entry steps map to:

| Web step | Route |
|---|---|
| `register` | `POST /auth/register` `{email, password}` (no name needed), then `POST /auth/email-verification/request` |
| `verify-email`, `resend` | `POST /auth/email-verification/confirm` `{email, code}` / `.../request` |
| `recovery`, `institution-recovery` | `POST /auth/password/forgot` `{email}` |
| `reset`, `institution-reset` | `POST /auth/password/reset` `{email, code, password}` |
| `invitation` | `POST /auth/invitations/check` `{email, code}` (the web form must also collect the email) |
| `activate` | `POST /auth/invitations/accept` `{email, code, password}` -> `mfa_stage: "enroll"` |
| `mfa` / `verify` | `/auth/2fa/setup` + `/auth/2fa/enable` (first time, QR code) or `/auth/2fa/verify` |

Administrators:

| Route | Body / answer |
|---|---|
| `POST /web/staff-invitations` | `{email, role: "authority_officer" | "supervisor", agencyId, teamId?, fullName?}` -> `201 {id, email, role, agencyId, teamId, expiresAt, status: "pending"}`. Needs `users:manage`. `409 EMAIL_TAKEN`, `422 VALIDATION_ERROR`. |
| `POST /web/staff-invitations/{id}/resend` | New code by email; returns the new invitation (new `id`). `409 INVITATION_CLOSED` if used or revoked. |
| `POST /web/staff-invitations/{id}/revoke` | `status: "revoked"`; the code stops working. |

## Preferences, follows, saved areas

All are the caller's own data (other people's ids are 404).

| Route | Body / answer |
|---|---|
| `GET /web/users/me/preferences` | `{location, private, topics, savedAreas: [{id, name}], following: [incidentId]}`. Defaults: `location` and `private` true, every topic on. |
| `PATCH /web/users/me/preferences` | Any of `{location, private, topics}`. `topics` from: `Report status`, `Evidence request`, `Maintenance`, `Followed incident`, `Saved area`, `Announcement`. |
| `PUT /web/users/me/follows/{incidentId}` | `204`, idempotent. `404 INCIDENT_NOT_FOUND`, `409 FOLLOW_LIMIT_REACHED` (200). |
| `DELETE /web/users/me/follows/{incidentId}` | `204`. |
| `POST /web/users/me/saved-areas` | `{name}` (as the web shows areas, e.g. `Osu`) -> `201 {id, name}`; the same name again returns the existing one. `409 SAVED_AREA_LIMIT_REACHED` (20). |
| `DELETE /web/users/me/saved-areas/{id}` | `204`, `404 SAVED_AREA_NOT_FOUND`. |

Device settings are **not** stored: `large`, `reduce`, `saveData` and `local` stay in the
browser, and sending them is a 422. The display name stays on
`PATCH /api/v1/users/me` (`full_name`). Data export and account deletion (`requests`)
are not built yet.

## Notifications

| Route | Answer |
|---|---|
| `GET /web/notifications?cursor&limit&sort&unread` | Envelope of notifications, newest first by default. |
| `POST /web/notifications/{id}/read` | The notification with `readAt` set. `404 NOTIFICATION_NOT_FOUND` for someone else's. |
| `POST /web/notifications/read-all` | `{updated: n}`. |

```json
{"id": "...", "recipientId": "...", "messageKey": "report.stage.routed",
 "topic": "Report status", "text": "RW-2026-000123 · Sent to responsible authority",
 "entityType": "report", "entityId": "...", "href": "reports/<id>",
 "createdAt": "...", "readAt": null}
```

Generated from staff actions: the reporter gets `Report status` on every stage change of
their report and `Evidence request` when staff ask for more; followers get `Followed
incident` when the incident's stage changes. Each person's `topics` are respected and
the staff member who acted is never notified. Texts use the lifecycle doc's citizen
wording or the staff message to the reporter, never the staff reason. Not generated yet:
`Maintenance`, `Saved area` and `Announcement` (no source events exist), and nothing is
pushed or emailed (in-app only).

## Enquiries

`POST /api/v1/web/enquiries` (no sign-in): `{email, topic, message}` with `topic` one of
`General`, `Partnerships`, `Accessibility` and `message` up to 2000 characters, at most
2 links. Always `202 {"status": "accepted"}` when valid. Stored for the team; nothing is
emailed. Limits: `RATE_LIMIT_ENQUIRY_IP` (5 an hour) per IP and 3 an hour per address
(`429 RATE_LIMITED` with `Retry-After`). Optional honeypot field `website`: render it
hidden; if a bot fills it the answer is the same but nothing is stored.
`422 VALIDATION_ERROR` or `TOO_MANY_LINKS`.
