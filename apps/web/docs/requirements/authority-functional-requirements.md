# Authority functional requirements, Parts 1–3

**Batch 02C.3 status** — Drafted, pending detailed product-owner approval. The Blueprint v1.0 baseline supplies the approved [module scopes and ID allocations](functional-requirements.md#authority-modules). Batches 02C.1 and 02C.2 drafted 107 entries in A01–A06, with their ID and title allocations provisionally accepted. Batch 02C.3 adds 64 proposed formulations in A07–A09. Detailed wording and acceptance criteria for all 171 entries remain pending approval.

| Module | Stable ID range | Drafted |
| --- | --- | ---: |
| Authority authentication | `A01.01`–`A01.12` | 12 |
| Executive dashboard | `A02.01`–`A02.15` | 15 |
| Incident management | `A03.01`–`A03.25` | 25 |
| Geospatial intelligence | `A04.01`–`A04.16` | 16 |
| Maintenance management | `A05.01`–`A05.24` | 24 |
| Infrastructure asset management | `A06.01`–`A06.15` | 15 |
| Resource management | `A07.01`–`A07.14` | 14 |
| Analytics and infrastructure intelligence | `A08.01`–`A08.30` | 30 |
| Moderation and verification | `A09.01`–`A09.20` | 20 |
| **Total** | | **171** |

Roadwatch Ghana has two authenticated web experiences, citizen and authority, alongside the informational public website. Apply the [product access rules](../../PRODUCT.md#experiences-and-access) to both interfaces and data responses. Guests may see approved public information and aggregates. Maps, individual incidents and operational maintenance information remain restricted. The draft guest-map discrepancy remains an [open alignment issue](README.md#open-product-alignment).

The [reporting taxonomy](reporting-taxonomy.md) and [incident lifecycle](../workflows/incident-lifecycle.md) govern the authority workflows. Preserve the distinction between reports, incidents and work orders. Preserve sensitive evidence, reporter privacy and the audit history of authorized decisions. Authority access combines role, organization, jurisdiction and record scope.

All capabilities are planned. Future frontend work uses synthetic data and labelled stateful mock responses to exercise authorization and workflow states. Real identity, authorization, privacy processing, AI inference, routing and institutional operations require integrated services. Backend enforcement applies to records, protected actions, aggregates and exports. No identity provider or paid service is selected in this batch.

Incident management uses contextual severity, backlog, ageing, confirmation, resolution performance and recurrence indicators where they support decisions. Apply the same effective scope to underlying records and analytics. Match aggregate indicators to authorized drilldowns with the same measure, scope and period. In fixture checks, reconcile totals with the related records and verify the same values in keyboard-accessible textual or tabular alternatives. Show freshness, data provenance and simulation status according to the [architecture direction](../architecture/overview.md#approved-direction).

Geospatial, maintenance and asset views place contextual analytics alongside the operational decisions they support. Use consistent definitions, units, periods and denominators across indicators and their drilldowns. Identify observed data, estimates, simulations and predictions, and show freshness and coverage. In responsive web views, keep accessible alternatives and meaningful loading, empty, stale, partial-data and error states. Use realistic, scoped service fixtures for future frontend validation. Authoritative road, maintenance and asset records require integrated services.

Resource views and moderation queues retain contextual analytics in the single authority application. The infrastructure intelligence centre supports cross-module investigation under the same scope as the underlying records. Use synthetic, permission-scoped service fixtures to exercise access, responsive interaction and recoverable states. Filter controls and accessible data alternatives can work in the frontend with fixtures. Real source data, authorization, inference, forecasts, recommendations, anonymization, workflow decisions and audit enforcement require integration. Label forecasts and recommendations as simulated until validated services are integrated.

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

## A04 — Geospatial intelligence

### A04.01 — Scoped authority infrastructure map

- **Behavior** — Provide an interactive infrastructure map for the current role, organization, jurisdiction and record scope.
- **Acceptance** — Changing to another authorized organization updates map features and counts together. An out-of-scope record is absent from the map, lookup results and data responses. The map identifies its data sources, attribution and freshness.
- **Boundary** — Use scope-aware synthetic fixtures. Spatial requests and geographic precision require backend enforcement. Tile and map data providers remain open.

### A04.02 — Administrative and jurisdiction boundaries

- **Behavior** — Display administrative areas and operational jurisdictions as separately identifiable geographic boundaries.
- **Acceptance** — With overlapping jurisdictions in a fixture, selecting the overlap identifies each authorized boundary and its source. A boundary overlap implies neither institutional precedence nor asset ownership. Uncertain or outdated boundaries are labelled.
- **Boundary** — Institutional boundary data, effective dates and any approved precedence rules require reconciliation.

### A04.03 — Road network and road sections

- **Behavior** — Show the authorized road network and identifiable road sections from their supplied geometry.
- **Acceptance** — Selecting a segment displays its road and section information where known. Missing or uncertain geometry is identifiable. Attribution and source freshness are visible, including when fixture geometry is simulated.
- **Boundary** — Authoritative road network data, section identifiers and coverage are integration dependencies.

### A04.04 — Infrastructure asset map

- **Behavior** — Show permitted infrastructure assets with their supplied locations and relevant operational context.
- **Acceptance** — Selecting an authorized asset identifies its asset reference and class and opens its permitted record. Unknown ownership or approximate location is indicated. Restricted records and coordinates are absent from the response.
- **Boundary** — Asset inventory, geographic precision and field access depend on the asset and spatial services.

### A04.05 — Geographic incident search

- **Behavior** — Let authority staff search and navigate to permitted incidents by location, road or incident reference.
- **Acceptance** — A known in-scope fixture takes the user to the matching record or area and exposes the corresponding accessible result. An out-of-scope incident produces no restricted data. An empty result can be revised.
- **Boundary** — Searchable geography, indexing and authorization depend on approved datasets and services.

### A04.06 — Category and severity map filters

- **Behavior** — Let authority staff filter incidents by approved taxonomy categories and recorded severity.
- **Acceptance** — With both filters selected, the map, accessible results and relevant counts show matching permitted incidents. Missing severity is distinct from minor severity. Clearing the filters restores results in the active scope.
- **Boundary** — Use Batch 01 taxonomy and severity data. The map filter does not derive severity from priority or AI confidence.

### A04.07 — Configurable map layers

- **Behavior** — Let authorized users control the visibility of available geographic layers.
- **Acceptance** — Toggling a layer updates the map and its legend without changing unrelated layers. Keyboard controls support the same actions. Unavailable and restricted layers cannot return protected data.
- **Boundary** — Visibility is frontend behavior. Layer catalogues, source attribution and institutional configuration permissions require approved contracts.

### A04.08 — Marker clustering and geographic aggregation

- **Behavior** — Aggregate authorized map features by zoom or configured geography while preserving their counting unit.
- **Acceptance** — Cluster totals reconcile with scoped, filtered fixture records using the chosen measure. Zooming or selecting an aggregate reveals permitted underlying records or a narrower group. The legend identifies what is counted.
- **Boundary** — Clustering may use frontend logic or a service. Geographic grouping, scale and any disclosure limits need approved definitions.

### A04.09 — Infrastructure hotspot analysis

- **Behavior** — Identify geographic concentrations for a named operational measure and provide access to the records behind them.
- **Acceptance** — A known fixture produces the expected hotspot group under its configured measure and period. The view labels the method and limitations, offers an accessible equivalent, and opens only the authorized records behind it.
- **Boundary** — Hotspot methods, minimum data and meaningful comparison rules require analytics reconciliation.

### A04.10 — Incident density visualization

- **Behavior** — Show the density of distinct incidents over an identified area and period, separate from report activity.
- **Acceptance** — Multiple reports for one incident count once in the distinct-incident fixture. Switching to report activity, if enabled, changes the measure and legend. The view communicates the spatial basis and does not imply road condition from either density measure.
- **Boundary** — Denominators, periods and spatial methods require analytics approval.

### A04.11 — Road condition visualization

- **Behavior** — Display condition information with its observation or analysis provenance.
- **Acceptance** — An observed segment, an estimate, a simulation and a prediction are labelled distinctly when supplied. Each shows its source and date and any relevant limitations or uncertainty. Missing condition data is identifiable and cannot inherit a rating from reporting density.
- **Boundary** — Condition sources and approved models remain dependencies. Simulations cannot stand in for verified engineering assessments.

### A04.12 — Historical geographic comparisons

- **Behavior** — Compare permitted geographic measures across areas or periods using identifiable source versions.
- **Acceptance** — The comparison records the same measure and units on both sides and flags changes in boundary, source or coverage that limit comparability. Keyboard users can read the values without interacting with the map.
- **Boundary** — Historical coverage, dataset versions, geographic comparability and metric definitions require service data and approval.

### A04.13 — Maintenance activity map

- **Behavior** — Show the geographic context of authorized planned and completed maintenance activity.
- **Acceptance** — Selecting a displayed activity opens the permitted maintenance record. Its work-order state is distinguishable from the associated incident state. Unavailable or stale location data is identified.
- **Boundary** — Work order locations, scope and status data depend on maintenance services.

### A04.14 — Geographic measurement and context

- **Behavior** — Let users measure distance or area on permitted geography and interpret the result in context.
- **Acceptance** — A known geometry fixture yields the expected result in the stated unit under the configured method. The interface conveys relevant source accuracy and limitations and offers the result as text. Restricted coordinates are not exposed through the measurement interface.
- **Boundary** — Coordinate and measurement methods require validation against known inputs. Results are planning aids and do not establish survey-grade accuracy.

### A04.15 — Geographic record drilldown

- **Behavior** — Let authorized users open the records behind map features or geographic indicators.
- **Acceptance** — Selecting a fixture aggregate opens the underlying permitted records with matching measure, filters, geography and period. An expired permission prevents disclosure on drilldown even if the map had previously shown a feature.
- **Boundary** — Spatial and record queries must share effective access rules. Backend authorization applies at each drilldown.

### A04.16 — Accessible map alternatives and recovery

- **Behavior** — Provide non-map exploration and recovery across data and map states.
- **Acceptance** — A keyboard and screen-reader user can search, filter and open permitted records through an equivalent list or table. Loading, empty, stale, partial-data and error fixtures are distinguishable. A failed map load leaves an accessible alternative and retry without losing active filters.
- **Boundary** — Use scoped fixtures to test equivalent results and failure states. Responsive delivery and constrained-network behavior are frontend concerns.

## A05 — Maintenance management

### A05.01 — Maintenance operations overview

- **Behavior** — Summarize authorized workload and work needing action.
- **Acceptance** — A fixture with assigned, overdue and held work generates the expected scoped summaries under its configured definitions. An actionable indicator opens matching work orders. Missing or stale data is distinguished from no work.
- **Boundary** — Metric definitions and deadline policy remain open. Overview data depends on the maintenance and analytics services.

### A05.02 — Work order register

- **Behavior** — List distinct work orders in the active authority scope.
- **Acceptance** — A known fixture shows each authorized order once with its own reference and state. Filtering and sorting apply to these work orders, including where several share an incident. Out-of-scope orders are absent from results.
- **Boundary** — Backend scope and work-order fields require approved contracts.

### A05.03 — Create a work order

- **Behavior** — Allow authorized staff to create a work order for an eligible maintenance purpose.
- **Acceptance** — Valid input accepted by the service produces a work-order reference and appears in the register. Rejected validation preserves correctable input without creating an order. The service can accept an eligible order originating from an approved plan without a citizen report.
- **Boundary** — Creation fields, permissions and eligible origins are policy and service dependencies.

### A05.04 — Link incidents and work orders

- **Behavior** — Associate incidents and work orders many-to-many where operational policy permits.
- **Acceptance** — A fixture supports two orders for one incident and two incidents for one order. Linking or removing a permitted association changes only that relationship and keeps both record IDs and their independent states. Denied links preserve existing relationships.
- **Boundary** — Link eligibility, sensitive-change reasons and authoritative relationship history depend on approved policy and services.

### A05.05 — Work order details and history

- **Behavior** — Show work-order information and the authorized record of changes.
- **Acceptance** — The work-order detail presents its reference, state, schedule and related eligible records. History identifies accepted changes with actor, time and required reason where available. Linked incident states are displayed separately.
- **Boundary** — Field visibility, audit retention and authoritative history depend on backend enforcement.

### A05.06 — Preventive maintenance planning

- **Behavior** — Let authorized staff plan preventive work based on inspections, asset deterioration or approved maintenance plans.
- **Acceptance** — An eligible inspection, asset deterioration record or approved plan can supply a preventive work origin without a citizen report. An accepted plan preserves its source and scope and appears in the maintenance view.
- **Boundary** — Planning criteria, frequency and approvals require institutional policy. The draft sets no engineering thresholds.

### A05.07 — Corrective maintenance planning

- **Behavior** — Let authorized staff plan corrective work for an identified defect.
- **Acceptance** — An accepted plan links to the applicable authorized defect or asset and shows its proposed work scope. Rejecting or revising the plan does not mark the defect resolved.
- **Boundary** — Repair methods, scheduling constraints and approvals require approved engineering and operational guidance.

### A05.08 — Emergency maintenance planning

- **Behavior** — Let authorized staff record and coordinate urgent maintenance needs.
- **Acceptance** — An eligible urgent fixture displays an emergency maintenance planning path. An accepted plan captures the reason and authorized next action. An unavailable AI assessment alone does not block handling of a critical hazard.
- **Boundary** — Urgent routing, dispatch responsibilities and escalation authority depend on institutional policy. The workflow does not provide emergency dispatch.

### A05.09 — Maintenance schedule and calendar

- **Behavior** — Display and manage authorized maintenance schedules using a calendar and an accessible equivalent.
- **Acceptance** — An accepted schedule appears for the correct work order and period in both calendar and list views. A reported conflict preserves the last accepted schedule and shows a path to resolve it.
- **Boundary** — Scheduling rules, resource availability and time interpretation require maintenance service contracts.

### A05.10 — Schedule inspections

- **Behavior** — Let authorized staff schedule an inspection for an eligible asset, incident or work order.
- **Acceptance** — An accepted inspection schedule shows the intended record, date and authorized assignee where supplied. A rejected reschedule retains the prior appointment and explains the issue.
- **Boundary** — Eligibility, schedule conflicts and inspection assignment permissions remain open.

### A05.11 — Record inspection findings

- **Behavior** — Let authorized inspectors record execution and findings for an eligible inspection.
- **Acceptance** — An accepted inspection records when it occurred, its assessor, findings and permitted evidence. Incomplete or rejected submission remains distinguishable from a completed inspection. Findings alone do not verify repair completion.
- **Boundary** — Inspection form standards, evidence policy and assessor permissions require approval.

### A05.12 — Assign maintenance teams

- **Behavior** — Let authorized staff assign or reassign an eligible maintenance team to a work order.
- **Acceptance** — The interface offers only eligible teams. A service-accepted reassignment updates the work order and logs the actor, time and reason. Rejection retains the existing assignment.
- **Boundary** — Team eligibility, workload constraints and assignment permissions depend on institutional resource services.

### A05.13 — Assign contractors

- **Behavior** — Let authorized staff associate an eligible contractor with a work order.
- **Acceptance** — Only permitted contractor records are available to assign. An accepted change updates the order and records the required reason for reassignment. Rejection leaves the prior assignment intact.
- **Boundary** — Contractor identity and authorization require resource integration. Procurement and contractor payment workflows are outside this scope.

### A05.14 — Allocate equipment and materials

- **Behavior** — Let authorized staff record operational allocations of equipment and materials for work orders.
- **Acceptance** — An accepted allocation shows the selected resource, amount or unit where relevant, and associated work order. A service-reported availability conflict preserves the last accepted allocation and gives a correction path.
- **Boundary** — Inventory, availability rules and resource reservations require integration. This supports operational planning and monitoring.

### A05.15 — Work order priority and dependencies

- **Behavior** — Let authorized staff record work-order priority and identify dependencies affecting execution.
- **Acceptance** — A fixture order with an incomplete prerequisite shows the blocking dependency. Work-order priority is distinguishable from incident priority and severity. A permitted sensitive override requires a recorded reason and leaves an audit event after acceptance.
- **Boundary** — Dependency rules, override permissions and priority policy require reconciliation. No scoring formula or SLA duration is prescribed.

### A05.16 — Track maintenance progress

- **Behavior** — Show the authorized progress of work orders using their approved state information.
- **Acceptance** — An accepted work update changes the work-order progress and history. Related incident status remains independent, and completed work is identifiable as awaiting verification when applicable.
- **Boundary** — Progress definitions, transitions and permissions depend on maintenance services.

### A05.17 — Record delays, holds and rescheduling

- **Behavior** — Let authorized staff record operational delays, holds, reschedules or cancellations with reasons.
- **Acceptance** — An accepted change displays the updated state or schedule and records its reason, actor and time. A missing reason or rejected change leaves the last accepted state and schedule intact.
- **Boundary** — Permitted transitions, cancellation policy and required reviews need institutional approval and service enforcement.

### A05.18 — Estimate maintenance costs

- **Behavior** — Let authorized staff enter and review work-order cost estimates for planning.
- **Acceptance** — An accepted estimate shows the amount, currency and estimate basis supplied by the service. Revising it preserves the relevant history and leaves actual expenditure separate.
- **Boundary** — Estimate categories, permissions and currency handling require approved contracts. This does not establish an accounting system.

### A05.19 — Record actual maintenance expenditure

- **Behavior** — Let authorized staff record actual work expenditure for operational monitoring.
- **Acceptance** — An accepted entry appears as actual expenditure with its amount, currency and work-order reference. It can be compared to an estimate without overwriting it. A rejected entry leaves totals unchanged.
- **Boundary** — Financial data authority, expense categories and review requirements remain open. General accounting and payments are outside the scope.

### A05.20 — Before-and-after repair evidence

- **Behavior** — Associate authorized pre-repair and post-repair evidence with the work order.
- **Acceptance** — Accepted attachments retain their before or after context. A failed attachment can be retried without removing accepted evidence. Viewers without unredacted access receive only the permitted version after privacy processing.
- **Boundary** — Evidence capture, storage, processing and file permissions depend on approved policy and services.

### A05.21 — Submit work completion

- **Behavior** — Let authorized staff submit a work completion record for verification.
- **Acceptance** — A valid accepted submission identifies the work order, completion time and required supporting evidence. The work order shows the service-reported completion state, while any linked incident remains unverified until authorized review.
- **Boundary** — Completion evidence rules and workflow transitions are open. Service acceptance controls the recorded state.

### A05.22 — Independent repair verification and approval

- **Behavior** — Require an authorized reviewer independent of repair completion to verify and approve repair outcomes.
- **Acceptance** — A fixture rejects approval by the person who submitted completion. An eligible independent reviewer can accept or return work for follow-up, and the decision and reason appear in history. Incident resolution changes only through the applicable A03.23 path.
- **Boundary** — Backend enforcement is required for separation of duties. Reviewer roles, evidence checks and decision policy remain open.

### A05.23 — Maintenance performance analytics

- **Behavior** — Give staff scoped measures for completion rates, overdue work, workload, repair duration, expenditure, recurring defects and maintenance effectiveness.
- **Acceptance** — For known fixtures the measures reconcile with authorized work, incident and expenditure records. The view identifies measures, periods, denominators, units, freshness and omissions. It separates estimates from actuals and provides accessible drilldown into eligible records.
- **Boundary** — Detailed definitions, effectiveness measures and deadline rules require analytics reconciliation. No approved targets or accounting treatment are assumed.

### A05.24 — Maintenance history and reporting

- **Behavior** — Provide authorized maintenance history and reporting by work order, asset, location or period where supported.
- **Acceptance** — A fixture report matches the active scope and accepted maintenance events and identifies its filters and coverage. Missing history is distinguishable from no maintenance. Exports omit restricted records and fields.
- **Boundary** — History retention, reporting fields and export delivery depend on policy and maintenance services.

## A06 — Infrastructure asset management

### A06.01 — Scoped infrastructure asset register

- **Behavior** — List infrastructure assets that the authority user is permitted to view.
- **Acceptance** — Fixtures for roads, road sections, bridges, drains, signals, signs, lighting and pedestrian assets appear under their supplied classes. Authorized records remain discoverable when ownership or historical data is incomplete. Assets outside the effective scope are absent.
- **Boundary** — Class coverage and effective access depend on approved asset inventory and authorization services.

### A06.02 — Create and update asset records

- **Behavior** — Let authorized users create assets or update fields they may maintain.
- **Acceptance** — A valid accepted creation appears once in the register. An accepted edit updates the eligible fields and history. A denied or rejected change leaves the previous record intact and identifies what needs correction when permitted.
- **Boundary** — Creation permissions, editable fields, assignment of IDs and history enforcement depend on the asset service.

### A06.03 — Asset identification and classification

- **Behavior** — Identify assets by their own reference and supported infrastructure classification.
- **Acceptance** — An asset and a linked incident or report display distinct references. An asset classified under an approved fixture class is discoverable by that class. Incomplete classification is identified without substituting a report category for the asset class.
- **Boundary** — Asset classification standards and identifier governance await approval. The reporting taxonomy remains applicable to reported issues.

### A06.04 — Asset location and road section

- **Behavior** — Record and display the permitted asset location and any supported road or road section association.
- **Acceptance** — An accepted location change shows the updated position and linked section with source or confidence where available. An absent or uncertain association is identifiable. Unauthorized geographic detail is absent from responses.
- **Boundary** — Road network sources, coverage, spatial matching and geographic precision depend on approved datasets and policies.

### A06.05 — Asset ownership and jurisdiction

- **Behavior** — Represent confirmed and uncertain asset ownership alongside relevant authorized jurisdictions.
- **Acceptance** — An overlap fixture shows each applicable authorized jurisdiction and an unresolved owner when ownership is unknown. Changing the ownership record requires an authorized decision and retains its source or audit history.
- **Boundary** — Official ownership sources, jurisdiction boundaries and institutional precedence remain open. The interface does not infer authority from an overlap.

### A06.06 — Asset details and supporting documents

- **Behavior** — Provide an authorized asset detail view with associated technical or operational documents.
- **Acceptance** — A permitted user can see the correct asset identity, available information and approved documents. Unavailable documents are distinguishable from missing asset fields. Restricted files and links are absent from unauthorized responses.
- **Boundary** — Document retention, access and delivery require approved policies and storage services.

### A06.07 — Asset condition assessment

- **Behavior** — Let authorized assessors review or record an asset condition assessment with provenance.
- **Acceptance** — An accepted assessment shows its source, assessment date, assessor where permitted, and relevant limitations or uncertainty. A simulated or estimated score is visibly distinguished from an authorized observed assessment and cannot be presented as verified engineering evidence.
- **Boundary** — Assessment standards, score interpretation, permissions and engineering verification require approval and integration.

### A06.08 — Historical asset condition records

- **Behavior** — Show authorized condition observations over time and preserve previous assessments.
- **Acceptance** — A newer accepted assessment leaves earlier records accessible where permitted. The history identifies source, assessment date and gaps or limitations. An absence of earlier data is identifiable and does not imply good condition.
- **Boundary** — Historical datasets and retention are service dependencies. Comparability across methods requires approved rules.

### A06.09 — Asset incidents and recurring defects

- **Behavior** — Show permitted incidents associated with an asset and indicate recurring defects using the approved basis.
- **Acceptance** — Several reports on one incident appear as one associated incident. A recurrence fixture shows the records behind the indicator and their applicable period. Distinct defects are not automatically merged simply because they share an asset.
- **Boundary** — Association and recurrence methods require approval. Follow Batch 01 duplicate and unique confirmation rules.

### A06.10 — Asset inspection history

- **Behavior** — Show authorized inspections associated with an infrastructure asset.
- **Acceptance** — The view distinguishes scheduled inspections from completed inspections and links to available permitted findings. Gaps in the record are apparent, and unauthorized findings are absent.
- **Boundary** — Inspection history and access depend on maintenance and asset service contracts.

### A06.11 — Asset maintenance and repair history

- **Behavior** — Show authorized work and repair history for an asset, including verification state where available.
- **Acceptance** — Linked work orders retain their own identities and states. Where present, the view distinguishes reported work completion from independent approval and verified incident resolution. Incomplete records are identified.
- **Boundary** — Maintenance history, verification outcomes and asset associations depend on integrated services.

### A06.12 — Monitor asset deterioration

- **Behavior** — Show condition changes that may warrant authorized review or preventive planning.
- **Acceptance** — A time-series fixture labels observations, estimates, simulations and predictions according to their provenance. A gap or noncomparable assessment is flagged rather than interpreted as a condition change. An authorized user can inspect the supporting records.
- **Boundary** — Deterioration models, warning criteria and thresholds require reconciliation. No replacement trigger is assigned by this requirement.

### A06.13 — Asset lifecycle status

- **Behavior** — Show the approved lifecycle status of an asset separately from condition and associated incident states.
- **Acceptance** — A known lifecycle state appears with its source or effective date where available. An authorized accepted change updates the status and history without changing incident states. An unknown state is distinct from a known active state.
- **Boundary** — Lifecycle vocabulary, allowed transitions and update permissions await institutional approval.

### A06.14 — Asset condition and maintenance analytics

- **Behavior** — Summarize scoped asset condition and maintenance history and enable drilldown into supporting records.
- **Acceptance** — Fixture totals match permitted assets, inspections, incidents and maintenance records. Measures show source, freshness, units, period and limitations. Missing history and simulated scores remain identifiable, and authorized drilldown and an accessible equivalent present consistent results.
- **Boundary** — Metric definitions, asset scoring and replacement policy remain open. Calculations and record access require validated integration.

### A06.15 — Asset search, filters and scoped export

- **Behavior** — Let users find authorized assets and export eligible results using the same active filters.
- **Acceptance** — A search filtered by supported fields returns the expected asset subset. An accepted export contains only matching permitted records and fields and identifies its filters. An unauthorized asset or field is absent from both outputs.
- **Boundary** — Search fields, export formats and authorization require approved service contracts.

## A07 — Resource management

### A07.01 — Resource management overview

- **Behavior** — Summarize authorized personnel, team, contractor, equipment and material capacity for operational planning.
- **Acceptance** — A fixture with a material shortage, overlapping equipment bookings and uneven team assignments shows each issue in its relevant scope. Each indicator opens the permitted records behind it. Unknown availability is distinguishable from zero capacity.
- **Boundary** — Use scoped fixtures. Resource availability and constraint definitions require approved contracts.

### A07.02 — Personnel register

- **Behavior** — Provide a register of personnel eligible to support maintenance and inspections.
- **Acceptance** — The register shows permitted identity, team association and operational availability fields. An out-of-scope staff record returns no personal details, and missing availability remains distinguishable from unavailable.
- **Boundary** — Personnel fields and permissions need approved policy and source data. The register does not cover payroll or employee surveillance.

### A07.03 — Manage maintenance teams

- **Behavior** — Let authorized staff manage team composition for operational assignments.
- **Acceptance** — An accepted team membership change updates eligible assignments and history. A denied or conflicting change preserves the previous roster and reports the issue. Historical work keeps its original team attribution.
- **Boundary** — Membership eligibility and assignment conflict rules require organizational and resource services.

### A07.04 — Contractor register

- **Behavior** — List contractors available for authorized operational work.
- **Acceptance** — The register shows permitted contractors, their supported services and relevant availability status. Ineligible or out-of-scope records are not selectable for assignment.
- **Boundary** — Eligibility and institutional contractor data require integration. Procurement and payment workflows are outside this scope.

### A07.05 — Contractor assignments and performance

- **Behavior** — Show contractor work assignments and contextual performance measures from authorized maintenance records.
- **Acceptance** — An authorized user can inspect a contractor’s eligible assignments and associated completion or timing measures with their period and coverage. Incomplete records are visible as such. Unsupported rankings and individual staff tracking are absent.
- **Boundary** — Reuse A05.13 for assigning contractors. Metric definitions and source coverage require reconciliation.

### A07.06 — Equipment inventory

- **Behavior** — Show authorized equipment records, operational status and relevant allocation information.
- **Acceptance** — A known inventory fixture presents the correct equipment reference, type, status and owning organization where known. An unknown equipment state is visibly distinct from available.
- **Boundary** — Equipment identifiers, operational fields and inventory ownership depend on the resource service.

### A07.07 — Equipment availability and allocation

- **Behavior** — Show when equipment is available and let authorized staff reserve it through the operational allocation flow.
- **Acceptance** — An overlap fixture shows the scheduling conflict before confirming a second booking. A service-accepted reservation appears in equipment and work-order views. Rejected allocations leave the prior reservation intact.
- **Boundary** — Reuse A05.14. Conflict rules, reservation enforcement and availability data depend on services.

### A07.08 — Material inventory

- **Behavior** — Show authorized material stock by location and relevant unit.
- **Acceptance** — The inventory shows a known quantity in its supplied unit and separates stock on hand from quantities allocated where available. Missing or stale stock records are marked so they are not read as zero.
- **Boundary** — Stock source, freshness, units and location access depend on the inventory service.

### A07.09 — Material allocation and consumption

- **Behavior** — Let authorized staff associate material allocations and actual consumption with maintenance work.
- **Acceptance** — An accepted allocation and a later consumption entry remain distinct on the work order. A shortage or rejected entry leaves confirmed stock unchanged and provides a correction path.
- **Boundary** — Reuse A05.14. Stock reconciliation, unit conversions and corrections require approved service rules.

### A07.10 — Resource capacity and availability

- **Behavior** — Show available and committed capacity over an authorized planning period.
- **Acceptance** — A fixture shows the difference between supported capacity and existing commitments and highlights a constraint when demand exceeds available capacity. Missing capacity data is not treated as either spare capacity or a shortage.
- **Boundary** — Capacity units, availability rules and planning periods require approved definitions.

### A07.11 — Team workload distribution

- **Behavior** — Show work assignments across authorized teams so staff can identify workload imbalances.
- **Acceptance** — A fixture reconciles team assignments with eligible work orders and shows the chosen workload measure and period. Selecting a team opens permitted assignments. The view provides no individual surveillance or unsupported personnel ranking.
- **Boundary** — Workload definitions, personnel visibility and allocation thresholds require approval.

### A07.12 — Resource utilization analytics

- **Behavior** — Summarize resource use against available capacity within the user’s operational scope.
- **Acceptance** — A known fixture yields the expected use and capacity values for the same period and unit. The presentation identifies the denominator and marks unavailable or zero capacity explicitly. Drilldown excludes restricted records.
- **Boundary** — Utilization formulas, eligibility and capacity definitions will be reconciled in Batch 06.

### A07.13 — Resource costs and expenditure analysis

- **Behavior** — Show estimated, allocated and actual resource expenditure for operational planning and monitoring with GHS as the default currency.
- **Acceptance** — A fixture displays estimates, allocations and actual expenditure as separate values with their period, scope and currency. Comparisons use compatible amounts and flag missing data. The view does not post accounts or initiate payments.
- **Boundary** — Financial source data and category definitions require integration. Payroll, procurement, accounting, contractor payments and banking remain outside this scope.

### A07.14 — Resource history and scoped reporting

- **Behavior** — Show resource changes and allocations over time and allow authorized reporting on them.
- **Acceptance** — A selected period returns the expected permitted allocation and history events. An export matches the filters and strips restricted records and fields. Unknown or incomplete history is identifiable.
- **Boundary** — History retention, audit fields and export permissions require backend enforcement.

## A08 — Analytics and infrastructure intelligence

### A08.01 — Infrastructure intelligence centre

- **Behavior** — Provide a dedicated centre for descriptive, diagnostic, predictive and prescriptive analysis within the authority application.
- **Acceptance** — An authorized user can reach the appropriate analysis from the centre and related context from an operational module such as incidents or maintenance. Restricted records and forecasts outside the user’s scope remain inaccessible.
- **Boundary** — Use shared metric definitions and scoped service contracts. The intelligence centre complements analytics in operational modules.

### A08.02 — Global analytics filters and geographic scope

- **Behavior** — Let users apply shared authorized organization, jurisdiction, geography and other supported filters across analytical views.
- **Acceptance** — Applying a fixture filter updates relevant indicators, drilldowns and exports to the same scope. An unauthorized geography or organization cannot widen results. Views identify a filter that does not apply to a metric.
- **Boundary** — Filter vocabulary and authorization require approved contracts and backend enforcement.

### A08.03 — Analytical date ranges and comparisons

- **Behavior** — Compare metrics across selected current and reference periods with comparable coverage.
- **Acceptance** — The view shows both periods, period basis and units. A known fixture returns the expected values for each window. Unequal windows or partial coverage are flagged explicitly before interpretation.
- **Boundary** — Period rules, comparison definitions and relevant event timestamps will be reconciled in Batch 06.

### A08.04 — Metric definitions and data provenance

- **Behavior** — Explain how each analytical metric is defined and where its values come from.
- **Acceptance** — A displayed metric identifies its counting unit, applicable denominator, filters, source and freshness. Observed, estimated, simulated and predicted result types are identified wherever present.
- **Boundary** — Authoritative metric definitions, calculations and visualization standards will be reconciled in Batch 06.

### A08.05 — Citizen report volume analysis

- **Behavior** — Show volume and trends for individual citizen submissions within the selected scope.
- **Acceptance** — A fixture with multiple reports attached to one incident counts each eligible report once. The measure shows the selected period and report population and does not present reporting volume as road quality.
- **Boundary** — Report inclusion rules, treatment of withdrawn or rejected submissions and event dates require Batch 06 reconciliation.

### A08.06 — Unique incident volume analysis

- **Behavior** — Show the number and trend of distinct infrastructure incidents independently of report volume.
- **Acceptance** — A fixture with three eligible submissions associated with one incident returns one distinct incident. Changes due to approved merges follow the supplied analytical rule and remain explainable through authorized drilldown.
- **Boundary** — Incident identity and merge history come from services. Date and merge treatment in metrics remain open.

### A08.07 — Category and severity analysis

- **Behavior** — Analyze authorized incidents by approved taxonomy and assessed severity.
- **Acceptance** — Category and severity groups match a known fixture. Unassessed incidents are visible separately and AI confidence does not replace severity. Historical category assignments are preserved under the applicable version rule.
- **Boundary** — Metric grouping and taxonomy version treatment require Batch 06 reconciliation.

### A08.08 — Incident status and backlog analysis

- **Behavior** — Show incident state distribution and the unresolved workload in context.
- **Acceptance** — The breakdown counts records by incident state. Selecting a backlog group opens matching permitted records with the same period and filters. Unknown states and incomplete data are visible.
- **Boundary** — Reuse A02.05 and A02.06 definitions when approved. State grouping and backlog inclusion rules remain open.

### A08.09 — Backlog ageing analysis

- **Behavior** — Show the time unresolved for the eligible incident backlog.
- **Acceptance** — Using a declared fixture age start event and reference date, values and groups match known records. Missing dates are shown separately and drilldown preserves the ageing definition.
- **Boundary** — Age start, group boundaries and time conventions require Batch 06 reconciliation. No SLA duration is assumed.

### A08.10 — Geographic distribution and hotspot analysis

- **Behavior** — Show where a named infrastructure measure is concentrated across permitted geographies.
- **Acceptance** — Fixture totals reconcile with authorized records. The display identifies measure, area, period, method and any unavailable location data, with an equivalent accessible view. A hotspot does not imply a road-condition rating or establish a cause.
- **Boundary** — Reuse A04 geographic services and analytics definitions. Approved spatial methods remain open.

### A08.11 — Road and asset condition analysis

- **Behavior** — Analyze permitted condition observations and other condition data with their sources and limitations.
- **Acceptance** — A comparison identifies observed, estimated, simulated and predicted data separately. Missing or outdated assessments remain visible. Categories of reporting activity are not used as verified condition measures.
- **Boundary** — Condition data and engineering interpretations require approved sources and validated models.

### A08.12 — Recurring infrastructure defect analysis

- **Behavior** — Show repeated defects using the approved relationship to an asset, road section or location.
- **Acceptance** — A fixture using an authorized recurrence rule shows the related records and period. Multiple reports for one incident do not automatically create a recurrence, and distinct physical defects are not merged to produce the metric.
- **Boundary** — Recurrence rules and historical matching require Batch 06 reconciliation and service integration.

### A08.13 — Response and acknowledgement performance

- **Behavior** — Measure elapsed time to defined response and acknowledgement events for the eligible population.
- **Acceptance** — A fixture with known event pairs and a missing acknowledgement yields the expected intervals and clearly identifies missing coverage. The measure states its start and end events, units and population.
- **Boundary** — Event definitions and populations require Batch 06 reconciliation. No approved target or service duration is assumed.

### A08.14 — Resolution time analysis

- **Behavior** — Analyze time to the approved resolution event without treating work completion as verified incident resolution.
- **Acceptance** — A fixture that records completion before independent resolution verification uses the supplied verified-resolution event when required by the metric. Unresolved and missing-data cases remain identifiable.
- **Boundary** — Resolution date, reopening treatment, population and time conventions require reconciliation.

### A08.15 — Maintenance completion and overdue work analysis

- **Behavior** — Analyze completed and overdue work under the selected scope and approved schedule definitions.
- **Acceptance** — A fixture produces distinct completed and overdue totals with the relevant period and denominator. Missing due dates are distinct from work confirmed on time. Authorized drilldown opens the matching work orders.
- **Boundary** — Completion and overdue definitions, schedule changes and targets remain open.

### A08.16 — Preventive versus corrective maintenance analysis

- **Behavior** — Compare eligible preventive and corrective work using their supplied operational classifications.
- **Acceptance** — A fixture with both classifications shows comparable counts or selected measures for the same period and scope. Unclassified or other work remains visible without being forced into either class.
- **Boundary** — Work classification and analytical comparison rules require approved maintenance and analytics contracts.

### A08.17 — Inspection coverage and findings analysis

- **Behavior** — Show inspection coverage against an explicitly defined eligible population and summarize findings.
- **Acceptance** — A known fixture separates scheduled inspections from completed inspections and displays the coverage denominator, period and missing records. Findings link only to authorized inspections.
- **Boundary** — Coverage definitions, findings groupings and inspection source data require approval.

### A08.18 — Maintenance expenditure and cost analysis

- **Behavior** — Analyze authorized maintenance costs by scope, period and eligible category.
- **Acceptance** — Estimates, allocated amounts where available and actual expenditure have separate totals. GHS is the default display currency, and incomplete or incompatible amounts are identified before comparison.
- **Boundary** — Relevant categories, cost allocation rules and any conversion method remain open. This is operational analysis.

### A08.19 — Resource capacity and utilization analysis

- **Behavior** — Compare available capacity, committed resources and utilization across eligible operations.
- **Acceptance** — A fixture reconciles capacity, allocations and use under the same period and units. Zero or unknown capacity is clearly distinguishable. Drilldown exposes only permitted resource and work records.
- **Boundary** — Reuse A07 definitions when approved. Capacity and utilization calculations require Batch 06 reconciliation.

### A08.20 — Authority and jurisdiction comparisons

- **Behavior** — Compare comparable performance measures across organizations and jurisdictions inside the authorized scope.
- **Acceptance** — A comparison displays the same definitions, eligible population, time periods and appropriate denominators for each group. Material differences in coverage or scope are flagged and unsupported institutional rankings are absent.
- **Boundary** — Cross-organization permissions, comparison populations and normalization methods require approval.

### A08.21 — Citizen participation and confirmations

- **Behavior** — Show authorized aggregate participation and eligible independent confirmations as distinct measures.
- **Acceptance** — A fixture with repeated confirmations by one eligible reporter on the same incident counts that reporter once for the incident. Aggregate results omit reporter identity unless a separate authorized record purpose permits access.
- **Boundary** — Participation definitions, eligible confirmation logic and privacy rules require service validation and Batch 06 reconciliation.

### A08.22 — Repair feedback and reopening analysis

- **Behavior** — Analyze citizen repair feedback, reassessment and authorized reopening as distinct outcomes.
- **Acceptance** — A fixture with feedback but no reopening counts only the feedback and its actual review outcome. Reopened cases use the authorized state event, and eligible drilldown preserves access control.
- **Boundary** — Feedback and reopening populations, dates and classifications require reconciliation. Feedback alone cannot reopen or close an incident.

### A08.23 — Moderation and verification performance

- **Behavior** — Analyze moderation workload, review times, decisions, duplicate outcomes, evidence quality and appeals within scope.
- **Acceptance** — A fixture produces expected counts and review-time measures from the authorized moderation events. The view identifies outcome definitions, eligibility, missing data and the applicable period.
- **Boundary** — Reuse A09 decision history. Definitions, reliability rules and performance targets require Batch 06 reconciliation.

### A08.24 — AI assessment quality and model performance

- **Behavior** — Show the quality of pothole AI assessment against an identified set of reviewed cases.
- **Acceptance** — A simulated evaluation identifies its model or fixture provenance, comparison data and stated limitations. Cases without eligible human reference are identifiable. Results distinguish AI confidence, assessment quality and physical severity.
- **Boundary** — Validated model evaluation and any approved performance measures require later integration. No confidence or acceptance threshold is assumed.

### A08.25 — Diagnostic investigation and drilldown

- **Behavior** — Let users explore patterns and compare contributing dimensions without implying causes.
- **Acceptance** — Selecting a metric opens the corresponding authorized records with matching scope and context. A fixture showing co-occurrence labels it as an association and makes relevant filters and limitations visible.
- **Boundary** — Drilldown requires scoped service queries. Causal claims require separate validated evidence and methods.

### A08.26 — Predictive deterioration analysis

- **Behavior** — Show a forward-looking indication of potential infrastructure deterioration for authorized planning.
- **Acceptance** — A fixture prediction is labelled simulated, with its time horizon, input provenance and available uncertainty visible. The interface distinguishes the prediction from observed condition and verified assessments.
- **Boundary** — Validated prediction services, uncertainty methods and evaluation criteria remain open. No deterioration model is approved by this draft.

### A08.27 — Maintenance demand and workload forecasting

- **Behavior** — Show projected maintenance demand and workload over a stated horizon.
- **Acceptance** — A simulated forecast identifies the target period, scope, inputs and limitations and is separate from confirmed work orders. Missing inputs or unavailable forecast data are explained without substituting an observed total.
- **Boundary** — Validated forecasting and capacity data require integration. Forecast methods and thresholds are for later reconciliation.

### A08.28 — Prescriptive maintenance and resource scenarios

- **Behavior** — Let users compare maintenance and resource allocation scenarios as decision support.
- **Acceptance** — A simulated recommendation displays its assumptions, resource constraints and trade-offs. Comparing scenarios does not create, change or assign work. Any operational action follows its authorized workflow separately.
- **Boundary** — Prescriptive models and validation criteria remain open. Until validated services exist, recommendations are labelled simulated.

### A08.29 — Analytical reporting and scoped export

- **Behavior** — Let authorized users export analytical results with their interpretation context.
- **Acceptance** — An accepted export matches the accessible results and scope and includes the measure, filters, dates, units, denominator where applicable, freshness and estimate or simulation labels. Denied requests produce no restricted file.
- **Boundary** — Export layout, permissions, delivery and disclosure controls depend on approved services.

### A08.30 — Data quality and analytical limitations

- **Behavior** — Communicate missing data, age, uncertainty and limitations before users act on analytics.
- **Acceptance** — Loading, empty, stale, partial-data and error fixtures produce distinguishable states. Where available, uncertainty and coverage appear alongside values and in accessible data alternatives. An unknown value is never represented as zero.
- **Boundary** — Data quality signals and uncertainty rules require validated inputs and Batch 06 reconciliation.

## A09 — Moderation and verification

### A09.01 — Moderation operations overview

- **Behavior** — Summarize authorized moderation workload and cases requiring action.
- **Acceptance** — A fixture reconciles queue volume, review time, approval, rejection, duplicate, evidence-quality and appeal indicators with scoped records. A summary opens the permitted queue or cases behind it. Stale, incomplete and unavailable data remain distinguishable.
- **Boundary** — Reuse A08.23 definitions once approved. Queue visibility and analytics require authenticated services.

### A09.02 — Incoming report review queue

- **Behavior** — List individual reports awaiting moderation within the active authority scope.
- **Acceptance** — The queue shows eligible reports once with their review state and permitted submission context. An out-of-scope report is absent even if its associated incident is elsewhere visible. An empty queue is distinct from a failed load.
- **Boundary** — Eligibility, queue ownership and effective record access depend on the moderation service.

### A09.03 — Queue search, filters and prioritization

- **Behavior** — Let reviewers find incoming reports and apply approved review ordering.
- **Acceptance** — A known scoped fixture returns matching reports for supported search and filters. An urgent hazard can reach the appropriate safety review path when AI assessment is unavailable. Report volume alone cannot displace a critical hazard.
- **Boundary** — Review ordering, escalation eligibility and filters depend on approved moderation policy. No score or threshold is set here.

### A09.04 — Report review details

- **Behavior** — Show the original submission, permitted evidence, current review state and associations to authorized reviewers.
- **Acceptance** — An authorized reviewer can distinguish the original citizen observation from later review notes, AI output and verified findings. The review shows an incident association as a separate record and hides restricted reporter data.
- **Boundary** — Field access, original data retention and evidence processing require backend enforcement.

### A09.05 — Evidence quality assessment

- **Behavior** — Let authorized reviewers record whether evidence is useful for verification under approved guidance.
- **Acceptance** — An accepted quality assessment records the reviewed evidence, reviewer, outcome and reason. Missing or inconclusive evidence remains distinct from an assessed defect. The assessment preserves the original evidence and creates no automatic rejection by itself.
- **Boundary** — Evidence standards, requiredness and review vocabularies remain open.

### A09.06 — Review pothole AI assessments

- **Behavior** — Present available pothole AI results as input to a human review.
- **Acceptance** — A pothole fixture shows its assessment with provenance and an explicit simulation label when applicable. A reviewer can continue when the result is missing. Other categories remain available for human verification.
- **Boundary** — Potholes are the initial AI use case. Production inference and model outputs require later integration.

### A09.07 — AI confidence and limitations

- **Behavior** — Communicate AI confidence as an assessment signal and record its limitations.
- **Acceptance** — A low-confidence fixture displays its confidence context or explanatory state separately from physical severity. Low confidence alone does not reject the report. An unavailable result does not block critical safety escalation.
- **Boundary** — Confidence interpretation, thresholds and validated model limits remain open.

### A09.08 — Human verification across categories

- **Behavior** — Let authorized reviewers verify observations for every approved infrastructure category.
- **Acceptance** — A fixture report from a non-pothole category can receive an authorized human verification decision. Verification history records the reviewer, time and basis and keeps the original citizen observation distinguishable from verified findings.
- **Boundary** — Verification criteria and role permissions require approval. The workflow does not assume AI coverage beyond the approved initial use case.

### A09.09 — Approve a report

- **Behavior** — Let authorized reviewers approve an eligible report with a recorded decision.
- **Acceptance** — After service acceptance, the approved report state and attributed decision appear in history. A failed or unauthorized request leaves the prior state in place. Approval does not itself verify incident resolution.
- **Boundary** — Approval eligibility and any downstream routing depend on approved moderation and lifecycle policies.

### A09.10 — Reject a report with a reason

- **Behavior** — Let authorized reviewers reject an eligible report with a recorded reason and preserve the original record.
- **Acceptance** — A reason is required before an eligible rejection is accepted. Rejection preserves the original observation and evidence and records the actor, time and reason. AI confidence alone cannot trigger it.
- **Boundary** — Reason codes, citizen disclosure and appeal eligibility require approval and service enforcement.

### A09.11 — Reclassify a report

- **Behavior** — Let authorized reviewers correct a report’s classification while preserving its original submission.
- **Acceptance** — Changing an eligible RW22 fixture to a matching approved category records the original classification, replacement, decision reason and actor. A rejected request leaves the previous classification intact.
- **Boundary** — Use approved taxonomy identifiers and preserve history. Subtype identifiers and reclassification permissions remain open.

### A09.12 — Request additional evidence

- **Behavior** — Let authorized reviewers request further evidence or information when needed.
- **Acceptance** — An accepted request records the linked report, requested information and review state and appears through the citizen’s authorized request channel. Denied requests are not sent, and messages do not expose private operational notes or ask citizens to collect evidence unsafely.
- **Boundary** — Trigger rules, delivery and citizen status mappings require approval and integration.

### A09.13 — Compare potential duplicates

- **Behavior** — Let reviewers inspect scoped candidate matches before making an association decision.
- **Acceptance** — Candidate comparison shows permitted geography, category, subtype, asset, evidence and active status with the original submissions separate. Nearby but physically distinct defects remain distinguishable and are not merged automatically.
- **Boundary** — Candidate generation and matching thresholds require service validation. Batch 01 matching and access rules apply.

### A09.14 — Associate reports or merge incidents

- **Behavior** — Let authorized reviewers link reports to an incident or approve a supported merge of incidents representing the same physical defect.
- **Acceptance** — The interface distinguishes report association from merging separate incident records. An accepted action records a reason and preserves original evidence and history. Eligible confirmations are counted once per reporter per incident after the change. A denied action leaves associations unchanged.
- **Boundary** — Relationship integrity, merge permissions and unique-confirmation enforcement depend on integrated services.

### A09.15 — Correct or reverse a merge

- **Behavior** — Let authorized reviewers correct a mistaken incident merge and record the outcome.
- **Acceptance** — A service-accepted correction restores or revises the relevant associations, preserves original evidence and the prior decision, and recomputes eligible unique confirmations for each resulting incident. A reason and actor appear in the audit history.
- **Boundary** — Correction eligibility and transactional restoration of history and associations require backend support.

### A09.16 — Review evidence privacy and anonymization

- **Behavior** — Let authorized reviewers inspect the privacy state of evidence before disclosure.
- **Acceptance** — A fixture with pending processing is withheld from viewers without unredacted access. After approved processing, those viewers receive only the permitted version. The workflow records processing status and does not expose reporter identity or embedded private data in restricted responses.
- **Boundary** — Real redaction and file access depend on integrated privacy services and approved policy.

### A09.17 — Review reporter trust and suspected abuse

- **Behavior** — Let authorized reviewers consider relevant trust and suspected-abuse signals with access restrictions.
- **Acceptance** — Available signals identify their provenance and limitations. A signal alone neither bypasses normal verification nor applies a restriction, and missing trust data is not treated as evidence of abuse.
- **Boundary** — Approved signal definitions, review permissions and any scoring method remain open. Sensitive reporter details require enforcement.

### A09.18 — Apply authorized reporting restrictions

- **Behavior** — Let authorized reviewers record a permitted reporting restriction after a documented decision.
- **Acceptance** — A fixture with an authorized policy and sufficient reason records the decision, its scope and actor after service acceptance. An unauthorized user or missing reason leaves reporting access unchanged. Trust signals do not apply restrictions automatically.
- **Boundary** — Restriction categories, duration, notice, review and appeal policy are open. Real enforcement requires the backend.

### A09.19 — Appeals and independent review

- **Behavior** — Provide an authorized appeal review path that supports independent review where operationally possible.
- **Acceptance** — An appeal shows the original decision and available evidence to a permitted reviewer. Where an independent reviewer is eligible, the case can be routed to that reviewer. If unavailable, the case follows the approved exception path or remains pending. Acceptance records the reviewer, outcome and reason while retaining the original decision.
- **Boundary** — Eligibility, deadlines, reviewer independence rules and exception paths require institutional approval.

### A09.20 — Moderation quality analytics and decision history

- **Behavior** — Provide authorized decision history and contextual moderation quality measures for auditing and improvement.
- **Acceptance** — A fixture with approvals, rejections, duplicates, quality assessments and appeals produces matching scoped counts and review-time information. Drilldown shows permitted events with actor, time and reason where recorded and preserves original and corrective decisions.
- **Boundary** — Audit integrity, retention and permissions depend on moderation services. Measure definitions will be reconciled in Batch 06.

## Decisions pending reconciliation

- Approve the proposed detailed wording and acceptance criteria for A01–A09.
- Confirm the identity provider and institutional invitation, identity verification, MFA, recovery and session policies. Reconcile final roles, organizations, jurisdictions, record scope and sensitive action permissions.
- Define analytics populations, event dates, denominators, units, geography, data completeness, targets and comparison rules in the analytics documentation batch. SLA durations, performance thresholds and priority formulas remain open.
- Reconcile lifecycle transitions and permissions, engineering assessment criteria, assignment and transfer policy, evidence processing, temporary hazard expiry and reconfirmation, audit retention, and export scope.
- Confirm authoritative road, boundary and asset data sources, geographic accuracy and privacy rules, attribution and map provider selection. Confirm the treatment of overlapping jurisdictions and unresolved ownership.
- Confirm maintenance schedules, inspection standards, resource availability and allocation rules, costs and expenditure fields, independent approval steps, and maintenance metric definitions. Procurement, contractor payments and full financial management are outside this scope.
- Confirm asset classes, lifecycle statuses, condition indicators and supporting assessment definitions. Condition scoring formulas, deterioration models and replacement thresholds remain open.
- Confirm resource inventory fields, team and contractor eligibility, capacity and scheduling rules, cost categories, and access to resource and personnel history.
- Reconcile detailed metric definitions, calculation rules and visualization standards in Batch 06. Confirm forecast and recommendation validation, analytical disclosure and comparison rules. Predictive models, scoring formulas, KPI targets and thresholds remain open.
- Confirm AI confidence interpretation, human verification criteria, evidence quality and privacy rules, trust signals and permitted uses, restriction policies, appeal deadlines and independent review exceptions. No moderation bypass is approved.
- Preserve the outstanding guest-map alignment issue and the existing [implementation and tooling limitations](../implementation/progress.md#tooling-observations).
