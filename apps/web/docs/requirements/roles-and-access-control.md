# Role definitions and access control architecture

**Batch 03A status** — Drafted, pending detailed product-owner approval. This document preserves the 15 role templates from the Batch 03A brief and proposes their responsibilities, scopes and access safeguards. Template names organize application capabilities. Institutional job descriptions, operational mandates and government partnerships require separate confirmation.

The [product definition](../../PRODUCT.md#experiences-and-access), [approved frontend architecture](../architecture/overview.md#approved-direction), [functional requirements register](functional-requirements.md), [reporting taxonomy](reporting-taxonomy.md) and [incident lifecycle](../workflows/incident-lifecycle.md) provide the baseline. Requirement links trace the proposals to the existing drafts. Module names and sensitive-action examples describe typical work and authorization boundaries. Final grants and policy rules belong to the later permissions matrix.

## Application boundaries

Roadwatch Ghana is one interconnected web platform. R01 uses the informational public website and approved aggregates. R02 uses the authenticated citizen application. R03–R15 share one authenticated authority application with permission-aware navigation, dashboards, records and actions. Moderation, oversight, administration and super administration are capabilities within the authority application.

Maps, individual incidents, road condition exploration and detailed maintenance activity require authentication and the applicable record permissions. An unauthenticated visitor following a shared protected link goes through sign-in and returns to the intended destination only after authorization in the applicable experience and scope. A missing or unauthorized destination leads to a permitted landing page or an access-denied state without protected details. Resuming navigation never replays a sensitive action. The [guest-map alignment issue](README.md#open-product-alignment) remains open.

## Role register

Authority onboarding in the role entries means invitation-based onboarding, applicable email and identity verification, an authorized organization association, required multi-factor authentication and a valid session. Each authority template also needs its stated delegation and scope. The proposed defaults describe expected access after these prerequisites are met.

### R01 — Public visitor

- **Experience** — Informational public website
- **Purpose** — Understand Roadwatch Ghana and find public information.
- **Responsibilities** — Read product, support, partnership and legal information and approved aggregate statistics. Start citizen registration or follow the authority sign-in entry.
- **Typical modules** — Public website (`C01`).
- **Proposed default scope** — Published informational content and approved aggregates.
- **Restrictions** — Guest responses exclude maps, individual incidents, road condition exploration and detailed maintenance activity.
- **Sensitive actions** — Protected destinations require sign-in and an authorized audience. Publishing or changing public information is outside guest access.
- **Prerequisites** — No account required for public content. Sign-in is required before resuming a permitted protected destination.
- **Baseline references** — [C01.01](citizen-functional-requirements.md#c0101--public-homepage), [C01.05](citizen-functional-requirements.md#c0105--approved-aggregate-impact-statistics), [C01.12](citizen-functional-requirements.md#c0112--citizen-and-authority-entry-points), [C05.16](citizen-functional-requirements.md#c0516--share-an-authenticated-incident-link)

### R02 — Registered citizen

- **Experience** — Authenticated citizen application
- **Purpose** — Report infrastructure issues and track permitted road and maintenance information.
- **Responsibilities** — Create reports, manage own submissions, confirm permitted issues, follow updates and manage account preferences.
- **Typical modules** — Citizen workspace, reporting, exploration, report management, engagement and settings (`C03`–`C08`).
- **Proposed default scope** — Own account and submissions, plus infrastructure records and fields approved for authenticated citizens.
- **Restrictions** — Other citizens’ personal data, protected evidence, authority notes and operational actions are outside this scope.
- **Sensitive actions** — Withdrawal, appeals, personal data export and deletion use the applicable ownership, eligibility and service checks. Feedback cannot reopen or close an incident by itself.
- **Prerequisites** — Register with email, complete required account verification and sign in. Phone authentication remains deferred.
- **Baseline references** — [C02.01](citizen-functional-requirements.md#c0201--email-registration), [C02.02](citizen-functional-requirements.md#c0202--email-verification), [C02.10](citizen-functional-requirements.md#c0210--account-deletion-request), [C02.11](citizen-functional-requirements.md#c0211--personal-data-export-request), [C05.09](citizen-functional-requirements.md#c0509--incident-details), [C06.08](citizen-functional-requirements.md#c0608--request-report-withdrawal), [C06.16](citizen-functional-requirements.md#c0616--appeal-a-moderation-decision), [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation)

### R03 — Authority officer

- **Experience** — Shared authority application
- **Purpose** — Coordinate day-to-day handling of infrastructure incidents.
- **Responsibilities** — Review assigned incidents, acknowledge receipt, schedule assessments and coordinate follow-up within the granted scope.
- **Typical modules** — Executive dashboard, incident register and geospatial intelligence (`A02`–`A04`).
- **Proposed default scope** — Assigned operational records in the active organization and applicable jurisdiction.
- **Restrictions** — No default authority over other organizations’ incidents, account administration or independent repair approval.
- **Sensitive actions** — Transfers, priority overrides, sensitive status transitions and access to unredacted evidence require specific grants and applicable workflow safeguards.
- **Prerequisites** — Authority onboarding plus a confirmed duty assignment and incident scope.
- **Baseline references** — [A01.09](authority-functional-requirements.md#a0109--resolve-jurisdiction-and-record-scope), [A03.08](authority-functional-requirements.md#a0308--acknowledge-an-incident), [A03.09](authority-functional-requirements.md#a0309--schedule-an-incident-assessment), [A03.13](authority-functional-requirements.md#a0313--record-authorized-priority-overrides), [A03.15](authority-functional-requirements.md#a0315--transfer-incidents-between-authorities)

### R04 — Infrastructure inspector

- **Experience** — Shared authority application
- **Purpose** — Assess infrastructure condition and document field findings.
- **Responsibilities** — Review assignments, inspect eligible assets, record findings, and submit condition or severity assessments where granted.
- **Typical modules** — Incident management, maintenance inspections and infrastructure assets (`A03`, `A05`, `A06`).
- **Proposed default scope** — Assigned inspections, related incidents and assets, and authorized evidence fields.
- **Restrictions** — Inspection observations do not by themselves confer routing, priority override, repair approval or organizational administration authority.
- **Sensitive actions** — Verified assessments, access to unredacted evidence and independent resolution verification require separate authorization and applicable independence checks.
- **Prerequisites** — Authority onboarding plus an approved inspection assignment and assessment eligibility where needed.
- **Baseline references** — [A03.10](authority-functional-requirements.md#a0310--record-an-infrastructure-assessment), [A03.11](authority-functional-requirements.md#a0311--assess-incident-severity), [A03.23](authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents), [A05.11](authority-functional-requirements.md#a0511--record-inspection-findings), [A06.07](authority-functional-requirements.md#a0607--asset-condition-assessment)

### R05 — Maintenance officer

- **Experience** — Shared authority application
- **Purpose** — Plan and coordinate scheduled and corrective maintenance.
- **Responsibilities** — Prepare permitted work orders, schedule work and inspections, and coordinate teams and resource allocations.
- **Typical modules** — Incident links, maintenance management, infrastructure assets and resource management (`A03`, `A05`–`A07`).
- **Proposed default scope** — Assigned work and eligible maintenance records for the active organization and jurisdiction.
- **Restrictions** — Incident closure and independent approval of work the officer completed are outside the default scope. Technical administration remains separate.
- **Sensitive actions** — Sensitive reassignment, cancellation, cost approval, priority overrides and access outside the assignment require explicit authorization where applicable.
- **Prerequisites** — Authority onboarding plus a maintenance assignment and approved scheduling or planning scope.
- **Baseline references** — [A05.03](authority-functional-requirements.md#a0503--create-a-work-order), [A05.09](authority-functional-requirements.md#a0509--maintenance-schedule-and-calendar), [A05.12](authority-functional-requirements.md#a0512--assign-maintenance-teams), [A05.17](authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling), [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [A07.07](authority-functional-requirements.md#a0707--equipment-availability-and-allocation)

### R06 — Maintenance contractor

- **Experience** — Shared authority application
- **Purpose** — Carry out assigned maintenance under agreed access conditions.
- **Responsibilities** — Review assigned work, record permitted progress and submit completion evidence.
- **Typical modules** — Assigned work orders and permitted linked asset or location details (`A05`, `A06`).
- **Proposed default scope** — Explicitly assigned orders and the minimum related fields and evidence needed for execution.
- **Restrictions** — Other contractors’ work, general incident search, reporter data and approval of own completion are outside this scope.
- **Sensitive actions** — Assignment changes, access to sensitive evidence and independent repair approval require separate authorization. The completer cannot approve the same work.
- **Prerequisites** — Authority onboarding plus sponsored organization association and an authorized contractor assignment.
- **Baseline references** — [A05.13](authority-functional-requirements.md#a0513--assign-contractors), [A05.16](authority-functional-requirements.md#a0516--track-maintenance-progress), [A05.20](authority-functional-requirements.md#a0520--before-and-after-repair-evidence), [A05.21](authority-functional-requirements.md#a0521--submit-work-completion), [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation)

### R07 — Maintenance supervisor

- **Experience** — Shared authority application
- **Purpose** — Oversee maintenance delivery and support independent review.
- **Responsibilities** — Review workload, schedules, delays and completion submissions. Verify or approve eligible repairs when independently authorized.
- **Typical modules** — Scoped executive dashboard, incident links, maintenance and resource management (`A02`, `A03`, `A05`, `A07`).
- **Proposed default scope** — Designated teams and work records within an authorized organization and jurisdiction.
- **Restrictions** — Supervisory scope does not confer platform administration or eligibility to approve the supervisor’s own completion.
- **Sensitive actions** — Repair approval, closure, sensitive overrides and cross-organization actions each require their own grants, with recorded reasons and independence where applicable.
- **Prerequisites** — Authority onboarding plus a supervisory assignment. Verify reviewer independence for each approval.
- **Baseline references** — [A03.23](authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents), [A05.15](authority-functional-requirements.md#a0515--work-order-priority-and-dependencies), [A05.17](authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling), [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [A05.23](authority-functional-requirements.md#a0523--maintenance-performance-analytics), [A07.11](authority-functional-requirements.md#a0711--team-workload-distribution)

### R08 — Authority administrator

- **Experience** — Shared authority application
- **Purpose** — Manage delegated authority accounts and organization configuration.
- **Responsibilities** — Maintain eligible users, invitations, roles, scope assignments and approved institutional settings.
- **Typical modules** — Administration and permitted activity history (`A10`, with scoped `A12` audit access where granted).
- **Proposed default scope** — Delegated administrative records and fields for the active organization.
- **Restrictions** — No self-escalation or grants beyond delegation. Platform configuration, operational approvals and cross-organization administration remain separately authorized.
- **Sensitive actions** — Role or scope changes, suspensions, jurisdiction changes and sensitive configuration require delegated authority, validation, reasons and review where applicable.
- **Prerequisites** — Authority onboarding plus validated administrative delegation for the relevant organization.
- **Baseline references** — [A10.09](authority-functional-requirements.md#a1009--manage-officer-invitations-and-onboarding), [A10.10](authority-functional-requirements.md#a1010--manage-user-accounts-and-access), [A10.11](authority-functional-requirements.md#a1011--manage-authority-roles), [A10.12](authority-functional-requirements.md#a1012--manage-granular-permissions), [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope), [A10.20](authority-functional-requirements.md#a1020--version-approve-and-roll-back-configuration), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review)

### R09 — Moderator

- **Experience** — Shared authority application
- **Purpose** — Review reports, evidence and candidate associations.
- **Responsibilities** — Review assigned queues, assess evidence, verify observations or record report decisions where authorized, and request more information.
- **Typical modules** — Moderation and verification, with limited access to relevant incident records (`A09`, `A03`).
- **Proposed default scope** — Assigned or granted moderation queues and the minimum related report, evidence and incident fields.
- **Restrictions** — Unredacted evidence and private reporter information require separate access. Trust signals and low AI confidence alone cannot impose restrictions or reject a report.
- **Sensitive actions** — Rejection requires a reason. Restrictions, merges or reversals, and contested decisions require their applicable authorization and review.
- **Prerequisites** — Authority onboarding plus assigned moderation queues and confirmed evidence-access eligibility.
- **Baseline references** — [A09.02](authority-functional-requirements.md#a0902--incoming-report-review-queue), [A09.07](authority-functional-requirements.md#a0907--ai-confidence-and-limitations), [A09.10](authority-functional-requirements.md#a0910--reject-a-report-with-a-reason), [A09.14](authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents), [A09.16](authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization), [A09.18](authority-functional-requirements.md#a0918--apply-authorized-reporting-restrictions)

### R10 — Moderation supervisor

- **Experience** — Shared authority application
- **Purpose** — Oversee moderation quality and support independent review of disputed decisions.
- **Responsibilities** — Monitor scoped queues and quality measures, review escalations and coordinate eligible appeals or corrections.
- **Typical modules** — Moderation and verification, scoped analytics and permitted audit history (`A09`, `A08`, `A12`).
- **Proposed default scope** — Designated moderation teams, escalated cases and eligible review records.
- **Restrictions** — Supervisor status does not confer unrestricted reporter access or unrelated operational approvals. Independent appeal review is preferred where operationally possible.
- **Sensitive actions** — Appeals, restrictions and merge corrections require specific grants, reasons and review of prior participation. Exceptions need approved policy.
- **Prerequisites** — Authority onboarding plus supervisory delegation and case-specific review eligibility.
- **Baseline references** — [A09.15](authority-functional-requirements.md#a0915--correct-or-reverse-a-merge), [A09.18](authority-functional-requirements.md#a0918--apply-authorized-reporting-restrictions), [A09.19](authority-functional-requirements.md#a0919--appeals-and-independent-review), [A09.20](authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review)

### R11 — Regional oversight officer

- **Experience** — Shared authority application
- **Purpose** — Review infrastructure outcomes and unresolved exceptions in an authorized region.
- **Responsibilities** — Compare scoped metrics, oversee authorized escalations and review transfer or accountability history.
- **Typical modules** — Executive dashboard, geospatial intelligence, analytics and governance (`A02`, `A04`, `A08`, `A12`).
- **Proposed default scope** — Granted regional aggregates and explicitly authorized drilldown records.
- **Restrictions** — Region boundaries alone do not grant access to all institutions, personal reporter data or operational approvals.
- **Sensitive actions** — Cross-organization detail, exports, interventions and any operational decision require separate authorization.
- **Prerequisites** — Authority onboarding plus an explicit regional oversight mandate and approved scope.
- **Baseline references** — [A08.20](authority-functional-requirements.md#a0820--authority-and-jurisdiction-comparisons), [A12.02](authority-functional-requirements.md#a1202--national-and-regional-infrastructure-oversight), [A12.03](authority-functional-requirements.md#a1203--authority-accountability-and-performance-review), [A12.07](authority-functional-requirements.md#a1207--escalation-and-unresolved-exception-oversight), [A12.08](authority-functional-requirements.md#a1208--inter-authority-transfer-oversight), [A12.14](authority-functional-requirements.md#a1214--scoped-audit-and-oversight-export)

### R12 — National oversight officer

- **Experience** — Shared authority application
- **Purpose** — Review authorized national infrastructure outcomes and institutional accountability.
- **Responsibilities** — Assess national and regional trends, oversee eligible exceptions and review comparable institutional outcomes.
- **Typical modules** — Executive dashboard, infrastructure intelligence and governance (`A02`, `A08`, `A12`).
- **Proposed default scope** — Approved national indicators and expressly granted regional or record-level detail.
- **Restrictions** — National visibility does not confer unrestricted detail, platform administration or operational approval authority.
- **Sensitive actions** — Restricted drilldown, audit export, intervention and publication decisions require explicit grants in the applicable context.
- **Prerequisites** — Authority onboarding plus a verified national oversight mandate and approved data scope.
- **Baseline references** — [A08.20](authority-functional-requirements.md#a0820--authority-and-jurisdiction-comparisons), [A12.02](authority-functional-requirements.md#a1202--national-and-regional-infrastructure-oversight), [A12.03](authority-functional-requirements.md#a1203--authority-accountability-and-performance-review), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review), [A12.12](authority-functional-requirements.md#a1212--approve-aggregate-statistics-for-publication), [A12.14](authority-functional-requirements.md#a1214--scoped-audit-and-oversight-export)

### R13 — Analyst / auditor

- **Experience** — Shared authority application
- **Purpose** — Analyze infrastructure outcomes or review accountable decisions for an approved purpose.
- **Responsibilities** — Inspect scoped metrics and underlying records or audit events permitted by an analytical or audit assignment.
- **Typical modules** — Infrastructure intelligence and selected governance or audit views (`A08`, `A12`).
- **Proposed default scope** — Read-only analytical or audit datasets and authorized drilldowns for the assignment.
- **Restrictions** — An analytical assignment does not include audit access by default. Sensitive source fields, operational changes and audit editing remain outside the default scope.
- **Sensitive actions** — Re-identifiable data, protected audit events and scoped export require purpose-specific authorization and relevant privacy controls.
- **Prerequisites** — Authority onboarding plus an approved analysis or audit assignment with documented purpose and scope.
- **Baseline references** — [A08.25](authority-functional-requirements.md#a0825--diagnostic-investigation-and-drilldown), [A08.29](authority-functional-requirements.md#a0829--analytical-reporting-and-scoped-export), [A12.04](authority-functional-requirements.md#a1204--scoped-audit-log-exploration), [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history), [A12.14](authority-functional-requirements.md#a1214--scoped-audit-and-oversight-export)

### R14 — Platform administrator

- **Experience** — Shared authority application
- **Purpose** — Manage authorized technical operations and platform configuration.
- **Responsibilities** — Review platform health, approved integration metadata and operational issues. Propose configuration changes through governed workflows.
- **Typical modules** — Platform management and intelligence and scoped administration (`A11`, `A10`).
- **Proposed default scope** — Explicitly assigned platform services and permitted technical metadata.
- **Restrictions** — Operational approval, unrestricted citizen or incident access, and disclosure of credentials or sensitive infrastructure details are outside the default scope.
- **Sensitive actions** — Sensitive platform changes, recovery operations, rollback and privileged technical audit access require explicit grants, validation and recorded reasons.
- **Prerequisites** — Authority onboarding plus verified technical delegation and platform scope.
- **Baseline references** — [A10.20](authority-functional-requirements.md#a1020--version-approve-and-roll-back-configuration), [A11.02](authority-functional-requirements.md#a1102--service-availability-and-health), [A11.11](authority-functional-requirements.md#a1111--integration-status-and-configuration-metadata), [A11.14](authority-functional-requirements.md#a1114--backup-and-recovery-status), [A11.15](authority-functional-requirements.md#a1115--platform-configuration-and-feature-management), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review)

### R15 — Super administrator

- **Experience** — Shared authority application
- **Purpose** — Support expressly delegated platform-wide administration and approved exceptional access.
- **Responsibilities** — Coordinate authorized privileged configuration and access administration under recorded safeguards.
- **Typical modules** — Administration, platform management and authorized audit views (`A10`–`A12`).
- **Proposed default scope** — Explicitly assigned administrative capabilities and approved platform or exceptional scopes.
- **Restrictions** — The template has no unrestricted bypass. Reporter, institutional and operational data still require purpose-specific grants. Separation of duties applies.
- **Sensitive actions** — Exceptional access, privileged delegation and sensitive policy changes require explicit independent authorization as applicable, documented purpose, scoped duration or review conditions, and audit history.
- **Prerequisites** — Authority onboarding plus explicit elevated delegation. Any exceptional access requires separate approval tied to its purpose and scope.
- **Baseline references** — [A01.08](authority-functional-requirements.md#a0108--resolve-roles-and-permissions), [A10.12](authority-functional-requirements.md#a1012--manage-granular-permissions), [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope), [A10.20](authority-functional-requirements.md#a1020--version-approve-and-roll-back-configuration), [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review)

## Access control model

Use least privilege and default deny for protected data and actions. Identity identifies the actor. Account and session status determine whether authentication is current and usable. Role assignments provide access to a configured set of granular capabilities within an approved membership or assignment. Context limits where and when those capabilities apply. Trusted services decide access for each protected request and disclose only eligible records and fields.

| Input | How it constrains access |
| --- | --- |
| Identity, account and session | Resolve the authenticated actor and the current account and session state. Suspended, invalid or expired states cannot authorize protected requests. |
| Role and granular permission | A role describes a template. A granted capability permits consideration of the requested action under its attached scope and conditions. |
| Organization membership | Establishes which institutional contexts are eligible. A role assigned in one organization does not carry into another organization automatically. |
| Jurisdiction | Limits geographic reach when required. Overlapping coverage can create multiple eligible contexts for review. It does not establish ownership or institutional precedence. |
| Record ownership or assignment | Applies the relationship relevant to the record, such as citizen ownership, an operational assignment, organization responsibility or a specific oversight grant. |
| Action conditions | Apply preconditions such as eligible lifecycle state, approved purpose, field access, recorded reason or required approval. |
| Separation of duties and explicit restrictions | Restrict eligible actors and actions even when a broad capability exists. A matching scope restriction or explicit denial takes precedence over a broad permission. |

A user may hold several roles or memberships. Evaluate a requested capability together with the scope and conditions attached to that grant. For example, review permission for organization A and record access for organization B cannot be combined to review B’s record. Regional or national views spanning organizations require an explicit scope of their own. Final grant combination, conflict resolution, delegation and exception policies remain subject to approval.

### Active organization and switching

The active organization is the authorized working context for authority queries and actions. Show the current context and offer only organizations confirmed by the service. After a switch, revalidate the selected destination and available capabilities, refresh data and analytics within the new scope, and discard or isolate former-context results, selections, notifications, caches and pending responses. A late response from the former context must never populate the new view. Warn about unsaved changes when applicable and keep eligible drafts associated with their original context. Never replay or move a pending privileged action between organizations. If the selected membership has expired or been removed, clear its protected view and offer an authorized destination.

## Proposed scope categories

| Scope | Proposed boundary |
| --- | --- |
| Public information | Published informational content and specifically approved aggregates, with no protected record detail or unapproved breakdown. |
| Personal citizen records | The citizen’s own account, submissions, drafts, requests and other eligible personal data. Related incident fields require their own citizen-visible access. |
| Authenticated citizen-visible infrastructure | Approved infrastructure records and fields for signed-in citizens, with evidence and location disclosure limited by applicable privacy rules. |
| Assigned operational records | Individually or team-assigned incidents, inspections, assets or work orders and the related fields required for authorized work. |
| Organization-level records | Records within an authorized active organization and granted responsibility. Additional jurisdiction, assignment and field limits still apply. |
| Geographic jurisdiction records | Records in permitted geographic coverage when the action and institutional responsibility also qualify. Shared coverage permits authorized review of an overlap. |
| Regional oversight | Granted regional aggregates and specifically authorized detail or cross-organization review within the regional scope. |
| National oversight | Approved national views and expressly granted detail. National coverage alone carries no technical administration or operational approval privileges. |
| Platform administration | Permitted technical or administrative services and metadata. Operational approval and access to private records require separate grants. |
| Explicitly authorized exceptional access | A separately approved purpose, eligible actor, permitted actions and records, and documented duration or review conditions. Require reasons and auditable use and revocation. Ordinary safeguards continue to apply, including for R15. |

Where jurisdictions overlap, retain each eligible association and any uncertainty for authorized review. Unknown or contested asset ownership stays visible as unresolved. Geography alone never substitutes for ownership or institutional responsibility. Transfers preserve previous decisions and assignments. Recipients and sending organizations receive only the fields and actions allowed during and after the transfer, according to the service-confirmed state. The precedence of overlapping mandates, transfer handoffs and historical visibility require later institutional decisions.

## Account and identity boundaries

Citizens register and recover access through the email-based account flow. Phone authentication remains deferred. Authority accounts are invitation-based and require applicable identity verification, organization association and MFA. Authority accounts cannot self-assign institutional privileges. Provider selection, verification methods and detailed account policy remain open.

| State | Proposed behavior |
| --- | --- |
| Expired or revoked invitation | Keep authority access unavailable. Explain that an authorized inviter must issue or renew an eligible invitation through the approved process. |
| Pending verification or MFA | Expose only the permitted onboarding step and safe recovery options. Protected application data becomes available when every required condition is met. |
| Suspended or revoked account | End affected protected access and remove restricted content from view. Display an approved message or support path without exposing confidential reasons. |
| Revoked or narrowed permission | Stop affected requests and actions when the change is detected, remove affected content from view, and refresh capabilities. Unaffected grants continue only under current scope. |
| Session expiry | Clear protected views and require renewed authentication for protected activity. Recover eligible inputs only within their permitted context and reauthorize destinations. |
| Organization membership change | Revalidate eligible organizations and scopes. An added membership requires an authorized selection and applicable grants. A removed membership invalidates its context and protected results. |

## Frontend access behavior

| Surface | Expected behavior |
| --- | --- |
| Navigation, routes and dashboards | Show permitted capabilities and scoped summaries for the active experience. Recheck shared and direct destinations before displaying protected content. Dashboard personalization never expands access. |
| Records, actions and fields | Render only authorized records and fields. Show eligible actions for the current state and scope. Use permission-safe unavailable states while the current decision is unresolved. |
| Access denied | Give the user an allowed next step, such as returning to a permitted view or signing in when necessary. Keep record existence and restricted details undisclosed where access rules require it. |
| Session and scope changes | Clear or isolate affected protected information. Recheck access when retrying a denied or expired action. Apply the same behavior to cached and in-flight data across organization changes. |
| Derived and outbound data | Apply authorized scope to search results, counts, charts, map markers, notifications, previews and exports. Recheck access when retrieving an export or following a notification. Public pages receive only approved aggregates. |
| Frontend and service responsibilities | Hidden navigation and disabled controls are presentation safeguards. Trusted backend services enforce authorization for protected routes and data requests, record and field access, actions, aggregates and exports. Fixture behavior is explicitly simulated. Any development-only role switcher must be absent from production-facing builds. |

## Separation of duties

| Sensitive workflow | Foundational safeguard |
| --- | --- |
| Repair completion and approval | A person who completed the work cannot independently approve that completion. An authorized independent reviewer verifies the repair. Work-order completion alone does not verify incident resolution or close an incident. |
| Moderation and appeal review | Preserve the original decision and reason. Route appeals to an eligible independent reviewer where operationally possible. Any exception follows approved policy and is recorded. |
| Permission assignment | Require delegated authority and applicable review for sensitive grants. Prevent self-escalation and grants outside the assigner’s delegation. Preserve the actor, reason, affected scope and outcome. |
| Priority overrides | Only a separately authorized actor can override priority. Require a reason and record the prior and resulting values. Keep severity distinct and preserve critical safety precedence. |
| Incident transfers | Require authorization, a permitted destination, a recorded reason and traceable handoff. Preserve historical decisions and distinguish pending from accepted transfers. |
| Configuration approval and rollback | Validate sensitive changes and require appropriate approval before activation or rollback. Record actor, version, reason and effective scope. Preserve the policy context of historical records. |
| Aggregate publication | Require authorized review of the content and disclosure scope before release. Publish only the approved aggregate version and retain the decision history. |
| Audit access | Give purpose-specific access to authorized history and fields. Oversight and administration do not grant unrestricted access or audit editing. Audit viewing and export follow applicable access and recording policies. |

## Decisions pending approval

- Approve the proposed template scopes, responsibilities and restrictions. Confirm institutional mandates, organization relationships, jurisdiction geometry and ownership sources before operational use.
- Define granular capability grants, record and field disclosure, multiple-role conflict rules, delegated administration, exceptional access approvals and expiry or review conditions.
- Confirm invitation validity and renewal, required identity verification, authentication provider, MFA and recovery policy, session lifetimes and revocation behavior.
- Reconcile transfer handoffs, moderation appeal independence and exceptions, repair approval eligibility, policy and publication approval, audit access and export rules.
- Confirm citizen-visible fields and data, privacy processing and retention, and resolve the guest-map alignment issue. Production authorization and institutional service contracts remain integration dependencies.
