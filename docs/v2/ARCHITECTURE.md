# Road Hazard Reporting Platform (v2) — Architecture Plan

> Status: **DRAFT for team review** · Supersedes the FYP prototype in this repo.
> Scope: a national, citizen-facing platform for Ghana to report and track
> potholes, faulty traffic lights, and other serious road hazards.

---

## 1. What we are building

| Capability | Description |
|---|---|
| **Pothole reporting (AI-assisted)** | User takes a photo; an ML model confirms a pothole, estimates size/severity, and the report is pinned to the exact GPS location. |
| **Faulty traffic light reporting** | User picks the junction (snapped to known traffic-light locations) and the fault type: *all lights out, stuck on red, flashing, wrong phase, damaged/knocked-down pole*. |
| **General road hazard reporting** | Broken-down vehicle in a dangerous spot, accident, debris/fallen tree, flooding, missing manhole/drain cover, oil spill, missing/damaged road sign, collapsed culvert/bridge edge, pedestrian hazards (open drains, broken walkways). |
| **Live hazard map** | Public map of active incidents, filterable by type, severity, region. |
| **Nearby alerts** | Drivers/pedestrians get notified of severe hazards on or near their route. |
| **Authority dashboard** | Agencies (road authorities, MMDAs, police) see incidents in *their* jurisdiction, assign, update status, and close them. |
| **Feedback loop** | Reporters are notified when their report is acknowledged/fixed. Verified photos feed back into model training. |

### Non-functional targets

| Target | Value |
|---|---|
| Concurrent users (launch) | **≥ 200**, designed and load-tested for **2,000** (10× headroom) |
| Report submission latency (API ack) | p95 < 500 ms (ML runs asynchronously) |
| ML verdict on a photo | p95 < 10 s after upload |
| Map/list API | p95 < 300 ms |
| Availability | 99.5% to start, 99.9% later |
| Works on | Low-end Android over 3G, intermittent connectivity (offline queueing) |
| Data protection | Ghana **Data Protection Act, 2012 (Act 843)** — register with the Data Protection Commission; blur faces & number plates |

---

## 2. Monolith vs microservices — decision

**Decision: a _modular monolith_ for the core API, plus a _separate ML inference
worker_. Not full microservices.**

### Why not microservices (yet)

- **The load does not need it.** 200 concurrent users is roughly 20–60 requests/second
  (see §7). One well-built API process handles hundreds of req/s, and two or three
  replicas behind a load balancer give redundancy and 10× headroom.
- **A small team pays a large tax with microservices:** service-to-service auth,
  distributed tracing, network failures between services, separate deploy pipelines,
  data consistency across databases. That is time taken away from the ML model and the product.
- **Our domain is tightly coupled.** A report, its incident, its media, its
  moderation status, and its agency assignment are all read together. Splitting
  them across services would mean many cross-service calls.

### Why the ML worker *is* separate

- It has a **completely different resource profile**: CPU/GPU-heavy, large memory
  (model weights), slow (seconds) vs. the API (I/O-bound, milliseconds).
- It must **scale independently.** A burst of photo uploads should not slow down map
  browsing.
- It lets us **ship new model versions** without redeploying the API.
- If it crashes or falls behind, reports are still accepted and queued (graceful degradation).

### "Modular" means

The monolith is split internally into modules with clear boundaries
(`auth`, `reports`, `incidents`, `media`, `geo`, `agencies`, `notifications`,
`moderation`). Modules talk through Python interfaces and domain events, **never by
reaching into each other's tables**. If one module later needs to become its own
service (most likely `notifications` or `geo`), we can extract it without a rewrite.

---

## 3. High-level architecture

```mermaid
flowchart LR
    subgraph Clients
        MA[Mobile app<br/>Android / iOS]
        WEB[Public web map]
        DASH[Agency dashboard]
        USSD[USSD / WhatsApp<br/>phase 3]
    end

    CDN[CDN + WAF]
    LB[Load balancer]

    subgraph Core["Core API — modular monolith (2–N replicas)"]
        AUTH[auth]
        REP[reports]
        INC[incidents]
        MED[media]
        GEO[geo]
        AG[agencies]
        MOD[moderation]
        NOTIF[notifications]
    end

    subgraph Async
        Q[(Redis<br/>queue + cache)]
        W[ML inference worker<br/>1–N replicas]
        BG[Background jobs<br/>dedup, expiry, digests]
    end

    PG[(PostgreSQL 16<br/>+ PostGIS)]
    OBJ[(Object storage<br/>S3-compatible)]
    PUSH[FCM / APNs]
    SMS[SMS gateway]

    MA & WEB & DASH --> CDN --> LB --> Core
    MA -- presigned upload --> OBJ
    Core --> PG
    Core --> Q
    Q --> W
    Q --> BG
    W --> OBJ
    W --> PG
    NOTIF --> PUSH
    AUTH --> SMS
```

### Life of a pothole report

1. App takes a photo **in-app only** (no gallery uploads for hazards; this reduces fake
   reports) and captures GPS + accuracy + heading + timestamp.
2. App calls `POST /reports/uploads` → API returns a **presigned upload URL**. The app
   uploads the image **directly to object storage** (the API never handles image bytes,
   which is the main thing that lets it scale).
3. App calls `POST /reports` with metadata + media key. API validates (inside Ghana,
   GPS accuracy acceptable, rate limits), stores the report as `PENDING_ANALYSIS`, publishes a
   job, returns `202 Accepted` in under 500 ms.
4. ML worker pulls the job, runs detection, writes results (boxes, class, confidence,
   estimated severity), blurs faces/plates, and creates the public thumbnail.
