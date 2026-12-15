# Authority functional requirements, Parts 1 and 2

**Batch 02C.2 status** — Drafted, pending detailed product-owner approval. The Blueprint v1.0 baseline supplies the approved [module scopes and ID allocations](functional-requirements.md#authority-modules). Batch 02C.1 drafted 52 entries in A01–A03 and its ID and title allocations are provisionally accepted. Batch 02C.2 adds 55 proposed formulations in A04–A06. Detailed wording and acceptance criteria for all 107 entries remain pending approval.

| Module | Stable ID range | Drafted |
| --- | --- | ---: |
| Authority authentication | `A01.01`–`A01.12` | 12 |
| Executive dashboard | `A02.01`–`A02.15` | 15 |
| Incident management | `A03.01`–`A03.25` | 25 |
| Geospatial intelligence | `A04.01`–`A04.16` | 16 |
| Maintenance management | `A05.01`–`A05.24` | 24 |
| Infrastructure asset management | `A06.01`–`A06.15` | 15 |
| **Total** | | **107** |

Roadwatch Ghana has two authenticated web experiences, citizen and authority, alongside the informational public website. Apply the [product access rules](../../PRODUCT.md#experiences-and-access) to both interfaces and data responses. Guests may see approved public information and aggregates. Maps, individual incidents and operational maintenance information remain restricted. The draft guest-map discrepancy remains an [open alignment issue](README.md#open-product-alignment).

The [reporting taxonomy](reporting-taxonomy.md) and [incident lifecycle](../workflows/incident-lifecycle.md) govern the authority workflows. Preserve the distinction between reports, incidents and work orders. Preserve sensitive evidence, reporter privacy and the audit history of authorized decisions. Authority access combines role, organization, jurisdiction and record scope.

All capabilities are planned. Future frontend work uses synthetic data and labelled stateful mock responses to exercise authorization and workflow states. Real identity, authorization, privacy processing, AI inference, routing and institutional operations require integrated services. Backend enforcement applies to records, protected actions, aggregates and exports. No identity provider or paid service is selected in this batch.

Incident management uses contextual severity, backlog, ageing, confirmation, resolution performance and recurrence indicators where they support decisions. Apply the same effective scope to underlying records and analytics. Match aggregate indicators to authorized drilldowns with the same measure, scope and period. In fixture checks, reconcile totals with the related records and verify the same values in keyboard-accessible textual or tabular alternatives. Show freshness, data provenance and simulation status according to the [architecture direction](../architecture/overview.md#approved-direction).

Geospatial, maintenance and asset views place contextual analytics alongside the operational decisions they support. Use consistent definitions, units, periods and denominators across indicators and their drilldowns. Identify observed data, estimates, simulations and predictions, and show freshness and coverage. In responsive web views, keep accessible alternatives and meaningful loading, empty, stale, partial-data and error states. Use realistic, scoped service fixtures for future frontend validation. Authoritative road, maintenance and asset records require integrated services.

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

## Decisions pending reconciliation

- Approve the proposed detailed wording and acceptance criteria for A01–A06.
- Confirm the identity provider and institutional invitation, identity verification, MFA, recovery and session policies. Reconcile final roles, organizations, jurisdictions, record scope and sensitive action permissions.
- Define analytics populations, event dates, denominators, units, geography, data completeness, targets and comparison rules in the analytics documentation batch. SLA durations, performance thresholds and priority formulas remain open.
- Reconcile lifecycle transitions and permissions, engineering assessment criteria, assignment and transfer policy, evidence processing, temporary hazard expiry and reconfirmation, audit retention, and export scope.
- Confirm authoritative road, boundary and asset data sources, geographic accuracy and privacy rules, attribution and map provider selection. Confirm the treatment of overlapping jurisdictions and unresolved ownership.
- Confirm maintenance schedules, inspection standards, resource availability and allocation rules, costs and expenditure fields, independent approval steps, and maintenance metric definitions. Procurement, contractor payments and full financial management are outside this scope.
- Confirm asset classes, lifecycle statuses, condition indicators and supporting assessment definitions. Condition scoring formulas, deterioration models and replacement thresholds remain open.
- Preserve the outstanding guest-map alignment issue and the existing [implementation and tooling limitations](../implementation/progress.md#tooling-observations).
