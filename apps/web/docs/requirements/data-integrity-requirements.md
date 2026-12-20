# Data integrity requirement extensions

**Batch 04E — Proposed; detailed product-owner approval pending.** DI01–DI18 are 18 extensions, keeping the 380 baseline entries separate from 63 total extensions (AC20 + GV25 + DI18). They elaborate existing integrity and workflow obligations; they are not 18 independent new product features. No prior authoritative DI allocation was found. See [lifecycle](../workflows/incident-lifecycle.md), [permission catalogue](permissions-matrix.md) and [decision register](decision-register.md). All referenced permissions retain their original allocation and scope.

## DI01 — Stable entity identifiers and reference integrity

- **Behavior** — Keep stable service identifiers and validate references before linking records.
- **Acceptance criteria** — A missing/deleted reference is rejected without creating a dangling link; a corrected label retains the same ID. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [S23](shared-functional-requirements.md#s23--data-integrity-stable-identifiers-and-entity-relationships), [A05.04](authority-functional-requirements.md#a0504--link-incidents-and-work-orders).
- **Permission and extension references** — `report_associations.edit`, `work_orders.edit`; [AC09](access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV18](governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — ID generation, tombstones and referential validation; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI02 — Separation of reports, incidents and operational records

- **Behavior** — Maintain separate records/states for reports, incidents, assets, inspections and work orders.
- **Acceptance criteria** — Two reports may reference one incident; changing a report outcome leaves work-order state unchanged unless separately authorized. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [S23](shared-functional-requirements.md#s23--data-integrity-stable-identifiers-and-entity-relationships), [A03.05](authority-functional-requirements.md#a0305--associated-reports-and-unique-confirmations), [A03.22](authority-functional-requirements.md#a0322--view-linked-maintenance-work-orders).
- **Permission and extension references** — `incidents.view`, `work_orders.view`; [AC09](access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV16](governance-requirements.md#gv16--independent-maintenance-completion-verification).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Entity schema and relationship contracts; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI03 — Original submission preservation and correction history

- **Behavior** — Keep original observations/evidence and record corrections as attributable versions.
- **Acceptance criteria** — Reclassification shows old/new category and reason; original submission remains traceable after correction. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [A09.11](authority-functional-requirements.md#a0911--reclassify-a-report), [C06.07](citizen-functional-requirements.md#c0607--submit-additional-evidence).
- **Permission and extension references** — `reports.reclassify`; [AC17](access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [GV18](governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Correction eligibility and version storage; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI04 — Duplicate association and unique reporter counting

- **Behavior** — Associate same-issue reports without multiplying one reporter's eligible confirmation contribution.
- **Acceptance criteria** — Three eligible submissions from one reporter for one incident yield one unique confirmation; different eligible reporters remain distinct. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [C04.23](citizen-functional-requirements.md#c0423--confirm-an-existing-incident), [A03.05](authority-functional-requirements.md#a0305--associated-reports-and-unique-confirmations), [A09.14](authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents).
- **Permission and extension references** — `report_associations.edit`, `citizen_confirmations.create`; [AC09](access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV17](governance-requirements.md#gv17--moderation-accountability-and-independent-appeals).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Eligibility, identity linkage and as-of counting; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI05 — Incident merge integrity and reversible associations

- **Behavior** — Keep reversible merge ledger with report, evidence and operational relationships.
- **Acceptance criteria** — Merge/reversal preserves original IDs, relation history and count provenance; conflicting linked work blocks unsafe automatic mutation. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [A09.14](authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents), [A09.15](authority-functional-requirements.md#a0915--correct-or-reverse-a-merge), [A03.20](authority-functional-requirements.md#a0320--review-duplicates-and-merge-incidents).
- **Permission and extension references** — `incidents.merge`, `incident_merges.reverse`; [AC17](access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [GV17](governance-requirements.md#gv17--moderation-accountability-and-independent-appeals).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Atomic merge/unmerge and downstream reconciliation; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI06 — Incident and work order relationship integrity

- **Behavior** — Represent many-to-many links and defect coverage without requiring a report for preventive work.
- **Acceptance criteria** — Completing one of two relevant jobs cannot close an incident whose unresolved defect remains; preventive work can link only an asset. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [A05.04](authority-functional-requirements.md#a0504--link-incidents-and-work-orders), [A05.06](authority-functional-requirements.md#a0506--preventive-maintenance-planning), [A03.23](authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents).
- **Permission and extension references** — `work_orders.edit`, `incidents.close`; [AC19](access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV16](governance-requirements.md#gv16--independent-maintenance-completion-verification).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Coverage, partial work and closure criteria; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI07 — Lifecycle transition validation

- **Behavior** — Validate entity-specific source, destination, action, scope and preconditions at acceptance.
- **Acceptance criteria** — A stale or unauthorized transition leaves accepted state unchanged and gives permitted current state for recovery. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [A03.17](authority-functional-requirements.md#a0317--manage-incident-status-transitions), [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery).
- **Permission and extension references** — `incident_status.change`; [AC06](access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC20](access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Approved transition matrix and policy version; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI08 — Independent completion and resolution verification

- **Behavior** — Keep submitter/reviewer identities and separate repair approval, resolution and closure.
- **Acceptance criteria** — The repair completer cannot approve their work through another role; accepted work completion does not auto-close incidents. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [A03.23](authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents).
- **Permission and extension references** — `work_completion.submit`, `repair_completion.approve`, `incident_resolution.verify`; [AC19](access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV16](governance-requirements.md#gv16--independent-maintenance-completion-verification).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Person identity and qualified reviewer contracts; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI09 — Concurrent updates and stale-record protection

- **Behavior** — Require expected record version for protected updates and return explicit conflict outcomes.
- **Acceptance criteria** — Two edits based on the same version cannot silently overwrite one another; rejected edit retains safe recoverable input. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery), [A03.17](authority-functional-requirements.md#a0317--manage-incident-status-transitions).
- **Permission and extension references** — `incident_status.change`, `work_orders.edit`; [AC06](access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC20](access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Concurrency tokens and conflict disclosure; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI10 — Idempotent submissions and duplicate-operation prevention

- **Behavior** — Bind retries to the same authorized operation identity and accepted result.
- **Acceptance criteria** — Repeated submission after lost response returns the existing reference rather than a second report or duplicate cost entry. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [C04.30](citizen-functional-requirements.md#c0430--recover-and-retry-a-submission), [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery).
- **Permission and extension references** — `citizen_reports.create`, `expenditure.record`; [AC11](access-control-requirements.md#ac11--session-expiry-and-access-state-changes), [AC20](access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Idempotency key scope, lifetime and replay rules; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI11 — Offline draft and synchronization integrity

- **Behavior** — Separate local draft, queued, syncing, accepted, failed and conflict states.
- **Acceptance criteria** — A queued draft has no accepted report reference; revoked/expired access pauses sync and requires authorized retry. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [C04.25](citizen-functional-requirements.md#c0425--save-a-report-draft), [C04.27](citizen-functional-requirements.md#c0427--offline-submission-queue), [S13](shared-functional-requirements.md#s13--offline-drafts-and-local-persistence), [S14](shared-functional-requirements.md#s14--offline-submission-queues-and-synchronization-states).
- **Permission and extension references** — `citizen_reports.create`; [AC11](access-control-requirements.md#ac11--session-expiry-and-access-state-changes), [AC20](access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Local storage privacy, expiry and synchronization; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI12 — Evidence provenance, versioning and privacy-safe derivatives

- **Behavior** — Link original evidence to approved redacted/compressed derivatives and processing versions.
- **Acceptance criteria** — Failed redaction blocks unauthorized disclosure; reprocessed derivative retains origin and review references. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [C04.13](citizen-functional-requirements.md#c0413--local-photo-compression), [C04.14](citizen-functional-requirements.md#c0414--protect-report-evidence-and-identity), [A09.16](authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization).
- **Permission and extension references** — `evidence_privacy.review`, `evidence_unredacted.view`; [AC09](access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV21](governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Media integrity, anonymization and disclosure; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI13 — Geospatial accuracy, uncertainty and location validation

- **Behavior** — Retain location source, observation accuracy and correction provenance.
- **Acceptance criteria** — Denied GPS permits manual entry; uncertain position remains labeled and is not treated as exact asset ownership. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [C04.05](citizen-functional-requirements.md#c0405--gps-location-capture), [C04.06](citizen-functional-requirements.md#c0406--manual-location-selection), [C04.09](citizen-functional-requirements.md#c0409--geographic-validation), [A04.14](authority-functional-requirements.md#a0414--geographic-measurement-and-context).
- **Permission and extension references** — `citizen_reports.create`, `jurisdictions.configure`; [AC08](access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [GV04](governance-requirements.md#gv04--asset-ownership-and-institutional-responsibility-governance).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Coordinate reference, accuracy and correction authority; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI14 — Jurisdiction and asset responsibility history

- **Behavior** — Version responsibility separately from geometry and retain historical routing context.
- **Acceptance criteria** — An ownership change does not rewrite past assessments; overlaps remain unresolved until an authorized decision. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [A06.05](authority-functional-requirements.md#a0605--asset-ownership-and-jurisdiction), [A10.05](authority-functional-requirements.md#a1005--manage-jurisdiction-boundaries), [A10.07](authority-functional-requirements.md#a1007--configure-road-and-asset-ownership).
- **Permission and extension references** — `jurisdictions.configure`; [AC08](access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [GV02](governance-requirements.md#gv02--jurisdiction-definition-and-boundary-governance), [GV04](governance-requirements.md#gv04--asset-ownership-and-institutional-responsibility-governance).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Institutional sources and effective-date rules; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI15 — Taxonomy and policy version traceability

- **Behavior** — Bind classifications/decisions to the rule version used.
- **Acceptance criteria** — New taxonomy activation preserves historical category IDs and evaluated rules; rollback applies only under approved effective policy. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [A10.14](authority-functional-requirements.md#a1014--manage-the-reporting-taxonomy), [A10.20](authority-functional-requirements.md#a1020--version-approve-and-roll-back-configuration).
- **Permission and extension references** — `taxonomy.configure`, `configuration.rollback`; [GV08](governance-requirements.md#gv08--reporting-taxonomy-version-governance), [GV14](governance-requirements.md#gv14--configuration-versioning-and-controlled-rollback).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Version compatibility and migration approvals; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI16 — Analytical consistency and aggregation integrity

- **Behavior** — Compute metrics from explicit populations, units, time and as-of relationship rules.
- **Acceptance criteria** — Report totals and unique incident totals remain different; merging does not double-count eligible confirmations or linked-job costs. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [S25](shared-functional-requirements.md#s25--consistent-analytical-definitions-provenance-and-freshness), [A08.04](authority-functional-requirements.md#a0804--metric-definitions-and-data-provenance), [A08.29](authority-functional-requirements.md#a0829--analytical-reporting-and-scoped-export).
- **Permission and extension references** — `analytics.view`, `analytics.export`; [AC18](access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV20](governance-requirements.md#gv20--institutional-oversight-and-fair-performance-comparisons).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Metric versions and deduplicated aggregates; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI17 — Missing, partial, stale and invalid data handling

- **Behavior** — Represent missingness and quality flags separately from valid zero values.
- **Acceptance criteria** — No denominator produces undefined/not available rate; incomplete feed shows coverage and freshness instead of zero performance. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [S10](shared-functional-requirements.md#s10--stale-partial-and-unavailable-data-states), [A08.30](authority-functional-requirements.md#a0830--data-quality-and-analytical-limitations), [A11.08](authority-functional-requirements.md#a1108--data-quality-monitoring).
- **Permission and extension references** — `analytics.view`, `platform_monitoring.view`; [AC18](access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV25](governance-requirements.md#gv25--governance-reporting-compliance-assessment-and-policy-review).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Quality contracts and freshness semantics; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.

## DI18 — Data correction, recovery and reconciliation history

- **Behavior** — Record safe correction/recovery with links to original operation and authorized decision.
- **Acceptance criteria** — Failed reconciliation leaves accepted state intact; successful correction preserves prior value, reason and downstream impact history. Accepted and rejected fixture outcomes must be distinguishable and independently inspectable.
- **Baseline references** — [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery), [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history), [A09.15](authority-functional-requirements.md#a0915--correct-or-reverse-a-merge).
- **Permission and extension references** — `incident_merges.reverse`, `audit.view`; [AC17](access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [GV18](governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history), [GV19](governance-requirements.md#gv19--audit-record-integrity-and-authorized-access).
- **Implementation boundary** — Frontend validation and stateful mocks model these outcomes; trusted services enforce identity, scope, storage, relationship integrity and atomic decisions. No real integrity guarantee follows from client controls.
- **Outstanding dependencies** — Recovery authority, audit and reconciliation orchestration; approve policy and contract before production. Final details are tracked in the decision register.
- **Overlap** — Elaborates the cited baseline and access/governance requirements; preserves their IDs and meanings.