5. The **dedup/clustering** job attaches the report to an existing nearby **incident**
   of the same type, or opens a new one.
6. The incident is routed to the responsible **agency** by jurisdiction polygon.
7. The reporter gets a push notification: *"Pothole confirmed. Sent to <Agency>."*

Traffic-light and other-hazard reports follow the same flow. The ML step is optional
for them: run a general classifier for plausibility checks and image moderation.

---

## 4. Core domain model

The key idea is **separating *reports* (what one citizen sent) from *incidents*
(the real-world problem)**. Ten people reporting the same pothole should create
**one incident with ten confirmations**, not ten tickets.

```mermaid
erDiagram
    USER ||--o{ REPORT : submits
    REPORT }o--|| INCIDENT : "clustered into"
    REPORT ||--o{ MEDIA : has
    MEDIA ||--o{ ML_RESULT : analysed_by
    INCIDENT }o--|| AGENCY : "assigned to"
    AGENCY ||--o{ JURISDICTION : covers
    INCIDENT ||--o{ INCIDENT_EVENT : "status history"
    TRAFFIC_SIGNAL ||--o{ INCIDENT : "faults on"
    USER ||--o{ VOTE : "confirms / disputes"
    VOTE }o--|| INCIDENT : on
```

| Entity | Key fields |
|---|---|
| `users` | id, phone (verified), display_name, role (`citizen`, `moderator`, `agency_staff`, `admin`), agency_id, trust_score |
| `reports` | id, user_id, category, subtype, description, `location geography(Point)`, gps_accuracy_m, heading, captured_at, device_info, status, incident_id |
| `media` | id, report_id, storage_key, blurred_key, thumb_key, sha256, width/height, exif_ok |
| `ml_results` | media_id, model_name, model_version, detections JSONB, top_confidence, severity_estimate, latency_ms |
| `incidents` | id, category, subtype, severity (1–5), status, `location`, road_name, region/district, agency_id, report_count, first/last_reported_at, expires_at, resolved_at |
| `incident_events` | incident_id, actor_id, from_status, to_status, note, created_at (full audit trail) |
| `agencies` | id, name, type (`GHA`, `DUR`, `DFR`, `MMDA`, `MTTD`, `NADMO`, …), contact channels |
| `jurisdictions` | agency_id, category scope, `area geography(MultiPolygon)` |
| `traffic_signals` | id, junction_name, `location`, owner agency (seeded from OSM `highway=traffic_signals` + agency data) |
| `votes` | user_id, incident_id, kind (`still_there`, `fixed`, `not_real`) |

### Hazard categories (v1 list, configurable in DB)

| Category | Subtypes | Default lifetime |
|---|---|---|
| `pothole` | small, large, cluster, road collapse | until resolved |
| `traffic_signal` | all out, stuck red, flashing, wrong phase, damaged pole | until resolved |
| `obstruction` | broken-down vehicle, debris, fallen tree, abandoned vehicle | **auto-expire 6 h** unless re-confirmed |
| `accident` | collision, overturned vehicle | auto-expire 3 h |
| `flooding` | road flooded, washed-out section | auto-expire 24 h |
| `infrastructure` | missing manhole/drain cover, damaged guardrail, missing sign, broken streetlight, collapsed culvert | until resolved |
| `pedestrian` | open drain on walkway, broken footbridge, blocked sidewalk | until resolved |

Transient hazards (broken-down vehicles, accidents) **must expire**. Otherwise the map
fills up with stale warnings and people stop trusting it.

### Incident lifecycle

```
REPORTED → VERIFIED → ASSIGNED → IN_PROGRESS → RESOLVED → CLOSED
     ↘ REJECTED (spam/duplicate/not a hazard)      ↘ REOPENED (citizens say "still there")
```

### Deduplication rule (starting point, tune with data)

Attach a new report to an existing open incident if it has the **same category**, is
**within N metres** (pothole 15 m, traffic signal: same junction, obstruction 50 m,
flooding 150 m), and the incident is still active. Implemented with
`ST_DWithin` on PostGIS GiST indexes, so it is a fast query.

---

## 5. Tech stack

| Layer | Choice | Why |
|---|---|---|
| **Core API** | **Python 3.12 + FastAPI**, SQLAlchemy 2 (async) + Alembic, Pydantic v2 | Team already knows it; same language as ML; async handles I/O-bound load well; auto OpenAPI docs. |
| **Database** | **PostgreSQL 16 + PostGIS** (managed) | Best open-source geospatial DB; we already use it. `ST_DWithin`, clustering, polygons for jurisdictions. |
| **Cache / queue / rate limit** | **Redis 7** | One component for job queue, caching hot map tiles/queries, rate limiting, and pub/sub for live updates. |
| **Background jobs** | **Celery** (or arq) on Redis | Mature retries, scheduling (expiry, digests), separate queues for `ml` vs `default`. |
| **Object storage** | S3-compatible (AWS S3 / Cloudflare R2 / Supabase Storage) | Presigned direct uploads; cheap; CDN-friendly. |
| **ML training** | PyTorch, experiment tracking with **MLflow** (or W&B), data versioning with **DVC** | Reproducible training; compare model versions properly. |
| **ML serving** | Export to **ONNX**, run with **ONNX Runtime** in the worker (CPU first; GPU if needed) | Faster and lighter than raw PyTorch, no heavy training deps in production. |
| **Mobile app** | **React Native (Expo) + TypeScript** | One codebase for Android and iOS; shares language and types with the web dashboard; offline storage; OTA updates. *(Flutter is an equally good choice if the team prefers Dart.)* |
| **Web (public map + agency dashboard)** | **Next.js + TypeScript**, **MapLibre GL** | MapLibre + OpenStreetMap tiles avoids Google Maps per-load costs at national scale. |
| **Auth** | Phone number + **SMS OTP** (local gateway, e.g. Hubtel / Arkesel / mNotify), JWT access + refresh tokens; agency staff get email + password + 2FA | Phone-first suits Ghana; ties accounts to a real SIM, which deters spam. |
| **Push notifications** | Firebase Cloud Messaging (Android + iOS) | Free; standard. |
| **Infra** | Docker everywhere; **Docker Compose** for dev; a managed container platform for prod (AWS ECS/Fargate, Azure Container Apps, or Render/Fly to start). Kubernetes **only** if we outgrow it. | Avoid ops overhead early. |
| **IaC** | Terraform | Reproducible environments (staging = prod). |
| **CI/CD** | GitHub Actions: lint, type-check, tests, build images, deploy to staging on merge, manual promote to prod | |
| **Observability** | OpenTelemetry → Grafana (Prometheus/Loki/Tempo) or a hosted equivalent; **Sentry** for errors (API + mobile) | |
| **Load testing** | **k6** or Locust | Prove the 200/2,000 user target before launch. |

