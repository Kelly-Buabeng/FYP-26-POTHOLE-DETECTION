# Roadwatch Ghana moderation and verification user journeys

**Batch 04C — Proposed detailed journey formulations; product-owner approval and reconciliation pending.** Neuvora · Roadwatch Ghana · 15 December 2026.

These ten journeys use the supplied MJ01–MJ10 allocation; no established MJ allocation was found in the frontend documentation. They are part of the same restricted authority application as the [authority journeys](authority-user-journeys.md), with role-specific moderator and supervisor access. Sources: [functional requirements](../requirements/functional-requirements.md), [reporting taxonomy](../requirements/reporting-taxonomy.md), [incident lifecycle](incident-lifecycle.md), [citizen journeys](citizen-user-journeys.md), [roles](../requirements/roles-and-access-control.md), [permissions](../requirements/permissions-matrix.md), [access control extensions](../requirements/access-control-requirements.md), [governance extensions](../requirements/governance-requirements.md) and [architecture](../architecture/overview.md). This is planned behavior, not an implemented moderation service or approved screen inventory.

## Shared safeguards

- **Access and scope** — Active authority identity, verification and MFA; current organization, assigned review queue, jurisdiction/record scope and field allowlist. Each listed permission retains its own A/C/D role allocation and conditions. A role name or another listed action never grants all actions in a journey. Suspended/revoked/expired access denies protected records. R15 has no bypass.
- **Safety and human review** — Human verification remains available for all RW01–RW22 categories. Initial AI scope is potholes only. Critical safety issues must not wait solely for AI. Roadwatch is not emergency dispatch; emergency numbers need verification before release. Avoid unsafe photography requests. Model prediction, confidence, evidence quality, physical severity, operational priority and human verification are separate concepts.
- **Record integrity** — A citizen report is an original submission; an incident is a distinct physical issue with one or more reports. Preserve original report IDs/evidence, incident relationships and moderation decisions. Incident merges/corrections must retain linked work orders, histories, citizen notifications and analytical counts for authorized review. Count each eligible reporter once per incident for unique confirmations. Work completion and incident resolution are separate from report approval.
- **Experience and recovery** — Support loading, empty, partial, stale, denied and error states. Reauthorize after session/context change; isolate old cached results and late responses. Handle conflicting review assignments/concurrent decisions without overwriting accepted state. Preserve review input on recoverable failure only when privacy policy permits. Keyboard-accessible review, evidence alternatives, readable tables and responsive web layouts are planned.
- **Privacy and audit** — Privacy processing precedes disclosure to viewers without original-evidence authorization. Original evidence and reporter identity need separate purpose-specific grants. No restricted data in unauthorized previews, charts, search, notifications, exports or caches. Sensitive actions preserve actor, context, time, evidence/reason, previous/resulting state, authorization reference and outcome. Simulated frontend redaction, access checks and audit history provide no production integrity guarantee.
- **Analytics** — Report count differs from unique incident count. Show denominators, scope, freshness, provenance and uncertainty. An approval rate alone cannot measure reviewer quality, and model confidence is not accuracy. Precision, recall, F1 and error analysis require validated reference labels. The supplied 85% pothole detection target is an evaluation goal, not a per-report confidence threshold. Detailed definitions and visualization standards belong to Batch 06. Predictions and simulated measures remain labeled.

## MJ01 — Moderation workspace, incoming queue and review prioritization

