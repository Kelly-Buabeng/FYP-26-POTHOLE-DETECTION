# Information architecture

**Batch 05 — Proposed route and interface allocation pending product-owner approval.** Preserve one modular Next.js App Router application for Neuvora's Roadwatch Ghana. Approved experience boundaries come from [PRODUCT.md](../../PRODUCT.md) and [architecture overview](overview.md); only the foundation currently exists. No authoritative detailed route allocation was found beyond the existing root entry. The route proposals below are not implemented.

## Shells and route groups

Retain a single root layout. Proposed groups `(public)`, `(citizen)` and `(authority)` organize source folders only; their names are not URL segments. Examples: `app/(public)/about/page.tsx` → `/about`; `app/(citizen)/citizen/reports/[reportId]/page.tsx` → `/citizen/reports/:reportId`; `app/(authority)/authority/incidents/[incidentId]/page.tsx` → `/authority/incidents/:incidentId`. Avoid duplicate resolved paths across groups. Installed Next.js App Router index and route-group documentation were consulted; no files/routes/components are created here.

The public shell is informational. The citizen shell has **Overview, Explore, Report, My reports, Account**, with globally accessible notifications. Mobile uses those five destinations in accessible bottom navigation; desktop uses an appropriate persistent navigation treatment. The authority shell contains all operational, moderation, administration, oversight and platform modules, with active organization/mandate visible. Do not create separate moderation/admin applications.

## Route hierarchy and module ownership

| Group | Proposed URL hierarchy | Content and access | Interface families |
| --- | --- | --- | --- |
| Public | /, /about, /how-it-works, /impact, /partnerships, /help, /contact, /privacy, /terms, /accessibility | Public information and approved aggregate versions only; no maps, incidents, condition exploration or detailed maintenance | PUB |
| Citizen identity | /auth/sign-in, /auth/register, /auth/verify-email, /auth/recovery, /auth/reset | Email-based onboarding/recovery; Google integration proposed, phone deferred | AUT |
| Authority identity | /authority/auth/sign-in, /authority/auth/invitation, /authority/auth/verify, /authority/auth/mfa, /authority/auth/recovery | Invitation, identity verification and required MFA; no protected data until prerequisites met | AUA |
| Citizen Overview | /citizen | Own summaries, drafts and permitted updates | CIT |
| Citizen Explore | /citizen/explore, /citizen/explore/incidents/[incidentId] | Authenticated map/list, condition and maintenance summaries; no reporter private fields | EXP |
| Citizen Report | /citizen/report | One staged workflow with draft/review/retry states, not a route for each field | RPT |
| Citizen My reports | /citizen/reports, /citizen/reports/[reportId] | Own reports, evidence requests, feedback/appeals and incident relation | MYR |
| Citizen Account | /citizen/account | Profile, preferences, privacy, security and support; sensitive requests require eligible flow | SET |
| Global citizen notifications | /citizen/notifications | Scoped inbox, alerts and authorized deep links | NOT |
| Authority Workspace | /authority | Role-specific overview, own assignments and scoped exceptions | DSH |
| Authority Operations | /authority/incidents, /authority/inspections, /authority/maintenance | Registers and [id] detail descendants; inspection and work orders retain separate identities | INC, INS, MNT |
| Authority Infrastructure and resources | /authority/maps, /authority/assets, /authority/resources, /authority/resources/teams, /authority/resources/contractors | Scoped maps/assets and personnel/team/contractor/equipment/material views; no generic CRUD beyond grants | GEO, AST, RES |
| Authority Intelligence | /authority/intelligence, /authority/reports | Descriptive/diagnostic analysis and explicitly simulated scenarios; separate export grants | ANA, REP |
| Authority Verification | /authority/verification, /authority/verification/[caseId] | Moderation/verification, privacy, duplicates and appeals within authority shell | MOD |
| Authority Management | /authority/management/organizations, /authority/management/users, /authority/management/policies, /authority/management/communications, /authority/management/platform, /authority/management/governance | Delegated institutions/access/configuration; scoped technical and oversight functions | ADM, USR, CFG, COM, PLT, GOV |
| Shared behavior | Inherited containing route | Cross-experience states and controls, no new shell | SHR |

## Navigation and context rules

- Role-aware navigation resolves actual current grants, not seniority or role labels. Hide unavailable module links and confidential counts; direct routes independently enforce the same data/field/action scope. Frontend checks remain simulated safeguards until trusted backend enforcement.
- Organization switching revalidates the destination, isolates old queries/caches/pending responses and preserves permitted drafts with their original context. Never replay a privileged mutation across organizations. Regional/national views need explicit cross-organization mandate; no R15 bypass.
- Global search searches only currently authorized domains/records; group results by entity with safe names and no unauthorized existence leakage. Results do not confer linked-entity access.
- Notifications are globally reachable without forcing navigation away from an unfinished task. Previews contain only allowed fields; opening them rechecks access and destination state. No public protected previews.
- Breadcrumbs describe the current module and record using authorized labels. Headers expose entity identity, current accepted state, scope and freshness; primary contextual actions reflect exact permissions and workflow prerequisites.
- Proposed detail tabs: incident overview/evidence/reports/assessments/work/history; asset overview/condition/inspections/incidents/maintenance; work overview/schedule/resources/evidence/review/history; case report/evidence/AI/associations/decision/appeal/history. Tabs are hidden or restricted by field/action scope; selecting a tab grants no additional data.
- Deep links bind stable entity IDs and approved UI selection, never tokens or private free text. Return-to-destination after sign-in reauthorizes the target and does not replay a mutation. Obsolete/unauthorized links provide safe recovery without disclosing private record existence.
- Use URL query state for shareable, non-sensitive filters such as period/category/status and selected permitted tab; keep unsaved form state local. Scope saved filter preferences to identity and organization. Normalize invalid/stale filters and explain reset; never carry a privileged filter into another organization. Retain query semantics across chart, table, map and export.
- Responsive authority navigation collapses without hiding the active organization or essential task. Mobile uses accessible menu/selection patterns; large tables have readable alternatives and column controls. Citizen bottom navigation preserves labels and accessible names. All menus/dialogs need logical focus entry/return, Escape/cancel where applicable and keyboard/touch operation.

## Shared states and implementation boundary

Apply the [SHR01–SHR30 contract](../requirements/interface-inventory.md#shr--shared-behavior): explicit loading, empty, no-results, failure/retry, stale/partial, offline, restricted, session-expired and conflict states; do not replace missing values with zero or show queues as submitted. Preserve safe input on recoverable errors. Labels, focus, status announcements, reduced motion and non-map/chart data alternatives are required targets, not certified results.

The [479-entry interface inventory](../requirements/interface-inventory.md) classifies P/T/W/D/M/S independently from priority P0–P4. Module routes above are parents; tabs/drawers/modals and states do not each need a new route. Brand direction and design-system implementation remain future work. Real APIs, identity, privacy, authorization, geography, metrics and operational services remain deferred. [Readiness](../implementation/readiness.md) records the next milestone and blockers.