**Hosting region:** prefer the closest regions to Ghana for latency, e.g. AWS
`af-south-1` (Cape Town), Azure South Africa North, or a local Ghanaian data centre
if government partners require data residency. **Confirm residency requirements
with the Data Protection Commission and any government partner early.**

---

## 6. The ML model — doing it properly

The prototype was trained on **569 images** from one Roboflow set. That is the
biggest weakness to fix.

### 6.1 Data

| Source | Notes |
|---|---|
| **RDD2022** (Road Damage Detection, ~47k images from Japan, India, Czech Republic, Norway, USA, China) | Large, labelled; includes potholes (D40) and cracks (D00/D10/D20). Good for pre-training. Check its licence terms before use. |
| Public pothole sets (Roboflow Universe, Kaggle pothole datasets, Pothole-600, etc.) | Combine and **de-duplicate** (many are copies of each other). |
| **Our own Ghana data (most important)** | Models trained abroad struggle with local conditions: laterite/untarred roads, different lighting, dust, rain, local vehicles. Run a **structured collection drive**: dashcam/phone video across regions, urban + rural, dry + rainy season, day + dusk. Extract frames, label them. |
| **Production feedback** | Every moderator-verified report becomes a new labelled example (**active learning**). Prioritise labelling images the model was *unsure* about. |

**Labelling:** CVAT or Label Studio (self-hosted, free). Write a labelling guide
(what counts as a pothole vs. a crack vs. a patch) so labels are consistent, and
double-label 10% to measure agreement.

**Splits:** split **by location/road**, not by random image. Otherwise frames from
the same video end up in both train and test and the scores look better than they are.
Keep a fixed **Ghana-only test set** that is never trained on. That is the number we report.

### 6.2 Model

- **Task:** object detection (+ optionally instance segmentation for area estimate →
  severity). Classes v1: `pothole`, `crack_longitudinal`, `crack_transverse`,
  `crack_alligator`, `patch` (patches help the model avoid confusing repaired spots with potholes).
- **Candidates to benchmark:** YOLO-family (YOLOv8/YOLO11), **RT-DETR**, **RF-DETR**, **D-FINE**.
  Pick by accuracy on *our Ghana test set* vs. CPU latency.
- **⚠️ Licensing:** Ultralytics YOLO is **AGPL-3.0**. For a national/government system
  that is not fully open-sourced, that requires either open-sourcing the whole service
  or buying an Ultralytics enterprise licence. RT-DETR, RF-DETR, and D-FINE have
  Apache-2.0 implementations. **Decide this before we invest in training.**
- **Recipe:** pre-train on RDD2022 + public sets → fine-tune on Ghana data → heavy
  augmentation (motion blur, rain, low light, JPEG compression, phone-camera noise).
- **Severity estimate:** box/mask area relative to image + estimated distance, mapped
  to 1–5; later calibrated against agency field assessments.

### 6.3 Targets & evaluation

| Metric (on Ghana test set) | Target for launch |
|---|---|
| Pothole **recall** @ IoU 0.5 | ≥ 0.85 (missing real potholes is the worse failure) |
| Pothole **precision** @ IoU 0.5 | ≥ 0.80 |
| mAP@0.5:0.95 | track and report; improve each release |
| CPU inference (ONNX, 640px) | < 300 ms per image |

Report metrics **per condition** (paved/unpaved, day/night, wet/dry) so we know where it fails.

### 6.4 MLOps

- Every model has a version, training-data hash (DVC), metrics, and model card in MLflow.
- **Shadow deployment:** a new model runs alongside the current one on live traffic,
  results are compared, then it is promoted.
- Worker records `model_version` with every prediction, so results can be audited and re-run.
- Monitor drift: confidence distribution and moderator-override rate per week.

### 6.5 Optional (phase 3): on-device model

A small TFLite/CoreML model in the app gives instant *"we see a pothole"* feedback and
could support **passive dashcam mode** (phone on the dashboard, auto-detect while
driving). The server model remains the source of truth.

---

## 7. Capacity plan — 200 concurrent users (and 10×)

**Assumptions (pessimistic):** each active user makes 1 API call every 5 s while
browsing the map; 10% of active users submit a report per minute at peak.