- **Primary and supporting actors** — R09 moderator; R10 supervisor and assigned authority support.
- **Operational objective** — Find eligible reports and safety exceptions for review.
- **Entry points and triggering conditions** — Authority workspace, assigned queue or escalation.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`moderation.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`analytics.view`](../requirements/permissions-matrix.md#analytics-and-reporting); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.01](../requirements/authority-functional-requirements.md#a0901--moderation-operations-overview), [A09.02](../requirements/authority-functional-requirements.md#a0902--incoming-report-review-queue), [A09.03](../requirements/authority-functional-requirements.md#a0903--queue-search-filters-and-prioritization), [A09.20](../requirements/authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history).
- **Permission and extension references** — Permissions above; [AC04](../requirements/access-control-requirements.md#ac04--permission-aware-navigation), [AC07](../requirements/access-control-requirements.md#ac07--organization-membership-and-active-organization-scope), [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals).
- **Required information and evidence** — Current assignment, report status, category, age and privacy-safe preview.

**Main successful interaction flow**

1. Authenticate and select active organization.
2. Open assigned queue.
3. Filter by eligible urgency and age.
4. Inspect assigned case.
5. Choose permitted review action.

- **Alternative paths** — Critical hazard routes through approved urgent path without waiting solely for AI or ordinary queue review; empty and partial queues show coverage.
- **Error, cancellation and recovery** — Stale count or concurrent assignment prompts refresh; revoked scope removes previews; interrupted notes persist only where policy permits. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Viewing queue changes no report/incident; assignment and review outcome remain separate.
- **Expected user feedback** — Queue scope, freshness, case eligibility and next action.
- **Contextual analytics and quality indicators** — Incoming volume, backlog/age, evidence-request and reviewer workload with case complexity context.
- **Audit and decision history** — Queue access and sensitive case actions logged under approved policy. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible table/list, keyboard filters, responsive authority workspace; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — Only assigned records/fields; no public map or personal identity from queue preview.
- **Successful completion conditions** — Eligible case found or clear no-case state.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Queue weighting, assignments, service targets and urgent escalation contract pending.

## MJ02 — Report inspection, evidence quality and human verification

- **Primary and supporting actors** — Assigned R09 moderator; conditionally granted R04 inspector/R10 reviewer.
- **Operational objective** — Verify citizen observations across all 22 categories.
- **Entry points and triggering conditions** — Assigned case or evidence request response.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`moderation.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`evidence_redacted.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`evidence_quality.assess`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`reports.verify`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.04](../requirements/authority-functional-requirements.md#a0904--report-review-details), [A09.05](../requirements/authority-functional-requirements.md#a0905--evidence-quality-assessment), [A09.08](../requirements/authority-functional-requirements.md#a0908--human-verification-across-categories), [C04.01](../requirements/citizen-functional-requirements.md#c0401--approved-infrastructure-categories).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals), [GV21](../requirements/governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance).
- **Required information and evidence** — Original report reference, category/subtype, location/time, redacted evidence, quality and human findings.

**Main successful interaction flow**

1. Open authorized case.
2. Compare report fields and privacy-safe evidence.
3. Assess quality separately from defect truth.
4. Obtain human review.
5. Record verified, unresolved or further-evidence decision.

- **Alternative paths** — Poor evidence may prompt request rather than rejection; unsafe photography never required; other categories remain human-verifiable.
- **Error, cancellation and recovery** — Failed upload, missing evidence or concurrent edit keeps prior decision and recoverable review; session change hides protected data. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Report verification outcome is distinct from incident operational state and engineering severity.
- **Expected user feedback** — Human review state, evidence limits and safe citizen explanation.
- **Contextual analytics and quality indicators** — Verification outcomes, evidence-quality gaps and category mix; no unsupported precision claims.
- **Audit and decision history** — Reviewer, evidence basis, reason, source/version and decision history. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Keyboard evidence alternatives, readable forms, desktop/tablet/mobile; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — Original reporter/evidence remains protected; avoid engineering/legality claims from observations alone.
- **Successful completion conditions** — Human verification decision accepted or explicit unresolved case.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Evidence sufficiency and final verification authority pending.

## MJ03 — AI-assisted pothole assessment, confidence review and human intervention

- **Primary and supporting actors** — Assigned R09 moderator; R10 escalation and authorized human assessor.
- **Operational objective** — Use simulated pothole prediction as limited review aid.
- **Entry points and triggering conditions** — Pothole case with prediction or missing/error outcome.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`reports.verify`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`evidence_quality.assess`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`platform_monitoring.view`](../requirements/permissions-matrix.md#platform-and-integrations); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.06](../requirements/authority-functional-requirements.md#a0906--review-pothole-ai-assessments), [A09.07](../requirements/authority-functional-requirements.md#a0907--ai-confidence-and-limitations), [A08.24](../requirements/authority-functional-requirements.md#a0824--ai-assessment-quality-and-model-performance), [A11.05](../requirements/authority-functional-requirements.md#a1105--ai-service-and-model-status), [A11.06](../requirements/authority-functional-requirements.md#a1106--ai-model-versions-and-evaluation), [A11.07](../requirements/authority-functional-requirements.md#a1107--ai-assessment-quality-and-failures).
- **Permission and extension references** — Permissions above; [AC13](../requirements/access-control-requirements.md#ac13--reproducible-mock-identities-and-access-scenarios), [AC17](../requirements/access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals).
- **Required information and evidence** — Model output, version, timestamp, confidence, image quality, human evidence and conflicts.

**Main successful interaction flow**

1. Identify whether prediction is available.
2. Inspect model version/time and evidence quality.
3. Compare prediction with observations.
4. Record human agreement, correction or unresolved result.
5. Continue permitted verification.

- **Alternative paths** — Unsupported category uses human path; absent/error/conflicting prediction never blocks safety triage; low confidence prompts review not automatic rejection.
- **Error, cancellation and recovery** — Failed model call keeps report open; retry only with current authorization; preserve human notes if permitted. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Prediction, confidence, quality, physical severity, priority and human decision remain distinct; no model-driven approval/rejection.
- **Expected user feedback** — Label prediction as simulated and show uncertainty and human outcome.
- **Contextual analytics and quality indicators** — Prediction outcomes, human corrections and quality limits; precision/recall/F1 need validated reference data. The brief's 85% detection target is not a per-report threshold.
- **Audit and decision history** — Model/version/time, reviewer finding and correction reason where available. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible textual prediction explanation, non-color uncertainty, responsive evidence comparison; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — No automated disclosure or unsafe photo retake request.
- **Successful completion conditions** — Human decision or explicit further review, without automatic AI sanction.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Prediction definition, 85% evaluation denominator and model validation pending Batch 06.

## MJ04 — Report approval, rejection and additional evidence requests

- **Primary and supporting actors** — Assigned R09; explicitly granted R10 supervisor.
- **Operational objective** — Make a reasoned report decision or request more information.
- **Entry points and triggering conditions** — Human verification result or new evidence.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`reports.approve`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`reports.reject`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`report_evidence.request`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.09](../requirements/authority-functional-requirements.md#a0909--approve-a-report), [A09.10](../requirements/authority-functional-requirements.md#a0910--reject-a-report-with-a-reason), [A09.12](../requirements/authority-functional-requirements.md#a0912--request-additional-evidence), [C07.04](../requirements/citizen-functional-requirements.md#c0704--requests-for-additional-information).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC17](../requirements/access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and evidence** — Verified report, evidence basis, required reason, citizen-safe explanation and eligible incident association.

**Main successful interaction flow**

1. Review current report and scope.
2. Choose approve, reasoned reject or evidence request.
3. Validate eligibility.
4. Submit with required reason.
5. Confirm service outcome and citizen-safe message.

- **Alternative paths** — Approved report may associate with existing incident or support new incident; request leaves case awaiting information; rejection can be appealed.
- **Error, cancellation and recovery** — Missing reason or conflicting decision blocks acceptance; cancel preserves prior state; retry after scope recheck. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Report outcome changes; neither incident resolution nor maintenance approval is implied.
- **Expected user feedback** — Accepted/pending/rejected decision and safe next step.
- **Contextual analytics and quality indicators** — Approval/rejection patterns, evidence requests, review duration and category context; approval rate alone is not reviewer quality.
- **Audit and decision history** — Prior/resulting decision, actor, reason, evidence and notification outcome. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible decision controls and confirmation, keyboard focus; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — Do not expose internal notes, identity or restricted evidence to citizen.
- **Successful completion conditions** — Authorized report decision or evidence request accepted.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Approval chains, exact eligibility and citizen message policy pending.

## MJ05 — Report reclassification, location correction and information validation

- **Primary and supporting actors** — Assigned R09; R10 conditional review.
- **Operational objective** — Correct report classification and information while retaining original.
- **Entry points and triggering conditions** — Verification discrepancy, citizen correction request or new evidence.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`reports.reclassify`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`report_evidence.request`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`report_associations.edit`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.11](../requirements/authority-functional-requirements.md#a0911--reclassify-a-report), [A09.12](../requirements/authority-functional-requirements.md#a0912--request-additional-evidence), [A09.13](../requirements/authority-functional-requirements.md#a0913--compare-potential-duplicates), [C06.07](../requirements/citizen-functional-requirements.md#c0607--submit-additional-evidence).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV08](../requirements/governance-requirements.md#gv08--reporting-taxonomy-version-governance), [GV09](../requirements/governance-requirements.md#gv09--category-specific-reporting-form-governance), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and evidence** — Original category/version, subtype, adjusted location and source evidence.

**Main successful interaction flow**

1. Compare original and new evidence.
2. Check approved taxonomy and location uncertainty.
3. Record permitted correction/reclassification with reason.
4. Reassess routing/association impact.
5. Await service acceptance.

- **Alternative paths** — Uncertain category remains under review; RW22 uses description and later reclassification; citizen supplies information but cannot perform moderation edit.
- **Error, cancellation and recovery** — Invalid subtype or concurrent correction leaves original intact; retry preserves draft; cancellation creates no reclassification. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Original submission/evidence preserved; correction and changed association recorded separately.
- **Expected user feedback** — Old/new classification and reason visible to authorized reviewer; citizen sees safe update.
- **Contextual analytics and quality indicators** — Reclassification patterns, GPS quality and downstream routing exceptions.
- **Audit and decision history** — Actor, taxonomy version, old/new values, reason and linked incident impact. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible category search and manual location entry; no map-only operation; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — Protect precise location and reporter identity; no automatic illegality/structural conclusion.
- **Successful completion conditions** — Authorized correction accepted with history or unresolved review.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Category rules, citizen-editable fields and location authority pending.

## MJ06 — Duplicate comparison, report association, incident merging and merge reversal

- **Primary and supporting actors** — R09 moderator; conditional R03/R10 merge actor; R10 reversal actor.
- **Operational objective** — Relate reports to the same physical issue and correct mistakes.
- **Entry points and triggering conditions** — Possible duplicate suggestion or existing incident.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`report_associations.edit`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`incidents.merge`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incident_merges.reverse`](../requirements/permissions-matrix.md#authority-workspace-and-incidents); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.13](../requirements/authority-functional-requirements.md#a0913--compare-potential-duplicates), [A09.14](../requirements/authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents), [A09.15](../requirements/authority-functional-requirements.md#a0915--correct-or-reverse-a-merge), [A03.20](../requirements/authority-functional-requirements.md#a0320--review-duplicates-and-merge-incidents), [C04.22](../requirements/citizen-functional-requirements.md#c0422--possible-duplicate-suggestions), [C04.23](../requirements/citizen-functional-requirements.md#c0423--confirm-an-existing-incident), [C04.24](../requirements/citizen-functional-requirements.md#c0424--different-or-uncertain-incident-match).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and evidence** — Candidate reports/incidents, location, category/subtype, asset, evidence, observation time and active status.

**Main successful interaction flow**

1. Compare physical defect and context.
2. Choose same, different or uncertain.
3. Associate eligible report.
4. If separately authorized propose incident merge.
5. Inspect linked work/notifications/count impact.
6. Reverse mistaken merge through explicit grant.

- **Alternative paths** — Nearby distinct potholes stay separate; uncertain match remains unresolved; one eligible reporter counts once per incident.
- **Error, cancellation and recovery** — Concurrency or failed merge leaves originals intact; reversal retains history and restores relationships only through accepted service decision. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Report IDs/evidence preserved; incident relationships, work-order links, statuses, notifications and analytical counts require reconciled updates.
- **Expected user feedback** — Explain association/merge/reversal state without losing original references.
- **Contextual analytics and quality indicators** — Duplicate rates, unique confirmations, incident versus report counts and merge reversals.
- **Audit and decision history** — Match basis, actor, approvals, prior/new links and correction history. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible side-by-side textual comparison and map alternative; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — Only scoped redacted evidence; restricted links never leak via previews.
- **Successful completion conditions** — Correct association/merge or unresolved distinction with full traceability.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Many-to-many work impact, count recalculation and reversal state rules pending Batch 04E.

## MJ07 — Evidence privacy review, anonymization and controlled disclosure

- **Primary and supporting actors** — Explicitly granted R09/R10 privacy reviewer; purpose-authorized original viewer.
- **Operational objective** — Release only evidence safe for its intended audience.
- **Entry points and triggering conditions** — New photo/voice evidence, anonymization exception or disclosure request.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`evidence_privacy.review`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`evidence_unredacted.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`evidence_redacted.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`reporter_identity.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.16](../requirements/authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization), [A03.06](../requirements/authority-functional-requirements.md#a0306--privacy-safe-evidence-review), [C04.14](../requirements/citizen-functional-requirements.md#c0414--protect-report-evidence-and-identity), [S22](../requirements/shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC17](../requirements/access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [GV21](../requirements/governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance).
- **Required information and evidence** — Restricted original, privacy-processing output, face/plate findings, audience and purpose.

**Main successful interaction flow**

1. Verify explicit original-access purpose.
2. Inspect permitted original.
3. Review face and vehicle plate anonymization and other sensitive content.
4. Approve only privacy-safe derivative for eligible viewers.
5. Record decision.

- **Alternative paths** — Poor-quality image may need safe follow-up; incomplete or failed anonymization keeps disclosure blocked; manual correction remains authorized path.
- **Error, cancellation and recovery** — Accidental exposure concern triggers approved incident process; revoked access clears caches/previews; failure preserves original under restricted storage. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Original and redacted derivative remain distinct; no published evidence until authorized processing.
- **Expected user feedback** — Processing pending, approved redacted or blocked state, without showing original to unauthorized viewers.
- **Contextual analytics and quality indicators** — Privacy-processing exceptions and evidence-quality limitations, with no unverified automation success claim.
- **Audit and decision history** — Reviewer, purpose, affected derivative, processing/version and disclosure decision. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible descriptions/audio alternatives and responsive privacy review; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — No original in unauthorized previews, notifications, exports or local caches; simulated redaction is not production privacy.
- **Successful completion conditions** — Disclosure-ready derivative or blocked exception recorded.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Redaction quality, disclosure field rules, retention and accidental-disclosure response pending.

## MJ08 — Reporter trust, abuse detection and authorized reporting restrictions

- **Primary and supporting actors** — R09/R10 trust reviewer; explicitly granted R10 restriction actor.
- **Operational objective** — Assess suspected abuse without penalizing ordinary reporting difficulty.
- **Entry points and triggering conditions** — Repeated suspicious reports, inappropriate evidence or appeal.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`reporter_trust.review`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`reporting_restrictions.apply`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`appeals.decide`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.17](../requirements/authority-functional-requirements.md#a0917--review-reporter-trust-and-suspected-abuse), [A09.18](../requirements/authority-functional-requirements.md#a0918--apply-authorized-reporting-restrictions), [A09.19](../requirements/authority-functional-requirements.md#a0919--appeals-and-independent-review).
- **Permission and extension references** — Permissions above; [AC17](../requirements/access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and evidence** — Permitted trust signals, report/evidence history, context, reasons and prior restrictions.

**Main successful interaction flow**

1. Review explainable signals and alternative causes.
2. Distinguish weak evidence from deliberate abuse.
3. Gather authorized case basis.
4. If eligible R10 applies reasoned restriction.
5. Offer review/appeal path.

- **Alternative paths** — Low AI confidence, GPS error, weak connectivity or a rejection alone never triggers sanction; uncertain conduct stays under review.
- **Error, cancellation and recovery** — Missing policy/grant or conflicted case blocks restriction; failed service leaves account state unchanged; cancel preserves history. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Trust finding and reporting restriction are separate; account suspension requires different permission/process.
- **Expected user feedback** — Reasoned case status and permitted citizen notice without exposing trust internals.
- **Contextual analytics and quality indicators** — Suspected patterns, restrictions and appeal outcomes with false-positive/context caveats; no invented score.
- **Audit and decision history** — Evidence basis, actor, policy, scope, duration only if approved, review and correction history. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible case timeline and explanation controls; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — Purpose-limited reporter identity; no automatic profile surveillance or unapproved score.
- **Successful completion conditions** — Authorized review or restriction with traceable appeal path.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Restriction threshold/duration, identity fields, reviewer chain and appeal exceptions pending.

## MJ09 — Moderation appeals, escalated review and decision correction

- **Primary and supporting actors** — Eligible R09/R10 independent reviewer; original decision-maker for evidence only.
- **Operational objective** — Resolve appeal fairly while preserving prior decision.
- **Entry points and triggering conditions** — Citizen appeal, escalated restriction or corrected evidence.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`appeals.decide`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`reports.approve`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`reports.reject`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`reports.reclassify`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.19](../requirements/authority-functional-requirements.md#a0919--appeals-and-independent-review), [A09.20](../requirements/authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history), [C06.16](../requirements/citizen-functional-requirements.md#c0616--appeal-a-moderation-decision).
- **Permission and extension references** — Permissions above; [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and evidence** — Original decision/reason, appeal submission, new evidence, reviewer identity and current policy.

**Main successful interaction flow**

1. Check appeal eligibility and independent reviewer assignment.
2. Read original and new evidence within scope.
3. Record uphold/correct/return decision with reason.
4. Apply any separate authorized report correction.
5. Notify safely.

- **Alternative paths** — Unavailable independent reviewer remains pending/escalated; original actor is not presented as independent; missing evidence prompts request.
- **Error, cancellation and recovery** — Expired session or changed grant blocks decision; concurrent correction requires refresh; cancellation preserves prior outcome. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Original outcome and appeal history stay intact; resulting report/incident corrections are separate accepted decisions.
- **Expected user feedback** — Appeal pending, decided or awaiting review without silent overwrite.
- **Contextual analytics and quality indicators** — Appeal outcomes, rework, decision reversals and reviewer workload with complexity context.
- **Audit and decision history** — Original decision, appeal reference, reviewer independence, reason, authorization and resulting correction. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible chronological record and evidence alternatives; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — No internal notes/private evidence in citizen response; case privacy persists.
- **Successful completion conditions** — Independent eligible appeal decision accepted or explicitly pending.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Appeal deadlines, eligible reviewer exceptions and decision correction powers pending.

## MJ10 — Moderation quality assurance, verification analytics and decision history

- **Primary and supporting actors** — R10 supervisor; R13 analyst with explicit grants; authorized audit reviewer.
- **Operational objective** — Review consistency and model/data limitations without unscoped surveillance.
- **Entry points and triggering conditions** — Quality review, backlog concern or periodic analysis.
- **Authentication and permission prerequisites** — Shared access safeguards apply. Required actions: [`analytics.view`](../requirements/permissions-matrix.md#analytics-and-reporting), [`analytics.drilldown`](../requirements/permissions-matrix.md#analytics-and-reporting), [`audit.view`](../requirements/permissions-matrix.md#governance-audit-and-privacy), [`moderation.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals); each is available only to its catalogue-eligible role under current conditions.
- **Organization, jurisdiction, assignment and record scope** — Active authorized organization and assigned case/queue, with applicable jurisdiction and field limits. Linked reports, incidents, assets and work orders require their own eligible scope; changing active context invalidates old results.
- **Baseline requirement references** — [A09.20](../requirements/authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history), [A08.23](../requirements/authority-functional-requirements.md#a0823--moderation-and-verification-performance), [A08.24](../requirements/authority-functional-requirements.md#a0824--ai-assessment-quality-and-model-performance), [A08.30](../requirements/authority-functional-requirements.md#a0830--data-quality-and-analytical-limitations), [A12.04](../requirements/authority-functional-requirements.md#a1204--scoped-audit-log-exploration).
- **Permission and extension references** — Permissions above; [AC17](../requirements/access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV19](../requirements/governance-requirements.md#gv19--audit-record-integrity-and-authorized-access), [GV20](../requirements/governance-requirements.md#gv20--institutional-oversight-and-fair-performance-comparisons).
- **Required information and evidence** — Scoped report/incident metrics, reviewer workload, reasons, AI outcomes, reference labels and data gaps.

**Main successful interaction flow**

1. Choose authorized scope/period.
2. Inspect volume/backlog and verification patterns.
3. Compare with case complexity.
4. Review permitted decision history.
5. Identify quality issue and authorized follow-up.
6. Document limitations.

- **Alternative paths** — No validated reference labels means no defensible precision/recall/F1; sparse cases do not support reviewer ranking.
- **Error, cancellation and recovery** — Stale/partial data shows coverage; denied drilldown remains closed; failed export requires own authorization; cancel changes no decisions. An unaccepted cancellation leaves the prior accepted record intact.
- **Entity relationships and state changes** — Read/quality review does not edit audit or reverse decisions; correction uses separate permission.
- **Expected user feedback** — Definitions, denominator, freshness and uncertainty; distinguish reports from incidents.
- **Contextual analytics and quality indicators** — Incoming volume, ageing, outcomes, requests, duplicates, duration, reclassification, privacy exceptions, appeals, AI corrections and quality limits.
- **Audit and decision history** — Access purpose and case references; ordinary audit records remain immutable in UI. Apply the shared audit boundary.
- **Accessibility and responsive considerations** — Accessible tables/charts and non-visual summaries, desktop/tablet/mobile; retain visible focus and reduced-motion support.
- **Privacy and safety considerations** — No confidential identity/evidence leakage via aggregates or exports.
- **Successful completion conditions** — Scoped quality finding/report with stated limits.
- **Frontend, mock-service and backend integration boundaries** — Future frontend controls and reproducible stateful mocks may demonstrate pending, accepted, denied and failed outcomes. Trusted backend services must enforce identity, scope, concurrency, evidence processing, verification, associations and audit; AI inference and anonymization are deferred. No production outcome follows from a frontend-only simulation.
- **Outstanding decisions** — Metric definitions, model evaluation and comparison policy pending Batch 06.

## Reconciliation and later decisions

Preserve the seven [Batch 03C issues](../requirements/governance-requirements.md#reconciliation-register), seven [Batch 04A topics](citizen-user-journeys.md#reconciliation-for-later-batches) and eight [Batch 04B topics](authority-user-journeys.md#reconciliation-and-outstanding-decisions). No earlier source document is revised in this batch.

| New issue | Affected journeys and source | Proposed later reconciliation |
| --- | --- | --- |
| Location correction authority | MJ05; A09.11, A09.13; `reports.reclassify`, `report_associations.edit` | Confirm whether a bounded location correction is part of reclassification/association or needs an additional permission and field policy. Do not infer broad report editing. |
| Merge reversal effects | MJ06; A09.14–A09.15, A03.20, A05.04 | Define atomic preservation/restoration of report associations, unique confirmations, linked work orders, statuses, notifications and historical counts in Batch 04E. |
| Decision correction powers | MJ04, MJ09; A09.09–A09.11, A09.19 | Define who can reverse or supersede an accepted report decision after appeal, with separate permissions and historical traceability. Appeal permission alone is not a blanket report edit. |
| Privacy-case access and disclosure | MJ07; A09.16, S22, GV21 | Confirm original evidence/identity fields, manual review, failed redaction response and derivative release policy. Existing GR04 remains unresolved; do not disclose fields from a privacy-review grant alone. |
| Trust and restriction policy | MJ08; A09.17–A09.19 | Define evidence standards, reporter notice, restriction scope/duration and independent review. No automatic trust score, AI-confidence sanction or unapproved suspension. |
| AI evaluation meaning | MJ03, MJ10; A08.24, A09.06–A09.07, A11.05–A11.07 | Define the prior 85% pothole detection target's dataset, denominator, evaluation method and error categories in Batch 06. It is not a per-report confidence cutoff; precision/recall/F1 require validated labels. |
| Urgent safety route | MJ01–MJ04; A03.18, A09.02, GV17 | Approve escalation/fallback for critical reports when AI or ordinary moderation review is unavailable; no automatic verification or emergency-service claim. |

Missing predictions, model errors, unsupported categories, poor evidence, conflicting predictions and human corrections must remain distinguishable. Exact queue prioritization, confidence thresholds, evidence requirements, appeal eligibility/deadlines, retention and disclosure policy, merge transitions and model performance remain open. Detailed lifecycle transitions and DI01–DI18 are reserved for Batch 04E. Governance journeys have not begun.

The approved guest experience remains informational only. Preserve the root PLAN.md guest-map discrepancy and [ESLint compatibility limitation](../implementation/progress.md#eslint-peer-warnings). No baseline requirements, roles, permissions, access scenarios, extensions or earlier journeys are changed. The documentation check validates references and structure only; no application, AI, security, privacy or accessibility tests were executed.
