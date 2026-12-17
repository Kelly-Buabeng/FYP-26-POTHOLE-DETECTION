# Roadwatch Ghana granular permissions and operational restrictions

**Status — Batch 03B drafted; proposed allocations pending detailed product-owner approval.** Neuvora · Roadwatch Ghana · 15 December 2026.

Source: the supplied Batch 03B brief, the provisionally accepted Batch 03A role definitions at commit `0cc90ba`, and the existing 380-entry functional baseline. This document refines proposed access policy; it does not add atomic functional requirements, finalize institutional mandates or claim implemented authorization. The approved planning source is the Frontend Master Specification & Implementation Blueprint v1.0, dated 14 December 2026, as represented by the supplied briefs and repository documentation; the full blueprint is not locally available.

Read with the [product definition](../../PRODUCT.md), [role definitions](roles-and-access-control.md), [functional register](functional-requirements.md), [citizen requirements](citizen-functional-requirements.md), [authority requirements](authority-functional-requirements.md), [shared requirements](shared-functional-requirements.md), [taxonomy](reporting-taxonomy.md), [incident lifecycle](../workflows/incident-lifecycle.md) and [architecture](../architecture/overview.md).

## Interpretation and default deny

The catalogue contains **115 proposed permissions across 11 domains**. Stable identifiers use `resource.action`, with lowercase snake_case resources where needed. Preserve identifiers when display wording changes; record approved replacements and migration decisions rather than silently reusing an identifier.

A role is a template, not an actor's effective grant. Actual service-confirmed grants bind an identity to a permission, scope and conditions. Every table allocation is proposed:

| Value | Meaning |
| --- | --- |
| A | Proposed default grant, subject to every applicable scope, field and action condition. |
| C | Conditional permission requiring an explicit grant or additional authorization; template membership alone is insufficient. |
| D | Denied by default. In each matrix, **all roles not listed under A or C are D**, including roles omitted from a domain entirely. |

Each domain matrix lists the role IDs allocated A or C; “Remaining roles” means the exact complement within R01–R15. A dash means no roles. There is no grant through seniority, a job title, organization membership alone or a wide geographic boundary. A denied allocation cannot be turned into a grant by an unrelated role or exception token. Any later template change requires policy approval.

| Role | Template |
| --- | --- |
| R01 | Public visitor |
| R02 | Registered citizen |
| R03 | Authority officer |
| R04 | Infrastructure inspector |
| R05 | Maintenance officer |
| R06 | Maintenance contractor |
| R07 | Maintenance supervisor |
| R08 | Authority administrator |
| R09 | Moderator |
| R10 | Moderation supervisor |
| R11 | Regional oversight officer |
| R12 | National oversight officer |
| R13 | Analyst / auditor |
| R14 | Platform administrator |
| R15 | Super administrator |

Authority membership does not automatically create a citizen account grant. A person who also has an R02 assignment uses that assignment and its personal context for citizen actions. Public information remains available independently of a protected session.

## Reusable context conditions

These are proposed contract conditions, not an authorization engine or final evaluation algorithm. **Default deny whenever a required condition or scope is absent, unresolved, revoked, suspended or expired.** Global conditions below apply to every protected permission even when not repeated in a catalogue row. Row conditions are additional constraints.

| Condition | Proposed requirement |
| --- | --- |
| AUTH (global) | Authenticated identity, active account and valid session for every non-public action. Authority access additionally requires completed invitation/identity prerequisites and required MFA. Onboarding and safe recovery expose no protected application data. |
| ORG (global for authority) | Active membership or expressly approved cross-organization mandate in the selected context. Platform and oversight assignments still require an authorized institutional context; national scope is not automatic membership everywhere. |
| FIELDS (global) | Only service-authorized fields and derivatives for the purpose and surface. Apply the field classifications below to records, maps, charts, counts, search, notifications, previews, exports and cached data. |
| REVOCATION (global) | Revalidate affected grants and context when changes are detected and before protected retries. Remove affected views and invalidate or isolate stale responses. A cached grant, offline action or open tab cannot preserve withdrawn access. |
| PUB | Only published content and expressly approved aggregate versions. No map, individual infrastructure record or operational detail for R01. |
| OWN | Service-confirmed ownership of the account, report, draft, request or preference. Related incident access is separately citizen-visible. Owning a report grants no other reporter's identity or evidence rights. |
| ASSIGN | Explicit individual/team record assignment or authorized review-queue assignment. Assignment must still fit the grant's organization, jurisdiction and responsibility. |
| RESP | Authorized jurisdiction and organization/asset responsibility, plus assignment or explicit record-level scope appropriate to the action. Geographic proximity and overlapping boundaries do not establish ownership. Contested responsibility blocks actions needing it until resolved. |
| FLOW | Service-confirmed eligible workflow state and required evidence/reasons. No final transition matrix, expiry duration, SLA, engineering threshold or policy value is invented here. Preserve the last accepted state on failure. |
| INDEP | An eligible independent actor is required. A repair completer cannot approve that repair or verify its resolution, even with another role. Exceptional grant approvers cannot approve their own request. |
| DELEG | Explicit administrative delegation for the target organization, records, policy family or platform service. Never grant beyond the delegator's approved ceiling. Operational roles receive no implied security administration. |
| SENS | Purpose-specific authorization for the sensitive records and fields; show only the minimum necessary. Generic viewing, analytics or audit access does not imply reporter identity or unredacted evidence access. |
| EXP | Separate export authorization, approved purpose, scoped records and field allowlist. Recheck generation and retrieval; deny if scope is no longer valid. Personal exports remain limited to the verified requester's eligible data. |
| LOG | Preserve attributable history: actor, action, target, active scope, time, reason where required, prior/resulting state or version and accepted/failed outcome. Record sensitive access/export decisions without copying secret or unnecessary personal content into logs. Audit recording and retention policy remain to be approved. |
| GRANT | Apply the delegation ceiling and approved independent process to privilege changes. No self-expansion by editing a role, invitation, assignment, organization or scope. Until an independent process is approved, deny self-expansion. |
| APPEAL | Prefer an authorized reviewer independent of the original decision. If unavailable, leave the appeal pending and escalate for an approved, recorded exception; the original decision-maker has no automatic right to decide it. |
| REVIEW | A validated proposal and applicable approval are required before activation, publication or rollback. Approval eligibility and any proposer/reviewer independence must be service-confirmed under approved policy; unresolved approval rules block activation. |
| EXCEPTION | Approved eligible actor, purpose, exact actions/records, duration or review conditions and auditable use/revocation. Requesting access does not require already having the requested grant; approving/using it requires the relevant authorization. No blanket R15 bypass or exemption from field restrictions, independence or secrets exclusion. |

Privileges from different grants must not combine across unrelated contexts: a permission for organization A and a record scope for B cannot authorize an action in B. Switching organizations revalidates destination grants and clears or isolates former-context results, selections, notifications, caches and pending responses. Keep drafts with their original context; never replay a queued privileged action in the new organization. Cross-organization oversight needs an explicit grant of its own. Final grant conflict and combination rules remain open.

LOG applies to all protected mutations even where a citizen row omits it; operational record history is distinct from permission to browse the full audit system. GRANT applies to any change that can expand privileges, including role-template edits and invitations, not just `access_grants.assign`.

## Scope vocabulary

| Scope | Boundary |
| --- | --- |
| public | Published information and approved aggregates only. |
| personal | Actor's eligible personal records and requests. |
| citizen_visible | Infrastructure fields expressly disclosed to authenticated citizens. |
| workspace | Entry and summaries for the actor's actual grants; the workspace permission alone exposes no additional module, record or KPI. |
| assigned | Explicit assigned records and necessary related fields; responsibility limits continue to apply. |
| operational | Assigned or expressly granted organizational records within authorized jurisdiction and asset responsibility. Oversight/analyst grants require explicit detail scope. |
| organization | Permitted organizational records and fields, still narrowed by assignment, jurisdiction and purpose as applicable. |
| analytical | Approved analytical datasets and measures; detail and sensitive fields require separate authorization. |
| moderation | Assigned review records/queues and purpose-authorized fields. This does not grant unrestricted report access. |
| administrative | Delegated target organizations, accounts, grants or configuration families. |
| platform | Explicitly assigned technical services and sanitized metadata. No implied institutional decision authority. |
| oversight | Granted regional/national indicators and expressly approved cross-organization review. |
| audit | Purpose-specific history, privacy cases or requests within approved record and field scope. |
| exceptional | Separately approved, bounded exceptional scope plus an eligible underlying action grant. |

R06 is always restricted to assigned work and necessary related asset/evidence/material fields, even where a catalogue row uses operational scope. A contractor grant cannot expose an organization's full inventory, expenditure or incident register. Conditional detail grants for R11–R13 never turn aggregate access into unrestricted records.

## Permission catalogue and domain matrices