| | 200 users | 2,000 users |
|---|---|---|
| API requests/s | ~40 | ~400 |
| Reports/min | ~20 | ~200 |
| Photo uploads | go **straight to object storage**, not through API | same |
| ML jobs/s | ~0.3 | ~3.3 |

**Sizing that covers 2,000 users:**

| Component | Size |
|---|---|
| Core API | 3 replicas × (2 vCPU, 2 GB), Uvicorn/Gunicorn with 4 workers each. Autoscale on CPU. |
| ML worker | 2 replicas × (4 vCPU, 8 GB) on CPU ONNX at ~300 ms/image ≈ 25 img/s capacity. Add a GPU node only if needed. |
| PostgreSQL | Managed, 4 vCPU / 16 GB, PgBouncer connection pooling, daily backups + point-in-time recovery, 1 read replica later. |
| Redis | Managed, 1–2 GB. |

**What keeps it fast:**
- Images never pass through the API (presigned uploads).
- ML is async through a queue, so bursts are absorbed and nothing times out.
- Map queries use a **bounding-box + zoom** API with server-side clustering, cached in
  Redis for a few seconds; vector tiles later if needed.
- PostGIS GiST indexes on all geography columns; connection pooling.
- CDN in front of public map data and thumbnails.
- API is **stateless**, so we scale by adding replicas.

**Proof:** a k6 load test simulating 2,000 virtual users (browse map + submit reports)
must pass p95 targets on staging **before launch**.

---

## 8. Trust, safety, and abuse prevention

A national platform *will* get spam, pranks, and duplicate reports. Defences:

1. **Phone-verified accounts** (OTP) and per-user + per-IP **rate limits** (e.g. max 10 reports/hour).
2. **Live-camera-only capture** for photo reports; check EXIF/time/GPS consistency.
3. **Location sanity:** within Ghana; GPS accuracy ≤ 50 m (or ask user to confirm pin);
   reporter's device location must be near the hazard at capture time.
4. **ML plausibility gate:** pothole reports with no detected pothole go to the moderation
   queue instead of the public map.
5. **Image moderation:** reject NSFW/irrelevant images automatically.
6. **Privacy blurring:** faces and number plates blurred before any image is public (ML worker).
7. **Trust score:** users whose reports are verified gain trust (auto-publish); repeated
   rejects lower it (more moderation).
8. **Community confirmation:** "Still there" / "Fixed" / "Not real" votes from nearby users.
9. **Audit log** for every status change by agency staff/moderators.

---

## 9. Security baseline

- TLS everywhere; HSTS; WAF/CDN in front (Cloudflare or cloud equivalent).
- JWT (short-lived access, rotating refresh); RBAC by role + agency + jurisdiction.
- Agency/admin accounts: 2FA mandatory.
- Secrets in a secrets manager, never in the repo (the prototype once tracked `.env`).
- Presigned URLs: short expiry, content-type + size limits, scanned on arrival.
- OWASP ASVS L2 as the checklist; dependency scanning (Dependabot) and SAST in CI.
- Personal data minimised: public views never show reporter identity or phone.
- Backups encrypted; restore tested quarterly.

---

## 10. API surface (v1 sketch)

```
POST   /v1/auth/otp/request          {phone}
POST   /v1/auth/otp/verify           {phone, code} → tokens
POST   /v1/auth/refresh

GET    /v1/categories                hazard categories + subtypes (drives app UI)
POST   /v1/uploads                   → presigned URL + media key
POST   /v1/reports                   create report (202 Accepted)
GET    /v1/reports/me                my reports + status

GET    /v1/incidents?bbox=&zoom=&category=&status=   map query (clustered)
GET    /v1/incidents/{id}
POST   /v1/incidents/{id}/votes      still_there | fixed | not_real
GET    /v1/traffic-signals?bbox=     known signal locations for the picker

GET    /v1/alerts/nearby?lat=&lng=&radius=           severe hazards near me
WS     /v1/live?bbox=                live incident updates (phase 2)

# Agency / moderator (RBAC)
GET    /v1/agency/incidents?status=&assigned_to=
PATCH  /v1/agency/incidents/{id}     status, assignee, note
GET    /v1/agency/stats              counts, time-to-resolve, hotspots
GET    /v1/moderation/queue
POST   /v1/moderation/{report_id}    approve | reject | merge
```

---

## 11. Repository layout (new monorepo)

```
road-hazard-platform/
├── apps/
│   ├── api/                 FastAPI modular monolith
│   │   └── src/rh/
│   │       ├── modules/{auth,reports,incidents,media,geo,agencies,moderation,notifications}/
│   │       │       each: api.py, service.py, models.py, schemas.py, events.py
│   │       ├── core/        config, db, security, events bus
│   │       └── workers/     Celery tasks (dedup, expiry, notifications)
│   ├── ml-worker/           inference worker (ONNX Runtime, blurring)
│   ├── mobile/              React Native (Expo)
│   └── web/                 Next.js public map + agency dashboard
├── ml/
│   ├── data/                DVC-tracked dataset definitions (not raw images)
│   ├── training/            training + evaluation scripts, configs
│   ├── export/              ONNX export + benchmark
│   └── model-cards/
├── packages/
│   └── api-client/          TypeScript client generated from OpenAPI (shared by mobile + web)
├── infra/
│   ├── docker/              Dockerfiles, docker-compose.yml for local dev
│   └── terraform/
├── load-tests/              k6 scripts
├── docs/                    architecture, ADRs, runbooks
└── .github/workflows/
```

---

## 12. Roadmap

