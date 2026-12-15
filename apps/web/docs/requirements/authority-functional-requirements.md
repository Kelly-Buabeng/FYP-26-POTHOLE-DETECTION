# Authority functional requirements, Part 1

**Batch 02C.1 status** — Drafted, pending detailed product-owner approval. These 52 proposed formulations derive from the approved [module scopes and ID allocations](functional-requirements.md#authority-modules) in the Blueprint v1.0 baseline and the Batch 02C.1 brief. The baseline approves the module scopes. This document proposes individual behaviors and acceptance criteria.

| Module | Stable ID range | Drafted |
| --- | --- | ---: |
| Authority authentication | `A01.01`–`A01.12` | 12 |
| Executive dashboard | `A02.01`–`A02.15` | 15 |
| Incident management | `A03.01`–`A03.25` | 25 |
| **Total** | | **52** |

Roadwatch Ghana has two authenticated web experiences, citizen and authority, alongside the informational public website. Apply the [product access rules](../../PRODUCT.md#experiences-and-access) to both interfaces and data responses. Guests may see approved public information and aggregates. Maps, individual incidents and operational maintenance information remain restricted. The draft guest-map discrepancy remains an [open alignment issue](README.md#open-product-alignment).

The [reporting taxonomy](reporting-taxonomy.md) and [incident lifecycle](../workflows/incident-lifecycle.md) govern the authority workflows. Preserve the distinction between reports, incidents and work orders. Preserve sensitive evidence, reporter privacy and the audit history of authorized decisions. Authority access combines role, organization, jurisdiction and record scope.

All capabilities are planned. Future frontend work uses synthetic data and labelled stateful mock responses to exercise authorization and workflow states. Real identity, authorization, privacy processing, AI inference, routing and institutional operations require integrated services. Backend enforcement applies to records, protected actions, aggregates and exports. No identity provider or paid service is selected in this batch.

Incident management uses contextual severity, backlog, ageing, confirmation, resolution performance and recurrence indicators where they support decisions. Apply the same effective scope to underlying records and analytics. Match aggregate indicators to authorized drilldowns with the same measure, scope and period. In fixture checks, reconcile totals with the related records and verify the same values in keyboard-accessible textual or tabular alternatives. Show freshness, data provenance and simulation status according to the [architecture direction](../architecture/overview.md#approved-direction).

## A01 — Authority authentication

### A01.01 — Dedicated authority sign-in

- **Behavior** — Provide a dedicated authority sign-in entry to the single authority application.
- **Acceptance** — An accepted authority sign-in proceeds to verification or required MFA as applicable. A citizen-only or rejected account receives no authority data or access. Authorized officers, inspectors, contractors, moderators, administrators, analysts and oversight personnel enter through the same authority application.
- **Boundary** — Use mock identity responses for frontend verification. Provider selection and production sign-in are integration dependencies.

### A01.02 — Invitation-only onboarding

- **Behavior** — Make authority onboarding available only through an institutionally issued invitation.
- **Acceptance** — A valid invitation reaches onboarding in the test service. An absent, invalid or revoked invitation cannot create authority access. The onboarding interface offers no way to self-assign a role, organization, jurisdiction or record scope.
- **Boundary** — Invitation issuance, validity and privilege assignment depend on institutional policy and backend enforcement.

### A01.03 — Accept an authority invitation

- **Behavior** — Let the intended recipient accept the invitation and see the association supplied by the issuing institution.
- **Acceptance** — An accepted response records acceptance and proceeds to the applicable verification step. A failed or unavailable response leaves the invitation unresolved and offers a recovery path. The recipient cannot alter assigned institutional privileges during acceptance.
- **Boundary** — Invitation eligibility, reuse and expiry are resolved by the identity service under approved policy.

### A01.04 — Email and identity verification

- **Behavior** — Present the verification steps and results required for an invited authority account.
- **Acceptance** — When either required verification is pending or fails, the application shows the service-provided next step and withholds protected authority data. Successful verification advances to the remaining sign-in requirements.
- **Boundary** — Verification evidence, methods and policies are open. Frontend fixtures simulate outcomes only.

### A01.05 — Required multi-factor authentication

- **Behavior** — Require completion of multi-factor authentication before entering the authority workspace.
- **Acceptance** — Successful completion of the required challenge enables authority access only if the remaining access conditions are satisfied. A failed, cancelled or expired challenge leaves the workspace and its data unavailable.
- **Boundary** — Approved factors, enrollment and recovery rules depend on the identity service and security policy.

### A01.06 — Password recovery and reset

- **Behavior** — Provide the service-supported authority account recovery and password reset flow.
- **Acceptance** — An accepted recovery request displays the approved recovery instructions. A valid reset response confirms completion. Invalid or expired responses leave the credential unchanged and provide the supported recovery path. Recovery alone does not bypass required MFA.
- **Boundary** — Credential changes and recovery verification require the approved identity integration. Exact credential policies remain open.

### A01.07 — Organization association and selection

- **Behavior** — Use service-resolved organization associations and let a user with several authorized organizations select the active context.
- **Acceptance** — An account with two authorized associations can switch between them and the displayed organization, records and actions refresh together. An unassigned organization cannot be selected or used to retrieve records.
- **Boundary** — Institutional associations and scope enforcement are backend dependencies. Selection can be exercised with scoped fixtures.

### A01.08 — Resolve roles and permissions

- **Behavior** — Use the active institutional role and action permissions resolved for the current organization and record context.
- **Acceptance** — An authorized fixture can access the relevant action. A user lacking the required permission cannot complete it, including through a direct request. Changing organization recomputes available actions using the current scope.
- **Boundary** — Final roles and action permissions require product and institutional agreement. Backend authorization applies role, organization, jurisdiction and record scope together.

### A01.09 — Resolve jurisdiction and record scope

- **Behavior** — Scope authority views and actions to the jurisdictions and records permitted in the active organization and role.
- **Acceptance** — A fixture with access to one jurisdiction or record subset receives only its authorized records and aggregates. Out-of-scope direct record requests and exports disclose no restricted data even when the role permits similar actions elsewhere.
- **Boundary** — Jurisdiction boundaries and record-scope rules depend on approved data and backend permission enforcement.

### A01.10 — Manage authority sessions and expiry

- **Behavior** — Reflect service-reported session validity across authority routes and protected actions.
- **Acceptance** — Sign-out or expiry clears protected views and prevents subsequent data access under the ended session. After sign-in, an allowed destination may be restored through A01.12. Any action interrupted by expiry requires a fresh user decision before it is sent.
- **Boundary** — Session issuance, expiry and revocation require backend enforcement and approved session policy.

### A01.11 — Handle restricted authority accounts

- **Behavior** — Respect suspension, revocation and narrower account restrictions as reported by the service.
- **Acceptance** — A revoked or suspended account receives no protected data. A restricted account sees only the remaining authorized views and actions, and a newly removed permission takes effect on subsequent protected requests without retaining restricted detail on screen.
- **Boundary** — Account restrictions and propagation are institutional and backend responsibilities. Frontend fixtures exercise representative states.

### A01.12 — Access denial and destination recovery

- **Behavior** — Explain denied access and resume an intended authority destination only after successful authentication and renewed authorization.
- **Acceptance** — An unauthenticated user sent to sign-in returns to the intended permitted destination. Missing or unauthorized destinations lead to a permitted view or access-denied state without disclosing restricted information or replaying a sensitive action.
- **Boundary** — Frontend navigation may preserve the intended destination. The backend decides access and protects records in every response.

## A02 — Executive dashboard

### A02.01 — Role-specific executive overview

- **Behavior** — Present an executive overview of operational measures and next actions appropriate to the authority user’s scope.
- **Acceptance** — Two authorized fixtures with different roles or scopes see the relevant measures and actions. Keyboard navigation reaches actionable indicators. Loading, empty, stale, partial-data and error fixtures are visibly distinct and offer recovery where applicable.
- **Boundary** — Dashboard composition uses service-resolved permissions and realistic fixtures. Role configuration and data integration remain open.

### A02.02 — Scoped operational KPI summaries

- **Behavior** — Show operational KPI summaries with the definitions and context needed to interpret them.
- **Acceptance** — For a known fixture, displayed values match scoped source records and identify their unit, period, geographic or organizational scope and denominator where applicable. Each summary shows data freshness and simulation status when relevant. Missing data is distinguishable from zero.
- **Boundary** — Metric definitions and rollup policies will be reconciled in the analytics batch. KPI targets and performance thresholds remain open.

### A02.03 — Report and unique incident volume

- **Behavior** — Show reporting volume and unique incident volume as separate measures.
- **Acceptance** — A fixture containing three reports associated with one incident displays the approved counts as three reports and one unique incident within the same active scope and period. Each label makes its counting unit clear. Reporting volume is not used as a direct measure of road quality.
- **Boundary** — Counting rules for time windows, unassociated reports and association changes depend on approved metric definitions.

### A02.04 — Incident severity distribution

- **Behavior** — Show the distribution of scoped incidents by the recorded Batch 01 severity classifications.
- **Acceptance** — Known fixture counts match the displayed severity groups. Incidents without an assessment are identifiable without treating them as minor. An accessible equivalent gives the same values and units as the visual.
- **Boundary** — Severity is distinct from priority and AI confidence. Verified assessment data and distribution rules depend on integration.

### A02.05 — Incident status distribution

- **Behavior** — Show the breakdown of scoped incidents by their applicable operational states.
- **Acceptance** — A fixture with different states produces the matching breakdown, including the applicable alternative states. Report outcomes and work-order states are excluded from incident status buckets. A textual or tabular alternative shows the same values.
- **Boundary** — Lifecycle-state definitions from Batch 01 govern the data. Final analytics grouping and mappings remain open.

### A02.06 — Unresolved incident backlog

- **Behavior** — Show the open workload under the approved unresolved-backlog definition and give users a route to act on it.
- **Acceptance** — A fixture with unresolved and closed records counts only records eligible under the supplied metric rule. Selecting the backlog indicator opens the corresponding scoped register results. Missing data is communicated separately from an empty backlog.
- **Boundary** — The backlog inclusion rule and related status treatment require analytics reconciliation.

### A02.07 — Backlog ageing

- **Behavior** — Show how long unresolved incidents have remained eligible for the backlog measure.
- **Acceptance** — Using a known reporting timestamp and fixture age definition, the displayed ages or configured groups match the fixture inputs. The view identifies the reference date, the unit and any missing age data. Drilldown preserves the age filter.
- **Boundary** — The ageing start event and group boundaries remain open. The draft sets no SLA durations or thresholds.

### A02.08 — Reporting and incident trends

- **Behavior** — Show changes in report volume and unique incident volume over time using clearly defined periods.
- **Acceptance** — For a known fixture, separate series or summaries show the expected totals per period. Gaps or partial periods are identifiable and available in an accessible equivalent. The displayed scope matches the active filters.
- **Boundary** — Aggregation dates, intervals and partial-period handling depend on the analytics contract.

### A02.09 — Geographic infrastructure distribution

- **Behavior** — Show the geographic distribution of a named infrastructure measure within the authorized area.
- **Acceptance** — A fixture with known counts by location shows the expected authorized results in the map and its accessible equivalent. The measure, period, scope and missing location data are identifiable. Reporting density carries no implied road-quality score.
- **Boundary** — Geographic boundaries and metrics depend on approved data. Map provider selection remains outside this batch.

### A02.10 — Maintenance performance summaries

- **Behavior** — Summarize permitted maintenance measures and present their operational context.
- **Acceptance** — Given a fixture with related incidents and work orders, the summary identifies the measured record type, unit, period, scope and coverage. Missing or incomplete data carries a visible qualification. The interface avoids unqualified institutional rankings.
- **Boundary** — Maintenance event definitions, eligible records and metric targets remain open.

### A02.11 — Response and resolution performance

- **Behavior** — Present response and resolution measures using distinct, identified lifecycle events and populations.
- **Acceptance** — A fixture with the supplied start and end events yields the expected values in the stated units and denominator. An incomplete incident does not appear as a verified resolution, and partial coverage is visible. The view shows no unapproved target or SLA.
- **Boundary** — Event pairs, population rules and target policies require analytics and operational reconciliation.

### A02.12 — Priority incidents and actionable exceptions

- **Behavior** — Surface priority incidents and exceptions that call for action within the user’s scope.
- **Acceptance** — An eligible critical hazard appears ahead of a minor issue whose only advantage is report volume. An authorized user can open the underlying record and see the applicable next action. Exceptions outside the active scope are absent.
- **Boundary** — Queue ordering and exception definitions depend on approved policy. No numerical scoring formula or SLA threshold is assumed.

### A02.13 — Dashboard scope filters

- **Behavior** — Let authority users filter dashboard measures by date, geography and authorized organization.
- **Acceptance** — Changing filters refreshes applicable summaries, drilldowns and export context to the same selection. An unauthorized geography or organization cannot expand access. Clearing filters restores the permitted default view.
- **Boundary** — Filter vocabulary, date basis and cross-organization visibility depend on approved service contracts.

### A02.14 — Period comparisons and drilldown

- **Behavior** — Let authority users compare eligible periods and inspect underlying permitted records.
- **Acceptance** — A comparison shows the selected periods, matching metric definitions, denominators and scope. Any material coverage difference is visible. Selecting an indicator opens the relevant authorized records with the applicable period and filter context, and an accessible control offers the same action.
- **Boundary** — Comparison rules and metric definitions remain open. Drilldowns require backend scope enforcement.

### A02.15 — Dashboard reporting and export

- **Behavior** — Let authorized users request an export of the dashboard reporting view with its analytical context.
- **Acceptance** — An accepted export matches the selected report and authorized scope and records the applied filters, period, units and data freshness or simulation status. A rejected export yields an actionable state and no restricted download.
- **Boundary** — Export formats, eligible fields and delivery depend on approved policy and services.

## A03 — Incident management

### A03.01 — Scoped incident register

- **Behavior** — List distinct incidents in the active authority scope and provide contextual indicators for triage.
- **Acceptance** — The register returns only permitted incident records. A scoped severity, backlog or ageing indicator matches the fixture records and opens the corresponding register results. Loading, empty and unavailable states are distinguishable.
- **Boundary** — The incident and analytics services must enforce the same scope. Backlog and ageing metrics follow A02 and await approved definitions.

### A03.02 — Incident search

- **Behavior** — Let authority users search permitted incidents by reference or other supported record fields.
- **Acceptance** — A known in-scope reference returns its matching incident. An out-of-scope reference yields no restricted record or metadata. An empty result offers a route to revise the search.
- **Boundary** — Searchable fields, indexing and authorization depend on the incident service.

### A03.03 — Incident filters and sorting

- **Behavior** — Let authority users narrow and order the register using permitted operational fields.
- **Acceptance** — Selecting supported filters such as category, severity or status shows only matching authorized incidents. Sorting by a supported field reorders results without changing membership. Clearing filters restores the scoped register.
- **Boundary** — Supported fields and final status mappings depend on approved operations and data contracts.

### A03.04 — Incident overview and details

- **Behavior** — Show the incident’s authorized operational summary, location, assessment, priority, current state and links to related records.
- **Acceptance** — A permitted record shows severity and priority as separate values and identifies linked reports and work orders as separate records. A recurring-issue indicator, where supported, identifies the basis for the association and opens only authorized records.
- **Boundary** — Field visibility and recurrence criteria depend on approved policy, analytics and incident services.

### A03.05 — Associated reports and unique confirmations

- **Behavior** — Show the multiple citizen reports associated with an incident and its count of unique eligible confirmations.
- **Acceptance** — A fixture with several reports and repeated confirmation by one eligible reporter shows the correct report total and counts that reporter once in confirmations. Original submissions remain separately inspectable where authorized, and access rules protect reporter identity.
- **Boundary** — Association, reporter eligibility, audit history and enforceable identity permissions require backend services.

### A03.06 — Privacy-safe evidence review

- **Behavior** — Let authorized personnel assess incident evidence within their visibility permissions.
- **Acceptance** — A reviewer without permission for unredacted material receives only an authorized processed version after privacy processing. Pending processing shows an appropriate state. A separately authorized reviewer can access the permitted original, and prohibited files and metadata are absent from responses.
- **Boundary** — Production evidence anonymization and file authorization require service enforcement. Evidence display is simulated with synthetic fixtures.

### A03.07 — Incident location and asset context

- **Behavior** — Present the permitted geographic context and associated infrastructure asset for an incident.
- **Acceptance** — Confirmed location and known asset details appear with the record. Missing or uncertain details are identified without guessing an asset association. Any map and accessible location summary show the same authorized context.
- **Boundary** — Asset relationships, geographic data and permitted precision depend on approved policy and integrated services.

### A03.08 — Acknowledge an incident

- **Behavior** — Allow authorized staff to record acknowledgement where the lifecycle permits it.
- **Acceptance** — An eligible incident displays the acknowledgement action. After service acceptance, acknowledgement appears in the incident state or history with its actor and time. A rejected request leaves the prior state in place.
- **Boundary** — Transition eligibility and role permissions require reconciliation. The service records authoritative acknowledgement.

### A03.09 — Schedule an incident assessment

- **Behavior** — Allow authorized staff to set or revise a planned assessment for an eligible incident.
- **Acceptance** — A valid schedule accepted by the service appears on the intended incident and in its history. A rejected entry or conflict gives an actionable response and preserves the last accepted schedule.
- **Boundary** — Scheduling constraints, participants and transitions depend on operational policy and service integration.

### A03.10 — Record an infrastructure assessment

- **Behavior** — Let authorized staff record observations and supporting evidence as an infrastructure assessment.
- **Acceptance** — An accepted assessment identifies the assessor, observation time and permitted evidence. The incident keeps citizen observations distinct from the authorized assessment. When a simulated AI result exists, it is labelled and does not become a verified assessment solely by being displayed.
- **Boundary** — Assessment fields and verification permissions remain open. Production AI inference and evidence storage require integration.

### A03.11 — Assess incident severity

- **Behavior** — Let authorized personnel record severity using the five Batch 01 planning levels.
- **Acceptance** — A service-accepted severity selection appears with its assessment rationale. The interface preserves the separate priority value and treats AI confidence as a distinct field. Unauthorized changes fail without altering the recorded severity.
- **Boundary** — Severity definitions are conceptual. Certified engineering thresholds, measurements and final assessment permissions are outside this draft.

### A03.12 — Assess incident priority

- **Behavior** — Let authorized staff assess response priority and review the factors supporting it.
- **Acceptance** — The priority view shows the assessment and rationale independently of severity. In a fixture contrasting a critical hazard with a minor issue that has more reports, report volume alone cannot place the minor issue first. Eligible independent confirmations can contribute to the assessment.
- **Boundary** — Use the Batch 01 priority factors. Final weighting, formulas and response targets remain open.

### A03.13 — Record authorized priority overrides

- **Behavior** — Require authorized priority overrides to include a reason and preserve their history.
- **Acceptance** — An eligible override with a reason, when accepted, displays the new priority and logs the prior value, actor, time and reason. A missing reason or denied action leaves the existing priority in place.
- **Boundary** — Override authority, required reasons and auditing depend on approved policy and backend enforcement.

### A03.14 — Assign and reassign incidents

- **Behavior** — Allow authorized staff to assign or reassign an eligible incident within the permitted scope.
- **Acceptance** — The action offers only eligible recipients. An accepted assignment updates the responsible party and history and records a reason where required for reassignment. A failed or unauthorized request leaves the existing assignment intact.
- **Boundary** — Recipient eligibility, assignment policy and routing depend on institutions and integrated workflow services.

### A03.15 — Transfer incidents between authorities

- **Behavior** — Let an authorized user request or execute an inter-authority transfer with a recorded reason.
- **Acceptance** — The interface captures the permitted destination and reason. It shows the service-reported transfer outcome and resulting ownership and access. Denied or pending transfers do not appear completed, and prior ownership remains available in the audit history where authorized.
- **Boundary** — Transfer authority, handoff steps, record access and routing need policy and service integration.

### A03.16 — Record operational notes

- **Behavior** — Let authorized staff add incident notes for the permitted operational audience.
- **Acceptance** — An accepted note shows its author and time to authorized viewers. A citizen-facing request or an unauthorized authority request does not return confidential notes. A failed save leaves the unsaved text available for correction or retry.
- **Boundary** — Note visibility, editing and retention are policy dependencies. The backend enforces disclosure restrictions.

### A03.17 — Manage incident status transitions

- **Behavior** — Let authority users perform only the transitions allowed by approved lifecycle rules for their role, scope and record.
- **Acceptance** — For a fixture with an allowed transition, acceptance updates the state and records the event and required reason. For the same record with a disallowed transition or missing required reason, the service rejects the action and the prior state remains. Report and work-order states remain independent.
- **Boundary** — Use the Batch 01 primary stages and alternative states. The exhaustive transition matrix, role permissions and reason policy remain open.

### A03.18 — Manage incident escalations

- **Behavior** — Let authorized staff escalate an eligible incident and record why it requires additional attention.
- **Acceptance** — An escalation includes a reason and applicable destination or level from the service. Acceptance updates the incident’s escalation state and history. Failure or rejection leaves the prior state in place. Any resulting priority change follows A03.13 when it is an override.
- **Boundary** — Escalation policy, routing, recipients and response timings remain open.

### A03.19 — Manage holds and resource waits

- **Behavior** — Let authorized staff distinguish and manage on-hold and awaiting-resources states under the applicable lifecycle rules.
- **Acceptance** — An accepted action records the selected state and required reason in history. The two states display distinctly in the incident and register. Returning to active handling follows the authorized transition path.
- **Boundary** — Eligibility, review timing and metrics treatment for these states depend on approved lifecycle and analytics rules.

### A03.20 — Review duplicates and merge incidents

- **Behavior** — Let authorized staff review possible duplicate incidents and merge only when evidence supports the same physical issue.
- **Acceptance** — Distinct nearby potholes remain separate. An accepted merge with a recorded reason retains original reports, evidence and audit history and supports authorized correction. Rejected or uncertain matches do not merge automatically.
- **Boundary** — Evaluate proximity, taxonomy, asset, evidence, active status and physical identity under Batch 01. Matching thresholds, authorization and correction workflows require integration.

### A03.21 — Manage temporary hazard expiry and reconfirmation

- **Behavior** — Support expiry and reconfirmation of temporary hazards under an approved policy.
- **Acceptance** — A temporary hazard fixture can be reconfirmed and its service-reported review or expiry outcome appears in the record. A permanent defect cannot expire merely because reporting stops. Expiry and reconfirmation retain authorized history.
- **Boundary** — Expiry durations, trigger criteria and role permissions remain open. Policy evaluation and state changes are service responsibilities.

### A03.22 — View linked maintenance work orders

- **Behavior** — Show the permitted work orders associated with an incident and their own operational states.
- **Acceptance** — When a work order is associated, the incident offers an authorized link and displays a separate work-order state. Completing a work order does not by itself show the incident as resolution verified or closed. Inaccessible work orders disclose no confidential details.
- **Boundary** — Work-order data and association depend on maintenance integration. Detailed work-order requirements belong to the maintenance module.

### A03.23 — Verify resolution and close incidents

- **Behavior** — Require independent authorized verification of completed repair before incident closure.
- **Acceptance** — A repair completion by itself leaves verification pending. The service accepts resolution verification only from an authorized reviewer independent of completion. Closure is available only after verified resolution and the applicable approvals. Citizen feedback alone never closes or reopens an incident.
- **Boundary** — Separation of duties is enforced by the backend. Exact approval steps and evidence requirements remain open.

### A03.24 — Incident history and audit trail

- **Behavior** — Show an authorized chronological history of incident decisions and changes.
- **Acceptance** — A fixture containing status changes, assignments, transfers, overrides, merge corrections and resolution decisions shows expected events with actor, time, outcome and available required reasons. The audience sees only authorized entries, and ordinary incident edits cannot erase the audit record.
- **Boundary** — Production audit recording, integrity, visibility and retention require backend services and policy.

### A03.25 — Scoped incident export

- **Behavior** — Let authorized staff export filtered incident data within their permitted record and field scope.
- **Acceptance** — An accepted export contains only the permitted records and fields for the applied filters. An unauthorized request or a loss of access prevents retrieving restricted data. Confidential notes, reporter identifiers and unredacted evidence are excluded unless expressly authorized by export policy.
- **Boundary** — Export fields, formats, access and audit expectations require approval and backend enforcement.

## Decisions pending reconciliation

- Approve the proposed detailed wording and acceptance criteria for A01–A03.
- Confirm the identity provider and institutional invitation, identity verification, MFA, recovery and session policies. Reconcile final roles, organizations, jurisdictions, record scope and sensitive action permissions.
- Define analytics populations, event dates, denominators, units, geography, data completeness, targets and comparison rules in the analytics documentation batch. SLA durations, performance thresholds and priority formulas remain open.
- Reconcile lifecycle transitions and permissions, engineering assessment criteria, assignment and transfer policy, evidence processing, temporary hazard expiry and reconfirmation, audit retention, and export scope.
- Preserve the outstanding guest-map alignment issue and the existing [implementation and tooling limitations](../implementation/progress.md#tooling-observations).