Requirement links identify relevant source behavior; a permission may support several related requirements. Search, filters, accessible alternatives and loading states inherit the protected resource's access conditions rather than creating separate permissions. Shared requirements S20–S24 and S26–S30 govern session consistency, privacy, integrity, service contracts, simulation and future verification throughout.

### Public and citizen access

14 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `public_information.view` | Read published information and approved aggregates. | public | PUB | [C01.01](citizen-functional-requirements.md#c0101--public-homepage), [C01.05](citizen-functional-requirements.md#c0105--approved-aggregate-impact-statistics) |
| `citizen_account.manage` | Manage own profile, preferences, security, sessions and saved locations. | personal | OWN | [C02.08](citizen-functional-requirements.md#c0208--citizen-profile-management), [C02.09](citizen-functional-requirements.md#c0209--optional-citizen-mfa-and-security-settings), [C08.01](citizen-functional-requirements.md#c0801--view-profile-information-in-settings), [C03.07](citizen-functional-requirements.md#c0307--saved-locations) |
| `personal_data.export` | Request and retrieve own data export. | personal | OWN, SENS, EXP | [C02.11](citizen-functional-requirements.md#c0211--personal-data-export-request) |
| `citizen_account.delete` | Request own account deletion. | personal | OWN, FLOW, LOG | [C02.10](citizen-functional-requirements.md#c0210--account-deletion-request) |
| `citizen_reports.create` | Create and submit observations, drafts and queued reports. | personal | OWN, FLOW | [C04.01](citizen-functional-requirements.md#c0401--approved-infrastructure-categories), [C04.27](citizen-functional-requirements.md#c0427--offline-submission-queue), [C04.29](citizen-functional-requirements.md#c0429--confirm-submission-and-show-reference) |
| `citizen_reports.view` | Search and inspect own reports and history. | personal | OWN | [C06.01](citizen-functional-requirements.md#c0601--personal-report-register), [C06.04](citizen-functional-requirements.md#c0604--view-report-details) |
| `citizen_evidence.submit` | Add evidence to an eligible own report. | personal | OWN, FLOW | [C06.07](citizen-functional-requirements.md#c0607--submit-additional-evidence) |
| `citizen_reports.withdraw` | Request withdrawal of own report. | personal | OWN, FLOW, LOG | [C06.08](citizen-functional-requirements.md#c0608--request-report-withdrawal) |
| `citizen_confirmations.create` | Confirm an incident or supply repair feedback. | citizen_visible | FLOW | [C06.12](citizen-functional-requirements.md#c0612--confirm-an-issue-is-still-present), [C06.13](citizen-functional-requirements.md#c0613--report-an-issue-that-appears-resolved), [C06.14](citizen-functional-requirements.md#c0614--provide-repair-quality-feedback) |
| `citizen_review.request` | Request reassessment or appeal an eligible decision. | personal | OWN, FLOW, LOG | [C06.15](citizen-functional-requirements.md#c0615--request-reassessment), [C06.16](citizen-functional-requirements.md#c0616--appeal-a-moderation-decision) |
| `citizen_infrastructure.view` | Explore citizen-visible maps, incidents and maintenance. | citizen_visible | FIELDS | [C05.01](citizen-functional-requirements.md#c0501--authenticated-infrastructure-map), [C05.09](citizen-functional-requirements.md#c0509--incident-details), [C05.14](citizen-functional-requirements.md#c0514--explore-maintenance-activity) |
| `citizen_incidents.follow` | Follow and manage permitted incident subscriptions. | citizen_visible | OWN | [C06.17](citizen-functional-requirements.md#c0617--follow-an-existing-incident), [C06.18](citizen-functional-requirements.md#c0618--manage-followed-incidents) |
| `citizen_notifications.manage` | Read own notifications and manage read state or preferences. | personal | OWN | [C07.01](citizen-functional-requirements.md#c0701--notification-centre), [C07.08](citizen-functional-requirements.md#c0708--notification-preferences), [C07.09](citizen-functional-requirements.md#c0709--manage-notification-read-state) |
| `citizen_links.share` | Share protected links through supported channels. | citizen_visible | FIELDS | [C05.16](citizen-functional-requirements.md#c0516--share-an-authenticated-incident-link), [C07.10](citizen-functional-requirements.md#c0710--share-an-incident-through-supported-channels) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `public_information.view` | R01, R02, R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15 | — | — |
| `citizen_account.manage` | R02 | — | Remaining roles |
| `personal_data.export` | R02 | — | Remaining roles |
| `citizen_account.delete` | R02 | — | Remaining roles |
| `citizen_reports.create` | R02 | — | Remaining roles |
| `citizen_reports.view` | R02 | — | Remaining roles |
| `citizen_evidence.submit` | R02 | — | Remaining roles |
| `citizen_reports.withdraw` | R02 | — | Remaining roles |
| `citizen_confirmations.create` | R02 | — | Remaining roles |
| `citizen_review.request` | R02 | — | Remaining roles |
| `citizen_infrastructure.view` | R02 | — | Remaining roles |
| `citizen_incidents.follow` | R02 | — | Remaining roles |
| `citizen_notifications.manage` | R02 | — | Remaining roles |
| `citizen_links.share` | R02 | — | Remaining roles |

### Authority workspace and incidents

17 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `authority_workspace.view` | Open authorized workspace and dashboard indicators. | workspace | ORG | [A01.01](authority-functional-requirements.md#a0101--dedicated-authority-sign-in), [A02.01](authority-functional-requirements.md#a0201--role-specific-executive-overview) |
| `incidents.view` | Search, inspect and filter operational incidents. | operational | RESP | [A03.01](authority-functional-requirements.md#a0301--scoped-incident-register), [A03.02](authority-functional-requirements.md#a0302--incident-search), [A03.04](authority-functional-requirements.md#a0304--incident-overview-and-details) |
| `incidents.acknowledge` | Record incident acknowledgement. | operational | RESP, FLOW, LOG | [A03.08](authority-functional-requirements.md#a0308--acknowledge-an-incident) |
| `incidents.assign` | Assign or reassign incident responsibility. | operational | RESP, FLOW, LOG | [A03.14](authority-functional-requirements.md#a0314--assign-and-reassign-incidents) |
| `incidents.transfer` | Request or accept an authorized inter-authority transfer. | operational | RESP, FLOW, LOG | [A03.15](authority-functional-requirements.md#a0315--transfer-incidents-between-authorities) |
| `incident_severity.assess` | Record verified physical severity assessment. | operational | RESP, FLOW, LOG | [A03.11](authority-functional-requirements.md#a0311--assess-incident-severity) |
| `incident_priority.assess` | Record response priority under approved policy. | operational | RESP, FLOW, LOG | [A03.12](authority-functional-requirements.md#a0312--assess-incident-priority) |
| `incident_priority.override` | Override priority with recorded justification. | operational | RESP, FLOW, LOG | [A03.13](authority-functional-requirements.md#a0313--record-authorized-priority-overrides) |
| `incident_notes.create` | Record internal operational notes. | operational | RESP, FLOW, LOG | [A03.16](authority-functional-requirements.md#a0316--record-operational-notes) |
| `incident_status.change` | Perform permitted non-special incident transitions. | operational | RESP, FLOW, LOG | [A03.17](authority-functional-requirements.md#a0317--manage-incident-status-transitions), [A03.19](authority-functional-requirements.md#a0319--manage-holds-and-resource-waits) |
| `incidents.escalate` | Escalate an eligible incident with a reason. | operational | RESP, FLOW, LOG | [A03.18](authority-functional-requirements.md#a0318--manage-incident-escalations) |
| `incidents.merge` | Merge confirmed duplicate incidents. | operational | RESP, FLOW, LOG | [A03.20](authority-functional-requirements.md#a0320--review-duplicates-and-merge-incidents), [A09.14](authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents) |
| `incident_merges.reverse` | Correct or reverse a mistaken merge. | operational | RESP, FLOW, LOG | [A09.15](authority-functional-requirements.md#a0915--correct-or-reverse-a-merge) |
| `temporary_hazards.expire` | Apply an approved temporary-hazard expiry decision. | operational | RESP, FLOW, LOG | [A03.21](authority-functional-requirements.md#a0321--manage-temporary-hazard-expiry-and-reconfirmation) |
| `incident_resolution.verify` | Verify resolution independently of completion. | operational | RESP, FLOW, INDEP, LOG | [A03.23](authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents) |
| `incidents.close` | Close a resolution-verified incident under approved workflow. | operational | RESP, FLOW, LOG | [A03.23](authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents) |
| `incidents.export` | Export permitted operational incident fields. | operational | RESP, SENS, EXP, LOG | [A03.25](authority-functional-requirements.md#a0325--scoped-incident-export) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `authority_workspace.view` | R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15 | — | Remaining roles |
| `incidents.view` | R03, R04, R05, R07, R09, R10 | R11, R12, R13 | Remaining roles |
| `incidents.acknowledge` | R03 | R07 | Remaining roles |
| `incidents.assign` | R03 | R05, R07 | Remaining roles |
| `incidents.transfer` | — | R03, R07 | Remaining roles |
| `incident_severity.assess` | R04 | R03, R07 | Remaining roles |
| `incident_priority.assess` | R03 | R05, R07 | Remaining roles |
| `incident_priority.override` | — | R03, R07 | Remaining roles |
| `incident_notes.create` | R03, R04, R05, R07 | — | Remaining roles |
| `incident_status.change` | R03 | R05, R07 | Remaining roles |
| `incidents.escalate` | R03 | R04, R05, R07, R09, R10 | Remaining roles |
| `incidents.merge` | — | R03, R09, R10 | Remaining roles |
| `incident_merges.reverse` | — | R10 | Remaining roles |
| `temporary_hazards.expire` | — | R03, R09, R10 | Remaining roles |
| `incident_resolution.verify` | — | R04, R07 | Remaining roles |
| `incidents.close` | — | R03, R07 | Remaining roles |
| `incidents.export` | — | R03, R07, R11, R12, R13 | Remaining roles |

### Geospatial, inspections and assets

8 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `geospatial.view` | Explore scoped geography, layers, measurement and indicators. | operational | RESP | [A04.01](authority-functional-requirements.md#a0401--scoped-authority-infrastructure-map), [A04.14](authority-functional-requirements.md#a0414--geographic-measurement-and-context) |
| `inspections.schedule` | Schedule or revise an eligible assessment or inspection. | operational | RESP, FLOW, LOG | [A03.09](authority-functional-requirements.md#a0309--schedule-an-incident-assessment), [A05.10](authority-functional-requirements.md#a0510--schedule-inspections) |
| `inspections.record` | Record inspection execution and findings. | assigned | ASSIGN, RESP, FLOW, LOG | [A05.11](authority-functional-requirements.md#a0511--record-inspection-findings) |
| `assessments.record` | Record an authorized infrastructure assessment. | operational | RESP, FLOW, LOG | [A03.10](authority-functional-requirements.md#a0310--record-an-infrastructure-assessment), [A06.07](authority-functional-requirements.md#a0607--asset-condition-assessment) |
| `assets.view` | Inspect assets, condition and associated history. | operational | RESP | [A06.01](authority-functional-requirements.md#a0601--scoped-infrastructure-asset-register), [A06.06](authority-functional-requirements.md#a0606--asset-details-and-supporting-documents), [A06.14](authority-functional-requirements.md#a0614--asset-condition-and-maintenance-analytics) |
| `assets.create` | Create an eligible asset record. | operational | RESP, FLOW, LOG | [A06.02](authority-functional-requirements.md#a0602--create-and-update-asset-records) |
| `assets.edit` | Update permitted asset fields or lifecycle state. | operational | RESP, FLOW, LOG | [A06.02](authority-functional-requirements.md#a0602--create-and-update-asset-records), [A06.13](authority-functional-requirements.md#a0613--asset-lifecycle-status) |
| `assets.export` | Export scoped asset inventory and history. | operational | RESP, SENS, EXP, LOG | [A06.15](authority-functional-requirements.md#a0615--asset-search-filters-and-scoped-export) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `geospatial.view` | R03, R04, R05, R07 | R09, R10, R11, R12, R13 | Remaining roles |
| `inspections.schedule` | R03, R05 | R04, R07 | Remaining roles |
| `inspections.record` | R04 | R05 | Remaining roles |
| `assessments.record` | R04 | R03, R07 | Remaining roles |
| `assets.view` | R03, R04, R05, R07 | R06, R11, R12, R13 | Remaining roles |
| `assets.create` | — | R03, R04, R05 | Remaining roles |
| `assets.edit` | — | R03, R04, R05 | Remaining roles |
| `assets.export` | — | R03, R05, R07, R11, R12, R13 | Remaining roles |

### Maintenance work and scheduling

12 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `work_orders.view` | View assigned or authorized work orders and history. | operational | RESP | [A05.02](authority-functional-requirements.md#a0502--work-order-register), [A05.05](authority-functional-requirements.md#a0505--work-order-details-and-history) |
| `work_orders.create` | Create preventive, corrective or emergency work. | operational | RESP, FLOW, LOG | [A05.03](authority-functional-requirements.md#a0503--create-a-work-order), [A05.06](authority-functional-requirements.md#a0506--preventive-maintenance-planning), [A05.07](authority-functional-requirements.md#a0507--corrective-maintenance-planning), [A05.08](authority-functional-requirements.md#a0508--emergency-maintenance-planning) |
| `work_orders.edit` | Edit eligible work plans, links and dependencies. | operational | RESP, FLOW, LOG | [A05.04](authority-functional-requirements.md#a0504--link-incidents-and-work-orders), [A05.15](authority-functional-requirements.md#a0515--work-order-priority-and-dependencies) |
| `work_orders.assign` | Assign or reassign eligible teams or contractors. | operational | RESP, FLOW, LOG | [A05.12](authority-functional-requirements.md#a0512--assign-maintenance-teams), [A05.13](authority-functional-requirements.md#a0513--assign-contractors) |
| `maintenance_schedules.edit` | Set or revise maintenance schedules. | operational | RESP, FLOW, LOG | [A05.09](authority-functional-requirements.md#a0509--maintenance-schedule-and-calendar) |
| `work_progress.record` | Record authorized execution progress and evidence. | assigned | ASSIGN, FLOW, LOG | [A05.16](authority-functional-requirements.md#a0516--track-maintenance-progress), [A05.20](authority-functional-requirements.md#a0520--before-and-after-repair-evidence) |
| `work_orders.hold` | Record delays or holds with reasons. | operational | RESP, FLOW, LOG | [A05.17](authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling) |
| `work_orders.cancel` | Cancel eligible work with a reason. | operational | RESP, FLOW, LOG | [A05.17](authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling) |
| `work_completion.submit` | Submit work completion for independent review. | assigned | ASSIGN, FLOW, LOG | [A05.21](authority-functional-requirements.md#a0521--submit-work-completion) |
| `repair_completion.approve` | Independently verify and approve a repair. | operational | RESP, FLOW, INDEP, LOG | [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval) |
| `repair_completion.return` | Return reviewed work for follow-up with a reason. | operational | RESP, FLOW, INDEP, LOG | [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval) |
| `maintenance.export` | Export permitted maintenance history and reports. | operational | RESP, SENS, EXP, LOG | [A05.24](authority-functional-requirements.md#a0524--maintenance-history-and-reporting) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `work_orders.view` | R05, R06, R07 | R03, R04, R11, R12, R13 | Remaining roles |
| `work_orders.create` | R05 | R07 | Remaining roles |
| `work_orders.edit` | R05 | R07 | Remaining roles |
| `work_orders.assign` | R05 | R07 | Remaining roles |
| `maintenance_schedules.edit` | R05 | R07 | Remaining roles |
| `work_progress.record` | R05, R06 | R07 | Remaining roles |
| `work_orders.hold` | R05 | R07 | Remaining roles |
| `work_orders.cancel` | — | R05, R07 | Remaining roles |
| `work_completion.submit` | R05, R06 | R07 | Remaining roles |
| `repair_completion.approve` | — | R04, R07 | Remaining roles |
| `repair_completion.return` | — | R04, R07 | Remaining roles |
| `maintenance.export` | — | R05, R07, R11, R12, R13 | Remaining roles |

### Resources and expenditure

8 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `resources.view` | View permitted personnel, teams, contractors and stock. | organization | ORG, FIELDS | [A07.02](authority-functional-requirements.md#a0702--personnel-register), [A07.04](authority-functional-requirements.md#a0704--contractor-register), [A07.06](authority-functional-requirements.md#a0706--equipment-inventory), [A07.08](authority-functional-requirements.md#a0708--material-inventory) |
| `teams.edit` | Manage eligible team composition. | organization | ORG, DELEG, FLOW, LOG | [A07.03](authority-functional-requirements.md#a0703--manage-maintenance-teams) |
| `resource_allocations.edit` | Allocate equipment or materials to work. | operational | RESP, FLOW, LOG | [A07.07](authority-functional-requirements.md#a0707--equipment-availability-and-allocation), [A07.09](authority-functional-requirements.md#a0709--material-allocation-and-consumption), [A05.14](authority-functional-requirements.md#a0514--allocate-equipment-and-materials) |
| `material_consumption.record` | Record actual material use on assigned work. | assigned | ASSIGN, FLOW, LOG | [A07.09](authority-functional-requirements.md#a0709--material-allocation-and-consumption) |
| `resource_costs.view` | Review estimates, allocations and actual expenditure. | organization | ORG, SENS | [A07.13](authority-functional-requirements.md#a0713--resource-costs-and-expenditure-analysis), [A05.18](authority-functional-requirements.md#a0518--estimate-maintenance-costs), [A05.19](authority-functional-requirements.md#a0519--record-actual-maintenance-expenditure) |
| `cost_estimates.edit` | Enter or revise operational cost estimates. | operational | RESP, FLOW, LOG | [A05.18](authority-functional-requirements.md#a0518--estimate-maintenance-costs) |
| `expenditure.record` | Record actual maintenance expenditure. | operational | RESP, FLOW, LOG | [A05.19](authority-functional-requirements.md#a0519--record-actual-maintenance-expenditure) |
| `resources.export` | Export scoped resource history and cost information. | organization | ORG, SENS, EXP, LOG | [A07.14](authority-functional-requirements.md#a0714--resource-history-and-scoped-reporting) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `resources.view` | R05, R07 | R08, R13 | Remaining roles |
| `teams.edit` | — | R05, R07, R08 | Remaining roles |
| `resource_allocations.edit` | R05 | R07 | Remaining roles |
| `material_consumption.record` | R05 | R06, R07 | Remaining roles |
| `resource_costs.view` | R05, R07 | R11, R12, R13 | Remaining roles |
| `cost_estimates.edit` | R05 | R07 | Remaining roles |
| `expenditure.record` | — | R05, R07 | Remaining roles |
| `resources.export` | — | R05, R07, R13 | Remaining roles |

### Analytics and reporting

4 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `analytics.view` | Read permitted contextual and intelligence-centre measures. | analytical | ORG, FIELDS | [A08.01](authority-functional-requirements.md#a0801--infrastructure-intelligence-centre), [A08.04](authority-functional-requirements.md#a0804--metric-definitions-and-data-provenance) |
| `analytics.drilldown` | Inspect authorized underlying analytical records. | analytical | RESP, SENS | [A08.25](authority-functional-requirements.md#a0825--diagnostic-investigation-and-drilldown) |
| `analytics.scenario` | Explore simulated forecasts and decision-support scenarios. | analytical | ORG, FIELDS | [A08.26](authority-functional-requirements.md#a0826--predictive-deterioration-analysis), [A08.27](authority-functional-requirements.md#a0827--maintenance-demand-and-workload-forecasting), [A08.28](authority-functional-requirements.md#a0828--prescriptive-maintenance-and-resource-scenarios) |
| `analytics.export` | Export scoped analytics with interpretation context. | analytical | ORG, SENS, EXP, LOG | [A08.29](authority-functional-requirements.md#a0829--analytical-reporting-and-scoped-export), [A02.15](authority-functional-requirements.md#a0215--dashboard-reporting-and-export) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `analytics.view` | R03, R04, R05, R07, R09, R10, R11, R12, R13 | R08, R14, R15 | Remaining roles |
| `analytics.drilldown` | — | R03, R04, R05, R07, R09, R10, R11, R12, R13 | Remaining roles |
| `analytics.scenario` | R05, R07, R13 | R03, R11, R12 | Remaining roles |
| `analytics.export` | — | R03, R05, R07, R10, R11, R12, R13 | Remaining roles |

### Moderation, evidence and appeals

15 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `moderation.view` | View permitted report queues and review records. | moderation | ORG, ASSIGN, FIELDS | [A09.01](authority-functional-requirements.md#a0901--moderation-operations-overview), [A09.02](authority-functional-requirements.md#a0902--incoming-report-review-queue), [A09.04](authority-functional-requirements.md#a0904--report-review-details) |
| `evidence_redacted.view` | Review permitted privacy-processed evidence. | operational | RESP, FIELDS | [A03.06](authority-functional-requirements.md#a0306--privacy-safe-evidence-review), [A09.04](authority-functional-requirements.md#a0904--report-review-details) |
| `evidence_quality.assess` | Record evidence-quality findings. | moderation | ASSIGN, FLOW, LOG | [A09.05](authority-functional-requirements.md#a0905--evidence-quality-assessment) |
| `reports.verify` | Record authorized human verification across categories. | moderation | ASSIGN, FLOW, LOG | [A09.06](authority-functional-requirements.md#a0906--review-pothole-ai-assessments), [A09.07](authority-functional-requirements.md#a0907--ai-confidence-and-limitations), [A09.08](authority-functional-requirements.md#a0908--human-verification-across-categories) |
| `reports.approve` | Approve an eligible report. | moderation | ASSIGN, FLOW, LOG | [A09.09](authority-functional-requirements.md#a0909--approve-a-report) |
| `reports.reject` | Reject an eligible report with recorded reasons. | moderation | ASSIGN, FLOW, LOG | [A09.10](authority-functional-requirements.md#a0910--reject-a-report-with-a-reason) |
| `reports.reclassify` | Correct classification while retaining the original. | moderation | ASSIGN, FLOW, LOG | [A09.11](authority-functional-requirements.md#a0911--reclassify-a-report) |
| `report_evidence.request` | Request additional information safely. | moderation | ASSIGN, FLOW, LOG | [A09.12](authority-functional-requirements.md#a0912--request-additional-evidence) |
| `report_associations.edit` | Associate a report with an existing incident. | moderation | ASSIGN, FLOW, LOG | [A09.13](authority-functional-requirements.md#a0913--compare-potential-duplicates), [A09.14](authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents) |
| `evidence_privacy.review` | Review anonymization and disclosure readiness. | moderation | SENS, FLOW, LOG | [A09.16](authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization) |
| `evidence_unredacted.view` | Access explicitly authorized original evidence. | operational | RESP, SENS, LOG | [A03.06](authority-functional-requirements.md#a0306--privacy-safe-evidence-review), [A09.16](authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization) |
| `reporter_identity.view` | Access reporter personal information for an approved purpose. | moderation | SENS, LOG | [A09.17](authority-functional-requirements.md#a0917--review-reporter-trust-and-suspected-abuse), [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation) |
| `reporter_trust.review` | Review permitted trust signals without automatic sanctions. | moderation | ASSIGN, SENS, LOG | [A09.17](authority-functional-requirements.md#a0917--review-reporter-trust-and-suspected-abuse) |
| `reporting_restrictions.apply` | Apply or lift a policy-authorized reporting restriction. | moderation | DELEG, FLOW, SENS, LOG | [A09.18](authority-functional-requirements.md#a0918--apply-authorized-reporting-restrictions) |
| `appeals.decide` | Review and decide eligible appeals. | moderation | ASSIGN, FLOW, APPEAL, LOG | [A09.19](authority-functional-requirements.md#a0919--appeals-and-independent-review) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `moderation.view` | R09, R10 | — | Remaining roles |
| `evidence_redacted.view` | R03, R04, R05, R07, R09, R10 | R06, R13 | Remaining roles |
| `evidence_quality.assess` | R09, R10 | R04 | Remaining roles |
| `reports.verify` | R09 | R04, R10 | Remaining roles |
| `reports.approve` | R09 | R10 | Remaining roles |
| `reports.reject` | — | R09, R10 | Remaining roles |
| `reports.reclassify` | R09 | R10 | Remaining roles |
| `report_evidence.request` | R09 | R04, R10 | Remaining roles |
| `report_associations.edit` | R09 | R03, R10 | Remaining roles |
| `evidence_privacy.review` | — | R09, R10 | Remaining roles |
| `evidence_unredacted.view` | — | R04, R09, R10 | Remaining roles |
| `reporter_identity.view` | — | R09, R10 | Remaining roles |
| `reporter_trust.review` | — | R09, R10 | Remaining roles |
| `reporting_restrictions.apply` | — | R10 | Remaining roles |
| `appeals.decide` | — | R09, R10 | Remaining roles |

### Institutional and access administration

9 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `organizations.view` | View delegated organization and jurisdiction records. | administrative | ORG, DELEG | [A10.02](authority-functional-requirements.md#a1002--authority-organization-register), [A10.06](authority-functional-requirements.md#a1006--review-jurisdiction-overlaps-and-gaps) |
| `organizations.create` | Create an eligible institutional record. | administrative | DELEG, FLOW, LOG | [A10.03](authority-functional-requirements.md#a1003--create-and-configure-organizations) |
| `organizations.edit` | Change organization configuration or status. | administrative | DELEG, FLOW, LOG | [A10.03](authority-functional-requirements.md#a1003--create-and-configure-organizations), [A10.04](authority-functional-requirements.md#a1004--organization-status-and-lifecycle) |
| `jurisdictions.configure` | Propose jurisdiction boundaries or ownership changes. | administrative | DELEG, FLOW, LOG | [A10.05](authority-functional-requirements.md#a1005--manage-jurisdiction-boundaries), [A10.07](authority-functional-requirements.md#a1007--configure-road-and-asset-ownership) |
| `authority_users.view` | View delegated authority user account metadata. | administrative | ORG, DELEG, FIELDS | [A10.08](authority-functional-requirements.md#a1008--authority-user-register) |
| `authority_invitations.create` | Issue or revoke delegated invitations. | administrative | DELEG, FLOW, LOG | [A10.09](authority-functional-requirements.md#a1009--manage-officer-invitations-and-onboarding) |
| `authority_accounts.suspend` | Suspend or revoke eligible authority access. | administrative | DELEG, FLOW, LOG | [A10.10](authority-functional-requirements.md#a1010--manage-user-accounts-and-access) |
| `roles.configure` | Propose role templates and capability definitions. | administrative | DELEG, FLOW, LOG | [A10.11](authority-functional-requirements.md#a1011--manage-authority-roles), [A10.12](authority-functional-requirements.md#a1012--manage-granular-permissions) |
| `access_grants.assign` | Assign or change delegated roles, permissions and scope. | administrative | DELEG, FLOW, GRANT, LOG | [A10.11](authority-functional-requirements.md#a1011--manage-authority-roles), [A10.12](authority-functional-requirements.md#a1012--manage-granular-permissions), [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `organizations.view` | R08 | R11, R12, R15 | Remaining roles |
| `organizations.create` | — | R08, R15 | Remaining roles |
| `organizations.edit` | — | R08, R15 | Remaining roles |
| `jurisdictions.configure` | — | R08, R15 | Remaining roles |
| `authority_users.view` | R08 | R15 | Remaining roles |
| `authority_invitations.create` | R08 | R15 | Remaining roles |
| `authority_accounts.suspend` | — | R08, R15 | Remaining roles |
| `roles.configure` | — | R08, R15 | Remaining roles |
| `access_grants.assign` | — | R08, R15 | Remaining roles |

### Policies and communications

11 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `taxonomy.configure` | Propose taxonomy changes with stable identifiers. | administrative | DELEG, FLOW, LOG | [A10.14](authority-functional-requirements.md#a1014--manage-the-reporting-taxonomy) |
| `report_forms.configure` | Propose category field and evidence rules. | administrative | DELEG, FLOW, LOG | [A10.15](authority-functional-requirements.md#a1015--configure-category-specific-reporting-forms) |
| `routing.configure` | Propose versioned routing rules and exceptions. | administrative | DELEG, FLOW, LOG | [A10.16](authority-functional-requirements.md#a1016--configure-incident-routing-rules) |
| `routing.simulate` | Test proposed routing without operational side effects. | administrative | DELEG | [A10.17](authority-functional-requirements.md#a1017--simulate-and-validate-routing) |
| `severity_policy.configure` | Propose physical severity assessment policy. | administrative | DELEG, FLOW, LOG | [A10.18](authority-functional-requirements.md#a1018--configure-severity-and-priority-policy) |
| `priority_policy.configure` | Propose response priority policy. | administrative | DELEG, FLOW, LOG | [A10.18](authority-functional-requirements.md#a1018--configure-severity-and-priority-policy) |
| `service_levels.configure` | Propose service-level and escalation policy. | administrative | DELEG, FLOW, LOG | [A10.19](authority-functional-requirements.md#a1019--configure-service-levels-and-escalations) |
| `configuration.approve` | Approve a validated configuration version. | administrative | DELEG, FLOW, REVIEW, LOG | [A10.20](authority-functional-requirements.md#a1020--version-approve-and-roll-back-configuration) |
| `configuration.rollback` | Restore an eligible prior configuration under approval. | administrative | DELEG, FLOW, REVIEW, LOG | [A10.20](authority-functional-requirements.md#a1020--version-approve-and-roll-back-configuration) |
| `communications.draft` | Prepare audience-scoped communications. | administrative | DELEG, FLOW, LOG | [A10.21](authority-functional-requirements.md#a1021--manage-platform-communications) |
| `communications.publish` | Publish an approved audience-scoped communication. | administrative | DELEG, FLOW, REVIEW, LOG | [A10.21](authority-functional-requirements.md#a1021--manage-platform-communications) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `taxonomy.configure` | — | R08, R10, R15 | Remaining roles |
| `report_forms.configure` | — | R08, R10, R15 | Remaining roles |
| `routing.configure` | — | R08, R15 | Remaining roles |
| `routing.simulate` | R08 | R03, R15 | Remaining roles |
| `severity_policy.configure` | — | R08, R15 | Remaining roles |
| `priority_policy.configure` | — | R08, R15 | Remaining roles |
| `service_levels.configure` | — | R08, R15 | Remaining roles |
| `configuration.approve` | — | R08, R14, R15 | Remaining roles |
| `configuration.rollback` | — | R08, R14, R15 | Remaining roles |
| `communications.draft` | R08 | R10, R14 | Remaining roles |
| `communications.publish` | — | R08, R10, R14 | Remaining roles |

### Platform and integrations

5 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `platform_monitoring.view` | View sanitized health, errors, AI evaluation and recovery metadata. | platform | DELEG, FIELDS | [A11.01](authority-functional-requirements.md#a1101--platform-operations-overview), [A11.06](authority-functional-requirements.md#a1106--ai-model-versions-and-evaluation), [A11.14](authority-functional-requirements.md#a1114--backup-and-recovery-status) |
| `integrations.view` | Inspect approved integration metadata and status. | platform | DELEG, FIELDS | [A11.10](authority-functional-requirements.md#a1110--integration-register), [A11.11](authority-functional-requirements.md#a1111--integration-status-and-configuration-metadata) |
| `integration_recovery.request` | Request a separately authorized backend retry or recovery. | platform | DELEG, FLOW, LOG | [A11.12](authority-functional-requirements.md#a1112--integration-failures-and-recovery) |
| `platform_features.configure` | Propose supported feature configuration. | platform | DELEG, FLOW, LOG | [A11.15](authority-functional-requirements.md#a1115--platform-configuration-and-feature-management) |
| `platform_reports.export` | Export sanitized technical operational reporting. | platform | DELEG, SENS, EXP, LOG | [A11.16](authority-functional-requirements.md#a1116--technical-incident-history-and-reporting) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `platform_monitoring.view` | R14 | R15 | Remaining roles |
| `integrations.view` | R14 | R15 | Remaining roles |
| `integration_recovery.request` | — | R14, R15 | Remaining roles |
| `platform_features.configure` | — | R14, R15 | Remaining roles |
| `platform_reports.export` | — | R14, R15 | Remaining roles |

### Governance, audit and privacy

12 permissions.

| Permission | Purpose | Scope | Additional conditions | Baseline references |
| --- | --- | --- | --- | --- |
| `oversight.view` | Review approved regional or national indicators and exceptions. | oversight | ORG, FIELDS | [A12.01](authority-functional-requirements.md#a1201--governance-and-oversight-overview), [A12.02](authority-functional-requirements.md#a1202--national-and-regional-infrastructure-oversight), [A12.06](authority-functional-requirements.md#a1206--service-level-compliance-monitoring), [A12.07](authority-functional-requirements.md#a1207--escalation-and-unresolved-exception-oversight) |
| `accountability.review` | Record an authorized accountability review. | oversight | ORG, SENS, FLOW, LOG | [A12.03](authority-functional-requirements.md#a1203--authority-accountability-and-performance-review) |
| `coordination.review` | Review permitted inter-authority transfers and decisions. | oversight | ORG, SENS | [A12.08](authority-functional-requirements.md#a1208--inter-authority-transfer-oversight) |
| `audit.view` | Explore purpose-authorized audit history. | audit | SENS, LOG | [A12.04](authority-functional-requirements.md#a1204--scoped-audit-log-exploration), [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history) |
| `audit.export` | Export specifically authorized audit fields and records. | audit | SENS, EXP, LOG | [A12.14](authority-functional-requirements.md#a1214--scoped-audit-and-oversight-export) |
| `privacy_governance.review` | Review privacy decisions and processing evidence. | audit | SENS, FLOW, LOG | [A12.10](authority-functional-requirements.md#a1210--privacy-and-data-protection-governance) |
| `data_subject_requests.review` | Review eligible personal-data or retention requests. | audit | SENS, DELEG, FLOW, LOG | [A12.11](authority-functional-requirements.md#a1211--retention-and-data-subject-requests) |
| `aggregate_publication.approve` | Approve an explicitly privacy-reviewed public aggregate version. | oversight | DELEG, SENS, FLOW, REVIEW, LOG | [A12.12](authority-functional-requirements.md#a1212--approve-aggregate-statistics-for-publication) |
| `governance_reports.export` | Export permitted governance reporting with context. | oversight | ORG, SENS, EXP, LOG | [A12.13](authority-functional-requirements.md#a1213--governance-and-compliance-reporting), [A12.14](authority-functional-requirements.md#a1214--scoped-audit-and-oversight-export) |
| `exceptional_access.request` | Request a purpose-specific temporary exceptional grant. | exceptional | EXCEPTION, LOG | [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope), [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history) |
| `exceptional_access.approve` | Independently approve a bounded exceptional grant. | exceptional | DELEG, EXCEPTION, INDEP, LOG | [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review) |
| `exceptional_access.use` | Use an approved exceptional grant within its limits. | exceptional | EXCEPTION, LOG | [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions) |

| Permission | A | C | D |
| --- | --- | --- | --- |
| `oversight.view` | R11, R12 | R13 | Remaining roles |
| `accountability.review` | — | R11, R12, R13 | Remaining roles |
| `coordination.review` | — | R11, R12, R13 | Remaining roles |
| `audit.view` | — | R08, R10, R11, R12, R13, R14, R15 | Remaining roles |
| `audit.export` | — | R11, R12, R13, R14, R15 | Remaining roles |
| `privacy_governance.review` | — | R10, R13, R14, R15 | Remaining roles |
| `data_subject_requests.review` | — | R08, R13, R15 | Remaining roles |
| `aggregate_publication.approve` | — | R11, R12, R13, R15 | Remaining roles |
| `governance_reports.export` | — | R11, R12, R13 | Remaining roles |
| `exceptional_access.request` | — | R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15 | Remaining roles |
| `exceptional_access.approve` | — | R15 | Remaining roles |
| `exceptional_access.use` | — | R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15 | Remaining roles |

## Sensitive-action safeguards

All rows require the global conditions and LOG history. Eligible templates below are candidates only; their A or C status remains exactly as in the domain matrices. A listed role never bypasses scope, independence, purpose or required approval. Where no extra independence rule is specified, this draft does not invent a final approval chain.

| Action and required permissions | Eligible templates by permission | Scope and preconditions | Independence and decision limits | Audit expectation |
| --- | --- | --- | --- | --- |
| Acknowledgement and assignment: `incidents.acknowledge`, `incidents.assign` | `incidents.acknowledge`: R03, R07; `incidents.assign`: R03, R05, R07 | RESP, FLOW; eligible organization and assignee. | No extra independent approval is established; confirm delegation and assignee eligibility. | Acknowledgement and previous/new assignment. |
| Severity and priority: `incident_severity.assess`, `incident_priority.assess`, `incident_priority.override` | `incident_severity.assess`: R03, R04, R07; `incident_priority.assess`: R03, R05, R07; `incident_priority.override`: R03, R07 | RESP, FLOW; override needs its own explicit grant. | Verified assessment belongs to authorized personnel; no numerical thresholds or weights are approved here. | Assessment basis; override reason and previous/new priority. Keep severity separate; critical safety outranks volume alone. |
| Inter-authority transfer: `incidents.transfer` | `incidents.transfer`: R03, R07 | RESP, FLOW; authorized sending/receiving contexts and destination. | Handoff/acceptance rules remain pending; one role must not impersonate both institutions. | Source, destination, reason, pending/accepted outcome and visibility changes. |
| Merge and correction: `incidents.merge`, `incident_merges.reverse`, `report_associations.edit` | `incidents.merge`: R03, R09, R10; `incident_merges.reverse`: R10; `report_associations.edit`: R03, R09, R10 | RESP or ASSIGN, FLOW; permission for each affected record. | No automatic merging of distinct nearby potholes; correction review eligibility remains pending. | Original reports/evidence, relationships, match reasons and reversible history; count each eligible reporter once per incident. |
| Temporary hazard expiry: `temporary_hazards.expire` | `temporary_hazards.expire`: R03, R09, R10 | RESP, FLOW; approved temporary-hazard policy and reconfirmation. | Expiry policy must exist; permanent defects cannot expire from reporting inactivity. | Policy/version, reconfirmation evidence, actor and outcome. |
| Resolution and closure: `incident_resolution.verify`, `incidents.close` | `incident_resolution.verify`: R04, R07; `incidents.close`: R03, R07 | RESP, FLOW; verification before closure. | INDEP for resolution verifier; completion alone cannot close an incident. Detailed closure chain remains pending. | Independent findings, linked completion and closure decision. |
| Work creation and assignment: `work_orders.create`, `work_orders.assign` | `work_orders.create`: R05, R07; `work_orders.assign`: R05, R07 | RESP, FLOW; eligible responsible team/contractor. | No additional approval chain specified; emergency work still respects grants. | Work purpose, linked incidents, previous/new assignment and actor. |
| Completion submission: `work_completion.submit` | `work_completion.submit`: R05, R06, R07 | ASSIGN, FLOW; eligible assigned work and evidence. | Submitter cannot independently approve the same repair. | Evidence, submitter, service acceptance and pending review; no automatic incident closure. |
| Repair approval or return: `repair_completion.approve`, `repair_completion.return` | `repair_completion.approve`: R04, R07; `repair_completion.return`: R04, R07 | RESP, FLOW, INDEP; explicit review grant. | Reviewer must be independent of the person completing the repair regardless of multiple roles. | Review evidence, reason, result and reviewer; preserve prior completion. |
| Report verification, approval and rejection: `reports.verify`, `reports.approve`, `reports.reject` | `reports.verify`: R04, R09, R10; `reports.approve`: R09, R10; `reports.reject`: R09, R10 | ASSIGN, FLOW; human decision on eligible report. | No final approval chain; low AI confidence never automatically authorizes rejection. AI confidence is not severity. | Reason, assessed evidence, simulated/observed provenance and decision history. |
| Report reclassification: `reports.reclassify` | `reports.reclassify`: R09, R10 | ASSIGN, FLOW; approved taxonomy and stable IDs. | No extra independent approval specified; unresolved engineering claims remain observations. | Original/resulting category, reason and actor; no invented subtype IDs. |
| Evidence privacy review: `evidence_privacy.review` | `evidence_privacy.review`: R09, R10 | SENS, FLOW; assigned privacy review context. | Review access does not itself grant unredacted access; require that permission separately where needed. | Processing state, disclosure decision and review reason; block non-authorized disclosure until privacy processing succeeds. |
| Original evidence and reporter identity: `evidence_unredacted.view`, `reporter_identity.view` | `evidence_unredacted.view`: R04, R09, R10; `reporter_identity.view`: R09, R10 | SENS plus RESP or moderation scope; explicit purpose/field grant. | Separate authorization from redacted evidence and generic moderation access. | Sensitive access actor, purpose, scope and outcome without logging the sensitive payload. |
| Reporting restrictions: `reporting_restrictions.apply` | `reporting_restrictions.apply`: R10 | DELEG, SENS, FLOW; approved case and restriction policy. | Suspected abuse or a trust signal is not an automatic sanction. Review/appeal process remains required. | Reason, evidence basis, restriction scope/state and correction history. |
| Appeal decision: `appeals.decide` | `appeals.decide`: R09, R10 | ASSIGN, FLOW, APPEAL. | Independent review where operationally possible; unresolved exceptions stay pending. | Original decision, assigned reviewer, outcome and any approved independence exception. |
| Institutional changes: `organizations.create`, `organizations.edit`, `jurisdictions.configure` | `organizations.create`: R08, R15; `organizations.edit`: R08, R15; `jurisdictions.configure`: R08, R15 | DELEG, FLOW; exact institutional/jurisdiction/ownership scope. | No invented institutional precedence or final approval chain; scope expansion also requires GRANT. | Previous/new boundary, ownership or organization state, source/version and reason. |
| Invitations and account suspension: `authority_invitations.create`, `authority_accounts.suspend` | `authority_invitations.create`: R08, R15; `authority_accounts.suspend`: R08, R15 | DELEG, FLOW; eligible organization and target account. | No delegation beyond approved ceiling; no self-grant through invitations. | Inviter/actor, target, authorized scope, reason and invitation/access state. |
| Role and permission changes: `roles.configure`, `access_grants.assign` | `roles.configure`: R08, R15; `access_grants.assign`: R08, R15 | DELEG, GRANT, FLOW; target role, scope and delegation ceiling. | Self-expansion denied without an approved independent process; role editing cannot evade this. | Previous/new capabilities and scope, approving actor/process, reason and effective outcome. |
| Policy activation and rollback: `configuration.approve`, `configuration.rollback` | `configuration.approve`: R08, R14, R15; `configuration.rollback`: R08, R14, R15 | DELEG, FLOW, REVIEW; exact configuration family/version. | R14 technical approval cannot approve institutional policy; role and target delegation must match. Final chains remain open. | Validation, required approval, old/new version, activation/rollback reason and affected scope. |
| Sensitive export: `personal_data.export`, `incidents.export`, `assets.export`, `maintenance.export`, `resources.export`, `analytics.export`, `audit.export`, `platform_reports.export`, `governance_reports.export` | `personal_data.export`: R02; `incidents.export`: R03, R07, R11, R12, R13; `assets.export`: R03, R05, R07, R11, R12, R13; `maintenance.export`: R05, R07, R11, R12, R13; `resources.export`: R05, R07, R13; `analytics.export`: R03, R05, R07, R10, R11, R12, R13; `audit.export`: R11, R12, R13, R14, R15; `platform_reports.export`: R14, R15; `governance_reports.export`: R11, R12, R13 | EXP, SENS and the underlying domain scope. | Viewing alone does not allow export; separate review if required by approved policy. | Requester, purpose, filtered dataset/field manifest, freshness and generation/retrieval outcome. |
| Audit access: `audit.view`, `audit.export` | `audit.view`: R08, R10, R11, R12, R13, R14, R15; `audit.export`: R11, R12, R13, R14, R15 | SENS, LOG; explicit history and field scope; EXP for export. | No audit editing permission; oversight, analysis or administration alone is insufficient. | Access purpose and outcome without recursive disclosure of sensitive log payloads. |
| Aggregate publication: `aggregate_publication.approve` | `aggregate_publication.approve`: R11, R12, R13, R15 | DELEG, SENS, FLOW, REVIEW; specified aggregate version. | Authorized disclosure review required; final approver chain and independence rules remain open. | Approved version, scope, disclosure review and release decision; no underlying record leakage. |
| Exceptional access: `exceptional_access.request`, `exceptional_access.approve`, `exceptional_access.use` | `exceptional_access.request`: R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15; `exceptional_access.approve`: R15; `exceptional_access.use`: R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15 | EXCEPTION; DELEG and INDEP for approval; eligible underlying action grant for use. | No self-approval; R15 has no unconditional bypass. Final independent approval process remains pending. | Request, reason, exact scope/actions, independent approver, duration/review conditions, use and revocation. |
| Communications and technical recovery: `communications.publish`, `integration_recovery.request`, `platform_features.configure` | `communications.publish`: R08, R10, R14; `integration_recovery.request`: R14, R15; `platform_features.configure`: R14, R15 | DELEG, FLOW; REVIEW for publication and required configuration activation. | A message or recovery action must not activate unapproved policy or execute an institutional decision. | Audience/version or requested recovery target, approval where applicable, service-confirmed result. |

## Permission validation scenarios

These **32 proposed documentation-level acceptance scenarios are not executed application tests**. “Allow” assumes all global conditions and current service-confirmed scope; “deny” discloses no prohibited field or record existence. Conditional permissions need an actual grant in every positive case.

| Scenario | Actor and request | Applicable permissions | Expected access outcome | Conditions |
| --- | --- | --- | --- | --- |
| PV01 | Public visitor opens an incident link | `citizen_infrastructure.view` | Deny R01; offer sign-in without incident preview. | PUB, AUTH, FIELDS |
| PV02 | Citizen reads their own report | `citizen_reports.view` | Allow R02 only for service-confirmed ownership and permitted fields. | AUTH, OWN, FIELDS |
| PV03 | Citizen requests another reporter's private data | `reporter_identity.view` | Deny R02, even for a followed incident or shared link. | OWN, SENS, FIELDS |
| PV04 | Officer reads an assigned incident | `incidents.view` | Allow R03 with current assignment and responsibility context. | AUTH, ORG, RESP |
| PV05 | Officer reads an out-of-scope incident | `incidents.view` | Deny despite A template allocation. | ORG, RESP, FIELDS |
| PV06 | Contractor submits completion evidence | `work_completion.submit` | Allow R06 for assigned eligible work; outcome remains pending approval. | ASSIGN, FLOW, LOG |
| PV07 | Contractor attempts repair approval | `repair_completion.approve` | Deny R06; assignment does not confer approval. | INDEP, FLOW |
| PV08 | Supervisor tries to approve their own completed work | `repair_completion.approve` | Deny R07 despite an explicit review grant or another role. | INDEP |
| PV09 | Authorized independent inspector approves a repair | `repair_completion.approve` | Allow R04 with explicit grant, independent identity and eligible evidence/state. | RESP, FLOW, INDEP, LOG |
| PV10 | Moderator reviews redacted evidence | `evidence_redacted.view` | Allow R09 for assigned responsible review after privacy processing. | ORG, RESP, FIELDS |
| PV11 | Moderator without sensitive authorization opens an original | `evidence_unredacted.view` | Deny R09 without explicit original-evidence and purpose grant. | SENS, RESP |
| PV12 | Original decision-maker attempts appeal decision | `appeals.decide` | Defer; seek independent reviewer. No automatic self-review; approved policy exception required if independence is unavailable. | APPEAL, ASSIGN, FLOW, LOG |
| PV13 | Authority administrator attempts self-escalation | `access_grants.assign` | Deny R08 without approved independent process, including indirect role-template edits. | DELEG, GRANT |
| PV14 | Officer switches from organization A to B | `incidents.view` | Allow only B-granted scope; deny A privilege carryover and suppress late A responses. | ORG, RESP, REVOCATION, FIELDS |
| PV15 | Regional oversight attempts operational assignment | `incidents.assign` | Deny R11; regional visibility is not an operational grant. | RESP, DELEG |
| PV16 | National oversight attempts technical configuration | `platform_features.configure` | Deny R12; national scope grants no platform administration. | DELEG |
| PV17 | Platform administrator attempts repair approval | `repair_completion.approve` | Deny R14 despite technical administrative privileges. | INDEP, RESP |
| PV18 | Permission revoked during an active session | `incidents.view` | Deny affected R03 access upon revalidation; clear protected views and reject retry. | AUTH, REVOCATION, FIELDS |
| PV19 | Analyst attempts unauthorized export or drilldown | `analytics.export`, `analytics.drilldown` | Deny R13 without each explicit grant and underlying detail/field scope; allowed aggregates remain filtered. | SENS, EXP, RESP, FIELDS |
| PV20 | Super administrator uses unapproved exceptional access | `exceptional_access.use` | Deny R15 without bounded independent approval and eligible underlying grant. | EXCEPTION, INDEP, LOG |
| PV21 | Public visitor reads approved aggregate statistics | `public_information.view` | Allow R01 only the approved published version; no hidden-record breakdown. | PUB, FIELDS |
| PV22 | Officer overrides priority with an explicit grant | `incident_priority.override` | Allow R03 only within responsibility, with reason/history and critical-safety precedence. | RESP, FLOW, LOG |
| PV23 | Moderator tries rejecting solely for low AI confidence | `reports.reject` | Deny that decision basis; seek human verification or further evidence. | FLOW, LOG |
| PV24 | Moderator reverses an authorized mistaken merge | `incident_merges.reverse` | Allow R10 with explicit grant for affected records; preserve originals and correction history. | RESP, FLOW, LOG |
| PV25 | Moderator requests expiry of a permanent road defect | `temporary_hazards.expire` | Deny even after reporting inactivity; expiry is for policy-eligible temporary hazards. | FLOW, RESP |
| PV26 | Auditor receives a purpose-bound audit export | `audit.export` | Allow R13 only the explicitly granted records/fields at generation and retrieval. | SENS, EXP, LOG |
| PV27 | Unrelated roles try combining a grant in A with scope in B | `incidents.transfer` | Deny; require the action and each handoff context to be authorized together. | ORG, RESP, FLOW |
| PV28 | Authority account has not completed required MFA | `authority_workspace.view` | Deny protected entry for R03; expose only permitted onboarding/recovery. | AUTH, ORG |
| PV29 | National reviewer approves a safe aggregate version | `aggregate_publication.approve` | Allow R12 with explicit delegated publication grant and validated disclosure review; release only approved version. | DELEG, SENS, FLOW, REVIEW, LOG |
| PV30 | Technical administrator requests secret-bearing metadata | `integrations.view` | Deny secret fields for R14 even when sanitized metadata is allowed; exclude them from responses and exports. | DELEG, FIELDS |
| PV31 | Contractor follows an unrelated asset link | `assets.view` | Deny R06 outside assigned-work necessity even with a conditional asset grant. | ASSIGN, RESP, FIELDS |
| PV32 | Independent privileged reviewer approves bounded access | `exceptional_access.approve` | Allow R15 only under an approved process for another eligible actor; requesting user still needs permitted underlying action and scope. | DELEG, EXCEPTION, INDEP, LOG |

## Field-level visibility and export restrictions

Record access never implies every field is visible. Field grants follow the active purpose and record context, and services must omit prohibited fields rather than relying on frontend hiding.

| Classification | Proposed visibility | Export/disclosure restriction |
| --- | --- | --- |
| Published information | Anyone may read approved content and aggregate versions. | Share only published fields and approved granularity; no source-record disclosure. |
| Citizen-visible infrastructure information | Authenticated R02 and separately authorized authority contexts receive approved incident, asset/location and maintenance fields. | A protected link grants no access to its recipient. No citizen bulk export is implied; redact evidence and protect precise locations as policy requires. |
| Internal operational information | Responsible, assigned or explicitly authorized operational/oversight actors only. | Domain export grant and purpose required; exclude confidential notes from citizen status, previews and notifications. |
| Personal reporter information | Reporter may see eligible own data; others need explicit purpose-specific identity authorization. | Personal-data exports contain only eligible own data. Operational/analytics/export grants alone do not include identity; approved privacy-case access is separately scoped. |
| Unredacted evidence | Only an explicitly authorized actor with purpose and record grant. | No implicit download/export through ordinary evidence or domain export permission. Separate disclosure authorization is required; privacy processing precedes release to unauthorized viewers. |
| Internal moderation notes | Assigned moderation reviewers and expressly authorized audit/appeal reviewers. | Exclude from citizen timelines, notifications and normal operational exports; disclose only authorized review fields. |
| Resource and expenditure information | Necessary organizational or assigned fields; cost access requires its own purpose/scope. | Contractor work access excludes organization-wide financial information. Resource/cost exports require explicit fields and purpose. |
| Institutional configuration | Delegated administrators see permitted organization, jurisdiction, user and policy metadata; others only approved references. | Restrict exported configuration to separately approved fields; omit private account and security details. No generic configuration-export grant is established. |
| Audit information | Purpose-authorized audit/oversight actors see scoped history. Ordinary record history may expose only approved operational events. | Separate audit export authorization; never expose unrestricted audit payloads or edit history. |
| Technical monitoring metadata | Assigned platform personnel see sanitized health, errors, AI, integration and recovery metadata. | Sanitized technical reporting only; remove reporter data, tokens, private infrastructure details and unapproved diagnostic payloads. |
| Secrets and credentials | Never exposed through frontend interfaces, responses, local storage, previews, logs or mock fixtures. | Never exported; no role, including R15, may override this exclusion. Secret management remains outside frontend scope. |

Masking, aggregation and privacy processing require trusted service support. Restrict small-group or other revealing breakdowns under approved disclosure rules; this draft sets no numerical suppression threshold. Prevent inference leaks through record existence, counts, search suggestions, map markers, charts, notifications and previews. Do not claim a final retention policy or formal legal compliance.

## Capability coverage and operational boundaries

The catalogue groups protected behavior without allocating a permission to every presentation state:

| Baseline area | Coverage and limits |
| --- | --- |
| C01–C02, C08 | Published information; own account, preferences, security, sessions, export and deletion requests. Registration/sign-in/recovery establish identity under their own contracts; they do not grant authority membership. Local appearance/accessibility preferences need no new protected permission. |
| C03–C04 | Own dashboard/history, saved locations and drafts; category-dependent submission, evidence and confirmations. Offline queues remain local until accepted; reauthorize before synchronization. No permission makes a queued report successfully submitted. |
| C05–C07 | Authenticated exploration, privacy-safe evidence, own report management, reassessment/appeals, following, notifications and protected link sharing. Own summaries/recognition inherit authorized underlying data. |
| A01–A02 | Authority identity/MFA/context prerequisites and workspace entry; KPIs require underlying domain or analytical grants. Personalizing a dashboard does not expand scope. |
| A03–A04 | Incident operations and separate sensitive decisions; geographic layers and aggregates, with independently authorized record drilldown. Linked reports/work orders require their own field and resource grants. |
| A05–A07 | Inspections, preventive/corrective/emergency work, scheduling, teams/contractors, asset lifecycle/history, equipment/material allocation, consumption and separate cost/expenditure access. Viewing a register does not allow editing it. |
| A08 | Descriptive, diagnostic and simulated predictive/prescriptive analysis, separate detail and exports. Cost, moderation, AI or other sensitive measures remain limited by their underlying field grants. Scenario exploration cannot assign work or change priority. |
| A09 | Human verification, moderation, redacted/original evidence distinction, duplicate associations/merges/corrections, privacy, restrictions and appeals. Record-level moderation history differs from full audit access. |
| A10 | Organizations, jurisdictions and ownership, accounts, roles and scoped grants; versioned configuration proposals, simulation, separate approval/rollback and audience-scoped communications. Drafting policy cannot activate it. |
| A11 | Sanitized technical/AI monitoring, integration metadata, authorized recovery requests and feature configuration. The baseline permits viewing non-secret integration metadata; it does not establish a general integration-configuration editor, secret management, model deployment or backup execution in the frontend. |
| A12 | Bounded oversight, accountability/transfer reviews, audit, privacy/data-subject request oversight, approved aggregate publication and governance reporting. Data-subject review is not permission to erase records or set retention law. |
| S01–S30 | Shared presentation, accessibility, reliability, localization and quality behavior inherits relevant data/action restrictions. S20–S24, S26–S30 constrain identity, privacy, integrity and service/mock/test contracts across every domain. |

Reports remain individual submissions; incidents represent distinct physical issues with one or more reports. Work orders represent maintenance work. Merges preserve original submissions/evidence and support correction; matching considers location, category/subtype, asset, evidence, active state and physical identity. Additional independent evidence may raise priority, but report count alone cannot outrank critical safety.

The generic `incident_status.change` permission excludes transfers, merges, expiry, verification and closure, which require their named permissions and conditions. It cannot turn a report moderation decision into a work-order decision. Temporary hazards may follow approved alternative paths; no exhaustive transition matrix is established. Citizen repair feedback can request reassessment, never automatically reopen or approve repair.

Do not encourage reporting while driving, entering dangerous roads or obtaining unsafe photographs. Critical hazards must not wait solely for AI availability. Pothole AI is the initial simulated use case; other categories remain reportable and human-verifiable. Roadwatch is not emergency dispatch, and emergency contact numbers still require verification before release.

## Integration and future validation boundaries

Frontend navigation, routes, components, fields and actions are presentation safeguards. Production authorization must be enforced by trusted backend services on every protected request. Contracts must return appropriately scoped records and aggregates, field visibility and action authorization; they must support current organization/assignment context, workflow decisions, revocation, concurrency and auditable sensitive operations. Recheck export retrieval and asynchronous results. Do not implement or finalize the authorization algorithm in this batch.

Future stateful, reproducible mocks should model explicit A/C/D grants, organization switching, expiry/revocation, field filtering, denial, conflicts and pending approval. Clearly identify simulated identity, AI, routing, privacy processing, monitoring and institutional actions. A mock role switcher or hidden control cannot establish production security. Preserve inputs only within permitted storage/context boundaries; no secrets or unnecessary sensitive evidence in fixtures, logs or local storage.

The scenarios above are documentation-level acceptance cases for later unit, integration, browser and end-to-end authorization checks, including keyboard-accessible denial and recovery. **They have not been executed as application tests.** No authorization engine, authentication provider, paid service, dependency, source code or visual implementation is introduced here.

## Decisions pending approval

- Approve or amend all 115 permission definitions, A/C/D template allocations and 15 role scopes; agree stable contract naming with the backend team. No detailed allocation is fully approved by this draft.
- Confirm institutional mandates, geographic and asset responsibility, overlaps, transfer handoffs and historical visibility. Approve explicit oversight/detail scope and contractor necessary fields.
- Reconcile final workflow transitions, assessment/verification eligibility, repair and closure chains, appeals independence exceptions, temporary-hazard expiry/reconfirmation, and reporting-restriction reviews.
- Approve delegated administration ceilings, multiple-role conflicts, independent privilege-change processes, exceptional-access approvers, duration/review conditions and revocation behavior. R15 eligibility here is a proposal, not an institutional mandate.
- Approve field visibility, purpose-specific evidence/identity access, sensitive export and retrieval rules, audit recording, privacy/data-subject processing and retention policies.
- Confirm policy/communications/publication approval and rollback chains, proposer/reviewer independence, safe aggregate release rules and evidence disclosure controls.
- Confirm identity provider, MFA/recovery/session details and backend enforcement, grant, field and concurrency contracts. No numerical thresholds, priority weights, SLA durations or disclosure cutoffs are supplied here.
- Preserve the guest-map conflict: root PLAN.md proposes guest map access, while the approved product definition excludes guest maps and individual records. Follow the approved restriction pending team alignment; this document does not change PLAN.md.
- Preserve the existing ESLint compatibility limitation in [implementation progress](../implementation/progress.md#eslint-peer-warnings). This documentation task does not resolve plugin peer-range support or claim runtime access controls work.

## Maintenance and validation record

Maintain the catalogue, domain allocations, sensitive-action rules, field classes and scenarios together when an approved decision changes policy. Record the decision source, affected permission and baseline IDs, and any migration/open follow-up. Keep the 380 atomic requirements and 15 role identifiers stable; later reconciliation may amend policy through explicit review.

Batch 03B documentation validation checks unique identifiers, complete A/C/D interpretation for all 15 roles, purpose/scope/condition/reference completeness, sensitive-action and field coverage, 32 scenario definitions, relative links and requirement anchors, and unchanged baseline documents. Only frontend Markdown is in scope. Detailed product-owner approval and real authorization testing remain pending. Batch 03C has not begun.