> **Update (Nov 2026):** the funded plan is now **6 months on GHS 60,000** (see
> `docs/v2/planning/`). It covers the MVP, model v1 and a pilot with the University of
> Ghana community. The phases below are the long-term roadmap; the planning stage
> sets the exact 6-month plan. With GHS 16,000 for cloud and AI over 6 months, §7's
> 2,000-user sizing is a growth target. The pilot runs on a smaller setup that still
> passes the 200-user load test.

| Phase | Duration (estimate) | Deliverables |
|---|---|---|
| **0. Foundations** | 2–3 wks | Finalise this doc + ADRs; licence decision for ML; monorepo, CI, Docker Compose dev env; DB schema + migrations; auth (OTP). Start **Ghana data collection** in parallel. |
| **1. MVP core** | 6–8 wks | Report flow (all 3 categories) with presigned uploads; incidents + dedup; public map; ML worker with an interim model trained on public data; basic moderation; Android app beta. |
| **2. Model v1 + agencies** | 6–8 wks | Model trained on public + Ghana data meeting §6.3 targets; agency dashboard with jurisdictions + routing; notifications; face/plate blurring; k6 load test passing; security review; pilot in **one metro** (e.g. Accra or Kumasi) with one partner agency. |
| **3. National rollout** | ongoing | iOS app; nearby alerts + live updates; USSD/WhatsApp reporting for feature phones; more regions/agencies; active-learning retraining every release; public open-data API/analytics. |

---

## 13. Open questions for the team

1. **Partners:** Which agencies will we pilot with (Ghana Highway Authority, Department
   of Urban Roads, Department of Feeder Roads, an MMDA, Police MTTD, NADMO)? Their
   buy-in decides whether reports actually get fixed, and it matters more than the tech.
2. **ML licence:** open-source the whole platform (AGPL is fine) or keep it closed
   (use an Apache-2.0 model like RT-DETR/RF-DETR, or buy an Ultralytics licence)?
3. **Mobile framework:** React Native (recommended, shares TypeScript with web) or Flutter?
4. **Hosting & data residency:** any government requirement to host in Ghana?
5. **Budget:** cloud budget per month determines CPU-only vs. GPU inference and managed vs. self-hosted services.
6. **Anonymous reporting:** allow it (more reports, more spam) or require phone verification (recommended)?
7. **Addresses:** integrate GhanaPostGPS digital addresses in reports (needs API access)?

---

*Next step after review: record each decision as an ADR in `docs/v2/adr/` and start
Phase 0.*



# NEVARA
# ROADWATCH — SPRINT 1 EXECUTION PLAN

**Sprint:** Development Sprint 1  
**Duration:** 1 Week  
**Sprint Focus:** Backend Foundation, Project Setup & Initial Integration  
**Primary Objective:** Establish the technical foundation of RoadWatch and begin the actual development of the system.

---

# 1. SPRINT OBJECTIVE

The first development week is dedicated to laying the foundation for the complete RoadWatch platform.

Rather than immediately attempting to build several user-facing features, the team will establish the backend structure, database, development environments, authentication foundation, frontend project and AI development environment.

The backend is the primary focus of this sprint because all major components of RoadWatch will depend on it.

By the end of the week, the team should have a functioning development environment, a structured backend, an initial database, a working connection between frontend and backend, a defined API contract and an established AI development environment.

The goal is not merely to set up folders or install frameworks.

**The goal is to have the foundation running and to begin implementing the actual system.**

---

# 2. SPRINT 1 PRIORITIES

The priorities for this week are:

### Priority 1 — Backend Foundation
Establish the backend application, database, architecture, core entities and initial APIs.

### Priority 2 — Development Infrastructure
Set up repositories, environments, project structure, collaboration workflow and configuration.

### Priority 3 — Frontend Foundation
Set up the frontend application, routing, shared components and initial screens.

### Priority 4 — AI Foundation
Establish the AI development environment, dataset pipeline and technical implementation plan.

### Priority 5 — Integration
Ensure the frontend, backend and AI workstreams are aligned and can eventually communicate with each other.

---

# 3. TEAM TASK BREAKDOWN

## TEAM MEMBER 1 — BACKEND & SYSTEM ARCHITECTURE

### Main Responsibility This Week

Establish the backend foundation that the rest of the system will depend on.

This member should be given priority to complete the backend infrastructure and core system setup.

## TASK 1 — BACKEND PROJECT SETUP

- Create the backend project.
- Establish the folder structure.
- Configure the development environment.
- Install dependencies.
- Configure environment variables.
- Establish configuration management.
- Set up development and testing environments.
- Establish API versioning.
- Configure logging.
- Configure error handling.
- Create the initial health-check endpoint.

### Deliverable

A backend application that runs locally and has a structured, maintainable architecture.

---

## TASK 2 — DATABASE SETUP

Set up the database and establish the initial data model.

### Initial Entities to Create

#### User
Stores user information and authentication-related data.

#### Role
Defines the user's role within the system.

#### Agency
Stores authority or organisation information.

#### Team
Stores teams operating within agencies.

#### Agency Membership
Connects users to agencies and teams.

#### Report
Stores road infrastructure reports.

#### Report Category
Stores the categories of issues that can be reported.

#### Report Media
Stores information about images and other evidence associated with reports.

#### Status History
Stores report status changes.

#### Audit Log
Records important system actions.

### Tasks

- Create database.
- Establish database connection.
- Define entities.
- Define relationships.
- Establish primary keys.
- Establish foreign keys.
- Define constraints.
- Create migrations.
- Create initial seed data.
- Test database operations.

### Deliverable

Initial database schema, migrations and working database connection.

---

