# Functional requirements register

Batch 02A records the approved module-level baseline for Roadwatch Ghana, a Neuvora product. Its source is the *Roadwatch Ghana Frontend Master Specification & Implementation Blueprint*, v1.0, dated 14 December 2026, as supplied in the Batch 02A brief. The [requirements index](README.md) tracks document status and open alignment decisions.

The baseline allocates **380 requirement identifiers** across eight citizen modules, twelve authority modules and one shared range. Each range is inclusive. Batch 02 drafting is complete for all allocated IDs. Detailed wording and acceptance criteria remain pending product-owner approval and final reconciliation. The scope in each module row is approved at module level. All listed capabilities are planned.

| Area | Allocated and drafted | Detailed draft |
| --- | ---: | --- |
| Citizen, including the public website | 127 | [Citizen functional requirements](citizen-functional-requirements.md) |
| Authority | 223 | [Authority functional requirements](authority-functional-requirements.md) |
| Shared | 30 | [Shared functional requirements](shared-functional-requirements.md) |
| **Total** | **380** | |

## Citizen modules

The public website is informational only and may show approved aggregate impact statistics. Maps, individual incident records and operational maintenance information require authentication and appropriate access. The citizen application is one of the two authenticated experiences. The approved guest access boundary and the outstanding draft-plan discrepancy are recorded in [open product alignment](README.md#open-product-alignment).

| Reserved identifiers | Count | Module | Approved scope | Related documentation |
| --- | ---: | --- | --- | --- |
| `C01.01`–`C01.12` | 12 | Public website | Information, approved aggregate impact statistics, partnerships, help, contact and legal information. Maps and individual incident records require authentication. | [Access boundaries](../../PRODUCT.md#experiences-and-access) |
| `C02.01`–`C02.12` | 12 | Authentication | Email registration, verification, login, Google sign-in, recovery, sessions, profile, security, deletion, export and return-to-action. Phone OTP is deferred. | [Access boundaries](../../PRODUCT.md#experiences-and-access) |
| `C03.01`–`C03.10` | 10 | Citizen workspace | Overview, reporting, nearby updates, activity, contributions, saved locations, drafts and alerts. | [Product scope](../../PRODUCT.md#planned-capabilities) |
| `C04.01`–`C04.30` | 30 | Reporting | Taxonomy, location, evidence, compression, privacy, voice, dynamic forms, AI assessment, duplicates, emergency guidance, drafts, offline queues, review and recovery. | [Reporting taxonomy](reporting-taxonomy.md), [incident lifecycle](../workflows/incident-lifecycle.md) |
| `C05.01`–`C05.18` | 18 | Exploration | Authenticated map and list, search, filters, clusters, incident details, heatmaps, layers, road conditions, maintenance information, sharing and accessible low-bandwidth alternatives. | [Access boundaries](../../PRODUCT.md#experiences-and-access) |
| `C06.01`–`C06.18` | 18 | Report management | Register, filters, timeline, evidence, withdrawal, drafts, confirmations, repair feedback, reassessment, appeals and following. | [Incident lifecycle](../workflows/incident-lifecycle.md) |
| `C07.01`–`C07.12` | 12 | Engagement | Notifications, preferences, alerts, sharing, contribution recognition and announcements. | [Product scope](../../PRODUCT.md#planned-capabilities) |
| `C08.01`–`C08.15` | 15 | Settings | Profile, privacy, location, language, appearance, accessibility, data saving, offline queue, support and data requests. | [Reporting fields and recovery](reporting-taxonomy.md#reporting-fields-and-recovery), [architecture](../architecture/overview.md#approved-direction) |

## Authority modules

The authority application is the second authenticated experience. Operations, moderation, administration and oversight belong within it, with access controlled by role and organization. Provide contextual analytics in relevant operational modules and support them with a dedicated intelligence centre in `A08`.

| Reserved identifiers | Count | Module | Approved scope | Related documentation |
| --- | ---: | --- | --- | --- |
| `A01.01`–`A01.12` | 12 | Authentication | Invitation, required MFA, organization association, recovery, sessions, permissions and suspension. | [Access boundaries](../../PRODUCT.md#experiences-and-access), [architecture](../architecture/overview.md#approved-direction) |
| `A02.01`–`A02.15` | 15 | Executive dashboard | Scoped KPIs, trends, backlog, geography, performance, actions, filters and export. | [Product scope](../../PRODUCT.md#planned-capabilities), [architecture](../architecture/overview.md#approved-direction) |
| `A03.01`–`A03.25` | 25 | Incidents | Register, evidence, assessment, priority, assignment, transfer, notes, escalation, merge, expiry, history and export. | [Incident lifecycle](../workflows/incident-lifecycle.md) |
| `A04.01`–`A04.16` | 16 | Geospatial | Boundaries, road network, assets, layers, hotspots, condition, history, measurement and drilldown. | [Product scope](../../PRODUCT.md#planned-capabilities), [architecture](../architecture/overview.md#approved-direction) |
| `A05.01`–`A05.24` | 24 | Maintenance | Work orders, calendar, preventive, corrective and emergency maintenance, inspections, teams, costs, evidence and approval. | [Incident lifecycle](../workflows/incident-lifecycle.md) |
| `A06.01`–`A06.15` | 15 | Assets | Register, ownership, road sections, condition, history, recurrence, documentation and lifecycle. | [Product scope](../../PRODUCT.md#planned-capabilities), [reporting taxonomy](reporting-taxonomy.md) |
| `A07.01`–`A07.14` | 14 | Resources | Personnel, teams, contractors, equipment, materials, allocations, costs and workload. | [Product scope](../../PRODUCT.md#planned-capabilities) |
| `A08.01`–`A08.30` | 30 | Intelligence | Geographic, incident, maintenance, financial, citizen, predictive and prescriptive analytics, reporting and data quality. | [Product scope](../../PRODUCT.md#planned-capabilities), [architecture](../architecture/overview.md#approved-direction) |
| `A09.01`–`A09.20` | 20 | Moderation | Queues, AI assessment, evidence, decisions, duplicates, privacy, trust, restrictions, appeals and quality. | [Reporting taxonomy](reporting-taxonomy.md), [incident lifecycle](../workflows/incident-lifecycle.md) |
| `A10.01`–`A10.22` | 22 | Administration | Organizations, jurisdictions, roles, forms, routing, priority, SLA and communications. | [Access boundaries](../../PRODUCT.md#experiences-and-access), [incident lifecycle](../workflows/incident-lifecycle.md) |
| `A11.01`–`A11.16` | 16 | Platform | Health, errors, AI, integrations, data quality, privacy, backups and configuration. | [Architecture](../architecture/overview.md), [implementation progress](../implementation/progress.md) |
| `A12.01`–`A12.14` | 14 | Governance | Audit, escalation, accountability, publication, compliance and export. | [Access boundaries](../../PRODUCT.md#experiences-and-access), [incident lifecycle](../workflows/incident-lifecycle.md) |

## Shared requirements

| Reserved identifiers | Count | Approved scope | Related documentation |
| --- | ---: | --- | --- |
| `S01`–`S30` | 30 | Responsive design, WCAG 2.2 AA target, interface states, validation, offline behavior, performance, localization, keyboard accessibility, privacy, mock services, API contracts, testing, data freshness, concurrency and recovery. | [Shared requirements draft](shared-functional-requirements.md), [architecture](../architecture/overview.md#approved-direction), [reporting fields and recovery](reporting-taxonomy.md#reporting-fields-and-recovery) |

## Implementation boundaries and reconciliation

- Future frontend implementation will use synthetic data and stateful mock services through typed API contracts. Real backend services, AI, authentication and authorization remain integration dependencies. Backend enforcement is required for real access controls and organizational boundaries.
- Native mobile, phone OTP, passive dashcam, background driving alerts and on-device AI remain deferred.
- The Batch 01 reporting, safety, privacy and lifecycle rules still govern related modules. A locally queued report requires service acceptance before the interface shows successful submission. Priority and severity remain separate, and evidence disclosure and repair verification follow the [incident lifecycle](../workflows/incident-lifecycle.md).
- Review the drafted wording and acceptance criteria for each ID with the product owner and reconcile them against the approved baseline. Detailed permissions, integration contracts and the existing [open product alignment items](README.md#open-product-alignment) remain pending.