## TASK 3 — AUTHENTICATION FOUNDATION

Establish the authentication architecture.

### Tasks

- Define user authentication approach.
- Implement initial user model.
- Implement password security.
- Implement login functionality.
- Implement authentication tokens or sessions.
- Establish authentication middleware.
- Implement protected endpoints.
- Begin role-based access control.
- Establish permission structure.

### Initial Roles

- Citizen.
- Authority officer.
- Supervisor.
- Administrator.

More detailed roles can be added as the operational workflow develops.

### Deliverable

The system can authenticate users and protect backend endpoints.

---

## TASK 4 — API FOUNDATION

Establish the initial API structure.

### Tasks

- Define endpoint naming conventions.
- Establish request structures.
- Establish response structures.
- Establish error response format.
- Implement API documentation.
- Implement health endpoint.
- Implement initial user endpoints.
- Implement initial report endpoints.
- Establish validation standards.

### Deliverable

Initial documented API structure that frontend developers can begin integrating with.

---

## TASK 5 — REPORT DATA STRUCTURE

Prepare the backend for report creation.

The report model should accommodate:

- Report ID.
- Report reference.
- Reporter.
- Category.
- Description.
- Latitude.
- Longitude.
- Location details.
- Status.
- Submission date.
- Updated date.
- Media.
- Assigned agency.
- Assigned team.
- Assigned officer.
- Priority.

Not all fields need to be populated during initial submission, but the model should support the broader report lifecycle.

### Deliverable

Report model and initial report-related database structure.

---

## TASK 6 — INITIAL REPORT API

Begin implementation of the report creation endpoint.

The initial endpoint should be capable of accepting the basic report information.

At minimum, begin supporting:

- Category.
- Description.
- Location.
- Reporter.
- Report creation.
- Report reference.
- Initial status.
- Timestamp.

Image uploads may be developed as part of the next implementation step, but the backend should establish the media handling architecture this week.

### Deliverable

A basic report can be created through the backend and stored in the database.

---

# TEAM MEMBER 1 — END-OF-WEEK TARGET

By the end of the week:

- Backend application is running.
- Database is connected.
- Initial schema is established.
- Migrations work.
- Authentication foundation exists.
- Protected endpoints work.
- API documentation exists.
- Report model exists.
- Basic report creation endpoint exists.
- Backend is available for frontend integration.

---

# TEAM MEMBER 2 — FRONTEND DEVELOPMENT

## Main Responsibility This Week

Establish the frontend development environment and prepare the citizen and authority interfaces to connect to the backend.

The frontend should not spend the entire week designing screens because UI/UX is already completed.

The objective is to translate the approved designs into the actual application structure.

---

## TASK 1 — FRONTEND PROJECT SETUP

- Create the frontend application.
- Configure the selected framework.
- Establish project structure.
- Install required dependencies.
- Configure environment variables.
- Establish routing.
- Establish shared layout.
- Configure API communication.
- Establish development standards.

### Deliverable

A functioning frontend development environment.

---

## TASK 2 — IMPLEMENT THE DESIGN SYSTEM

Translate the completed UI/UX design into reusable frontend components.

Implement:

- Colours.
- Typography.
- Buttons.
- Inputs.
- Form fields.
- Cards.
- Navigation.
- Modals.
- Layouts.
- Status indicators.
- Loading components.
- Error components.
- Reusable interface elements.

### Deliverable

A reusable component system based on the approved UI/UX.

---

## TASK 3 — APPLICATION STRUCTURE

Establish the frontend structure for the different user groups.

### Citizen Application

Prepare:

- Home.
- Report issue.
- Report history.
- Report details.
- Tracking.
- Notifications.
- Profile.

### Authority Application

Prepare:

- Login.
- Dashboard.
- Report inbox.
- Report details.
- Map.
- Assignments.
- Inspections.
- Maintenance.

### Administration

Prepare the initial structure for:

- User management.
- Agency management.
- Team management.
- System settings.

Not every screen needs to be fully functional this week. The structure should be established so development can proceed efficiently.

---

## TASK 4 — ROUTING & NAVIGATION

- Establish frontend routing.
- Create navigation.
- Establish citizen navigation.
- Establish authority navigation.
- Establish protected route structure.
- Establish role-based navigation.
- Prepare login/logout flow.
- Implement basic route handling.

### Deliverable

Users can navigate the initial application structure.

---

## TASK 5 — API INTEGRATION FOUNDATION

- Establish API client.
- Configure backend URL.
- Establish request handling.
- Establish response handling.
- Handle API errors.
- Handle loading states.
- Handle authentication headers/tokens.
- Test connection to backend health endpoint.

### Deliverable

Frontend can communicate with backend.

---

## TASK 6 — INITIAL REPORT SUBMISSION INTERFACE

Begin implementing the citizen reporting interface.

Implement:

- Report category selection.
- Description field.
- Form structure.
- Input validation.
- Submission button.
- Loading state.
- Error state.
- Success state.

The frontend should work against the agreed API contract, even if some backend functionality is still being completed.

### Deliverable

Initial report submission interface ready for integration.

---

# TEAM MEMBER 2 — END-OF-WEEK TARGET

By the end of the week:

- Frontend application runs.
- Project structure is established.
- Routing works.
- Design system is implemented.
- Citizen application shell exists.
- Authority dashboard shell exists.
- API client exists.
- Frontend connects to backend.
- Initial report form is implemented.
- UI is prepared for backend integration.

---

# TEAM MEMBER 3 — AI/ML DEVELOPMENT & TECHNICAL INTEGRATION

## Main Responsibility This Week

Establish the AI foundation for RoadWatch and begin the actual AI technical work.

AI development should not be limited to researching possible models. The member should prepare the data pipeline and development environment and begin experiments where possible.

---

## TASK 1 — AI PROJECT SETUP

- Establish AI project structure.
- Configure Python environment.
- Install necessary dependencies.
- Establish notebook or experiment structure.
- Organise dataset storage.
- Organise model storage.
- Establish documentation.
- Establish experiment tracking.

### Deliverable

AI development environment ready.

---

## TASK 2 — DATASET PREPARATION

Complete the practical dataset preparation work.

- Obtain the selected datasets.
- Review licensing.
- Inspect images.
- Inspect annotations.
- Identify image formats.
- Identify annotation formats.
- Analyse classes.
- Analyse class imbalance.
- Identify corrupted files.
- Identify duplicates.
- Prepare preprocessing.
- Establish training/validation/test structure.

### Deliverable

Dataset prepared and documented for model development.

---

## TASK 3 — BASELINE AI IMPLEMENTATION

Begin the first baseline experiment based on the agreed AI task.

### Tasks

- Select initial model.
- Establish training configuration.
- Prepare data loader.
- Implement preprocessing.
- Run baseline experiment.
- Record metrics.
- Save model.
- Record results.
- Identify weaknesses.

If the dataset and environment are ready, training should begin this week.

### Deliverable

Initial baseline model or completed baseline training pipeline.

---

## TASK 4 — AI INPUT/OUTPUT CONTRACT

Define how AI will communicate with the backend.

Establish:

### AI Input

- Image.
- Report reference or identifier.
- Processing task.
- Optional relevant metadata.

### AI Output

- Processing status.
- Predicted category.
- Confidence.
- Detection results where applicable.
- Model version.
- Processing time.
- Error information.
- Uncertainty/abstention indicator.

The AI developer and backend developer must agree on this contract.

### Deliverable

Documented AI/backend integration contract.

---

## TASK 5 — AI SERVICE STRUCTURE

Begin preparing the AI inference service.

Tasks:

- Establish inference module.
- Establish model loading.
- Establish preprocessing.
- Establish prediction structure.
- Establish error handling.
- Prepare service/API structure.
- Establish model version management.

The actual production integration can be completed in a later sprint.

### Deliverable

Initial AI inference structure.

---

## TASK 6 — TECHNICAL RESEARCH & DOCUMENTATION

Document:

- Dataset sources.
- Dataset licences.
- Dataset limitations.
- Model choice.
- Model architecture.
- Metrics.
- Experiment results.
- Known limitations.
- AI integration requirements.

### Deliverable

AI technical progress report.

---

# TEAM MEMBER 3 — END-OF-WEEK TARGET

By the end of the week:

- AI environment is running.
- Dataset is available and inspected.
- Data preparation structure exists.
- Baseline model/pipeline is initiated.
- Initial experiment is documented.
- AI input/output contract is agreed.
- Inference service structure is established.
- AI progress is documented.

---

# 4. SHARED TEAM TASKS

Certain tasks must be completed together because they affect all three workstreams.

## TASK 1 — CONFIRM TECHNICAL CONTRACTS

Backend and frontend must agree on:

- Report request structure.
- Report response structure.
- Report identifiers.
- Statuses.
- Error handling.
- API endpoints.

Backend and AI must agree on:

- AI input.
- AI output.
- Processing status.
- Error handling.
- Model version.
- Prediction storage.

## TASK 2 — GITHUB WORKFLOW

All team members must:

- Clone and run the project.
- Understand the repository structure.
- Use branches.
- Commit changes.
- Create pull requests or agreed review mechanisms.
- Avoid directly overwriting each other's work.
- Keep code organised.
- Document important changes.

## TASK 3 — DAILY CHECK-IN

A brief daily check-in should cover:

1. What did I complete?
2. What am I working on today?
3. What is blocking me?
4. Does another team member need my output?

## TASK 4 — INTEGRATION

The team should not wait until Friday to integrate.

Integration should begin as soon as the first components are available.

---

# 5. DAY-BY-DAY EXECUTION PLAN

## DAY 1 — PROJECT SETUP & ALIGNMENT

### Backend

- Establish backend repository.
- Set up framework.
- Establish project structure.
- Configure environment.
- Set up database.
- Establish initial architecture.

### Frontend

- Set up frontend repository.
- Configure framework.
- Establish project structure.
- Configure routing.
- Implement application shell.

### AI

- Set up AI repository/environment.
- Establish project structure.
- Confirm dataset access.
- Begin dataset inspection.

### Shared

- Confirm GitHub workflow.
- Confirm task owners.
- Confirm API contract direction.
- Confirm development standards.

### End-of-Day Deliverable

All development environments established and running.

---

## DAY 2 — DATABASE & APPLICATION STRUCTURE

### Backend

- Create initial database models.
- Define relationships.
- Create migrations.
- Establish authentication architecture.
- Begin role structure.

### Frontend

- Implement design system.
- Establish navigation.
- Implement citizen shell.
- Implement authority shell.

### AI

- Inspect dataset.
- Review annotations.
- Analyse classes.
- Prepare data pipeline.

### End-of-Day Deliverable

Initial database structure and application interfaces established.

---

## DAY 3 — CORE IMPLEMENTATION

### Backend

- Implement authentication foundation.
- Implement health endpoint.
- Implement initial API structure.
- Implement report model.
- Begin report creation endpoint.

### Frontend

- Implement initial report form.
- Implement input validation.
- Implement loading/error/success states.
- Establish API client.

### AI

- Prepare dataset.
- Establish preprocessing.
- Begin baseline pipeline.

### End-of-Day Deliverable

Frontend and backend can begin communicating, and the first report creation functionality is being implemented.

---

## DAY 4 — INTEGRATION

### Backend

- Complete basic report endpoint.
- Test database persistence.
- Implement initial report reference.
- Implement initial validation.

### Frontend

- Connect report form to backend.
- Submit report data.
- Handle backend responses.
- Display success/error states.

### AI

- Begin baseline experiment.
- Document results.
- Establish inference contract.

### End-of-Day Deliverable

Frontend can submit a report to the backend, and the report can be stored.

---

## DAY 5 — TESTING, REVIEW & SPRINT COMPLETION

### Backend

- Test endpoints.
- Test database.
- Review code.
- Fix issues.
- Document APIs.

### Frontend

- Test submission flow.
- Test validation.
- Test error handling.
- Fix integration issues.

### AI

- Review dataset preparation.
- Review baseline progress.
- Document findings.
- Identify next AI tasks.

### Shared

- Demonstrate work.
- Review deliverables.
- Identify blockers.
- Record incomplete tasks.
- Plan the following sprint.

### End-of-Week Deliverable

A working technical foundation and an initial integrated report submission flow.

---

# 6. SPRINT 1 TASK BOARD

## BACKEND

- [ ] Create backend application.
- [ ] Configure development environment.
- [ ] Establish project structure.
- [ ] Connect database.
- [ ] Create initial schema.
- [ ] Create migrations.
- [ ] Implement authentication foundation.
- [ ] Implement roles.
- [ ] Implement health endpoint.
- [ ] Establish API documentation.
- [ ] Create report model.
- [ ] Create report endpoint.
- [ ] Generate report reference.
- [ ] Validate requests.
- [ ] Test database persistence.

## FRONTEND

- [ ] Create frontend application.
- [ ] Configure development environment.
- [ ] Establish project structure.
- [ ] Configure routing.
- [ ] Implement design system.
- [ ] Create citizen application shell.
- [ ] Create authority application shell.
- [ ] Establish API client.
- [ ] Connect to backend.
- [ ] Implement report form.
- [ ] Implement validation.
- [ ] Implement submission states.
- [ ] Test integration.

## AI/ML

- [ ] Establish AI environment.
- [ ] Establish project structure.
- [ ] Obtain dataset.
- [ ] Verify licensing.
- [ ] Inspect images.
- [ ] Inspect annotations.
- [ ] Analyse class distribution.
- [ ] Prepare data.
- [ ] Establish training pipeline.
- [ ] Begin baseline experiment.
- [ ] Document results.
- [ ] Define AI/backend contract.
- [ ] Establish inference structure.

## SHARED

- [ ] Confirm GitHub workflow.
- [ ] Confirm API contracts.
- [ ] Agree on integration approach.
- [ ] Review daily progress.
- [ ] Integrate frontend/backend.
- [ ] Conduct sprint demonstration.
- [ ] Review blockers.
- [ ] Prepare Sprint 2 backlog.

---

# 7. WHAT MUST BE WORKING BY THE END OF THIS WEEK?

The team should aim to achieve the following demonstration:

### Demonstration 1 — System Foundation

Show the frontend, backend and database running.

### Demonstration 2 — Backend

Show the backend health endpoint and initial API documentation.

### Demonstration 3 — Database

Show that the initial database structure exists and migrations work.

### Demonstration 4 — Report Submission

Submit basic report information through the frontend and demonstrate that it reaches the backend and is saved in the database.

### Demonstration 5 — AI

Show the AI environment, dataset preparation and baseline progress.

---

# 8. SPRINT 1 SUCCESS CRITERIA

Sprint 1 will be considered successful if:

- The development environment is established.
- All team members can run the project.
- The backend is structured and running.
- The database is connected.
- Initial database models are created.
- Authentication foundation is established.
- API contracts are documented.
- The frontend is structured and running.
- The frontend can communicate with the backend.
- The report creation functionality has begun and preferably works end-to-end at a basic level.
- The AI development environment is ready.
- Dataset preparation has begun.
- Baseline AI development has begun.
- Team responsibilities are clear.
- Work is committed to the shared repository.

---

# 9. SPRINT 2 — WHAT FOLLOWS

After Sprint 1, the next sprint should focus on completing the citizen report submission functionality.

The likely priorities will be:

### Backend

- Complete report creation.
- Complete image upload.
- Secure media storage.
- GPS/location handling.
- Validation.
- Duplicate submission protection.
- Report retrieval.

### Frontend

- Complete report submission.
- Integrate image upload.
- Implement GPS.
- Implement manual map pin.
- Improve validation.
- Implement confirmation.
- Display report reference.

### AI

- Continue baseline model training.
- Complete initial evaluation.
- Improve preprocessing.
- Begin inference testing.
- Document model limitations.

### Integration

Complete the end-to-end reporting journey.

---

# FINAL NOTE TO THE TEAM

This first sprint is about laying a strong foundation.

We should not rush to develop multiple disconnected features. The backend, database, authentication, API contracts and frontend integration are the foundation of everything that follows.

At the same time, AI development should begin immediately so that it progresses in parallel with the core system instead of being postponed until the platform is nearly complete.

By the end of this week, we should have actual working code, a functioning development environment, a connected frontend and backend, an initial database and visible progress on the AI component.

**The goal is to move from planning to actual implementation and establish a development rhythm that will carry us through the remaining phases.**

*Nevara — RoadWatch Sprint 1*

