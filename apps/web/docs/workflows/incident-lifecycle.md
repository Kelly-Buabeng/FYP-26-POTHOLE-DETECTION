# Incident lifecycle

This document records approved, planned citizen and authority workflows from Batch 01. See the [requirements register](../requirements/README.md) for provenance and status and the [reporting taxonomy](../requirements/reporting-taxonomy.md) for issue classification, reporting fields and submission safety.

## Reports, incidents and work orders

| Record | Meaning |
| --- | --- |
| Report | An individual submission containing observations and any supporting evidence. Preserve original submissions and evidence, including when a report is associated with an existing incident. |
| Incident | A distinct infrastructure issue associated with one or more reports. Its operational state tracks how the issue is handled through verification, routing, maintenance and closure. |
| Work order | A maintenance record with its own state for assigned work and execution. Scheduling, work progress and reported repair completion inform incident progress. Incident resolution requires independent authorized verification. |

## Primary stages

1. Reported.
2. Under verification.
3. Verified.
4. Routed.
5. Acknowledged.
6. Assessment scheduled.
7. Prioritized.
8. Assigned.
9. Repair scheduled.
10. In progress.
11. Repair completed.
12. Resolution verified.
13. Closed.

The stages describe the primary path from initial report to incident closure. Temporary hazards may follow alternative paths. Detailed transitions and the permissions to perform them remain open.

## Alternative states

- Rejected.
- Duplicate.
- Expired.
- Transferred.
- Awaiting resources.
- On hold.
- Escalated.
- Reopened.

Record report outcomes, such as a duplicate submission, separately from incident operational states and work-order states. Batch 01 records the approved alternative labels. Their full applicability and transition rules remain open.

## Duplicate matching and confirmations

- Consider geographic proximity, category, subtype, asset association, evidence, active status and whether the reports describe the same physical defect. Distinct nearby potholes must never be merged automatically.
- Let citizens confirm an existing incident, indicate a different issue or express uncertainty.
- Additional reports can contribute evidence and increase incident priority. Count each eligible reporter once per incident in unique confirmation metrics.
- Preserve the original submissions, evidence and audit history through authorized merges. Support correction and preserve a record of merge corrections.

## Severity

Severity describes the physical defect and its immediate impact. These levels are conceptual planning definitions. Certified engineering thresholds and engineering measurements are outside this batch.

| Level | Classification | Definition |
| --- | --- | --- |
| 1 | Minor | Early deterioration or low immediate impact. |
| 2 | Low | Limited immediate safety or operational impact. |
| 3 | Moderate | Material infrastructure defect or disruption. |
| 4 | High | Significant safety or operational risk. |
| 5 | Critical | Immediate threat to life, major infrastructure failure or comparable urgent danger. |

Citizens provide observations. Where applicable, AI assessments are simulated during frontend development. Authorized personnel retain responsibility for verified assessments.

## Priority

Priority determines the order of response. Consider physical severity, safety implications, unique eligible confirmations, road importance, exposure, time unresolved, sensitive locations, deterioration, accessibility implications and verification confidence.

Additional independent confirmations can increase priority. Critical safety takes precedence over reporting volume. Report count alone must never place a minor issue ahead of a critical one. Record the reasons for authorized priority overrides and retain their history. Numerical weights, scoring formulas and service-level durations remain open.

## Verification and closure

- Pothole assessment is the initial AI use case. Keep other categories reportable and subject to human verification. Low AI confidence alone must never cause automatic rejection. Treat AI confidence and physical severity as separate assessments. An unavailable AI assessment alone must never delay a critical hazard.
- Complete privacy processing before disclosing evidence to viewers without permission to see unredacted material. Protect personal reporter information.
- Require independent authorized verification of repair completion before accepting resolution. Preserve separation of duties between completion and approval.
- Citizen repair feedback may trigger reassessment. Reopening requires a separate decision.
- Temporary hazards may expire under approved policies with reconfirmation. A lapse in reporting activity must never be the sole reason a permanent infrastructure defect expires.
- Preserve audit history for transfers, overrides, merge corrections and resolution decisions.

## Citizen-facing status

Communicate successful submission, pending verification, acknowledgement, planned action, work underway, resolution verification, closure and requests for additional information. Successful submission requires service acceptance. Protect confidential authority notes and personal reporter information when communicating progress. Exact mappings from operational stages and alternative states to citizen-facing statuses remain open.

## Implementation boundaries

Use realistic, stateful mock services in future frontend implementation. Real authorization, routing, AI inference, duplicate detection, evidence anonymization and maintenance services remain integration dependencies. Frontend simulations represent workflow behavior only. Production security and institutional services require real integration.

## Batch 04E proposed reconciliation

The approved labels above remain the sole incident-state vocabulary. Everything in this extension is a **proposed transition contract pending policy approval**, not an exhaustive approved engine. The earlier “remain open” statements describe Batch 01; this section supplies reviewable proposals without changing their approval status. Unlisted or unresolved transitions are denied until an approved rule and service contract exist. See [DI01–DI18](../requirements/data-integrity-requirements.md) and the [decision register](../requirements/decision-register.md).

### Transition contract

Each row also requires AUTH, ORG, applicable RESP/ASSIGN/FIELDS, FLOW and LOG from the unchanged [permission matrix](../requirements/permissions-matrix.md). Actor eligibility and action permission must come from the same scoped grant. An operational event does not grant its issuer another entity's state permission. Notifications occur only after service acceptance, only to eligible parties, with citizen-safe wording; delayed/failed delivery is distinct from failed state change. Audit every decision with actor/context, before/after state, evidence/reason, approval/policy version, time, outcome and correlation. For every row, missing grants/evidence or stale versions leave accepted state intact; preserve permitted input and reauthorize retry with idempotency. No queued action is shown accepted. This common notification/audit/failure contract is part of every row.

| Source | Destination | Trigger | Eligible actor | Permission and scope | Preconditions | Evidence/reason | Resulting entity changes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| None | Reported | Accepted issue registration | Trusted issue service; initiating citizen R02/authorized personnel | citizen_reports.create; incident-create mapping unresolved | Accepted submission or authorized operational finding; distinguish an incident from merely a report | Original observation/reference | Create/link issue record; preserve report and optional asset |
| Reported | Under verification | Eligible case picked up | Assigned R09/R10 | reports.verify; report-to-incident projection pending | Human review assignment and privacy-safe evidence | Review reference | Create verification case; incident remains distinct |
| Under verification | Verified | Human verification accepted | Eligible R09; conditional R04/R10 | reports.verify | Sufficient approved human assessment; low AI confidence not rejection | Findings/reason | Record verified issue and assessment provenance |
| Verified | Routed | Routing decision accepted | Trusted routing service / authorized routing operator unresolved | routing policy execution contract unresolved | Approved routing version and responsible destination | Policy/destination reference | Set routing outcome without changing ownership history |
| Routed | Acknowledged | Responsible authority acknowledges | R03; conditional R07 | incidents.acknowledge | Active responsibility and eligible state | Acknowledgement basis | Record acknowledgment timestamp |
| Acknowledged | Assessment scheduled | Inspection appointment accepted | R03/R05; conditional R04/R07 | inspections.schedule | Eligible responsibility/assignment; inspection assignment coverage pending | Schedule and purpose | Link distinct inspection record |
| Assessment scheduled | Prioritized | Assessment and priority decision accepted | R03; conditional R05/R07 | incident_priority.assess | Findings available under approved policy; severity separate | Priority basis and policy | Store separate severity/priority decisions; no numeric formula |
| Prioritized | Assigned | Eligible incident assignment | R03; conditional R05/R07 | incidents.assign | Eligible assignee and responsibility scope | Assignment reason | Change incident assignment; work order assignment separate |
| Assigned | Repair scheduled | Relevant work schedule accepted | R05; conditional R07 | maintenance_schedules.edit plus incident_status.change; joint projection pending | Linked work, dependencies, resources and scope validated | Schedule/work references | Update relevant work schedule and separately authorized incident state |
| Repair scheduled | In progress | Linked work execution confirmed | Assigned R05/R06; eligible incident-state actor separately | work_progress.record plus incident_status.change; no contractor incident grant implied | Work assignment/current state and scoped incident updater | Progress evidence | Work progress event; incident projection separately validated |
| In progress | Repair completed | Required repair scope reported complete | Assigned R05/R06; eligible incident actor separately | work_completion.submit plus incident_status.change; projection pending | Evidence for relevant jobs/defects; submission is not approval | Completion evidence | Pending independent repair review; no closure |
| Repair completed | Resolution verified | Independent repair and issue verification accepted | Conditional independent R04/R07 | repair_completion.approve and incident_resolution.verify | Independent actor; all relevant defects/jobs evaluated, no unresolved blocking defect | Review/findings and link coverage | Store distinct repair review and resolution verification |
| Resolution verified | Closed | Eligible closure decision accepted | Conditional R03/R07 | incidents.close | Current verification still valid and permitted closure policy | Closure reason/verification reference | Close incident only; retain linked records |
| Under verification | Rejected | Authorized rejection of issue/report applicability | Conditional R09/R10 | reports.reject; incident applicability unresolved | Reasoned human decision; label must identify report versus incident | Rejection reason | Report outcome recorded; incident transition requires reconciled policy |
| Reported / Under verification | Duplicate | Same physical issue confirmed | Conditional R03/R09/R10 | report_associations.edit or incidents.merge as appropriate | Distinct nearby defects excluded; original IDs preserved | Match basis | Associate report or merge incident with ledger, not delete original |
| Active eligible temporary hazard | Expired | Approved expiry/reconfirmation decision | Conditional R03/R09/R10 | temporary_hazards.expire | Only eligible temporary hazard; permanent defects never age out solely from inactivity | Policy and reconfirmation evidence | Expiry decision retained; entity applicability pending |
| Active eligible state | Transferred | Authorized inter-authority handoff | Conditional R03/R07 | incidents.transfer | Authorized sending/receiving contexts; accepted destination | Handoff reason/acceptance | Preserve ownership, assignments and visibility history |
| Assigned / Repair scheduled / In progress | Awaiting resources | Approved resource wait | R03; conditional R05/R07 | incident_status.change; work_orders.hold for work separately | Resource shortfall and eligible state; no automatic cross-entity mutation | Shortage reason | Reasoned hold with prior active state stored |
| Active eligible state | On hold | Approved operational hold | R03; conditional R05/R07 | incident_status.change; work hold separate | Eligible reason and current permission | Hold reason | Preserve prior state and outstanding work |
| Active eligible state | Escalated | Authorized safety/operational escalation | R03; conditional R04/R05/R07/R09/R10 | incidents.escalate | Eligible scope and escalation policy; urgency not a bypass | Safety/exception reason | Escalation history; base work/incident progress retained |
| Closed | Reopened | Authorized reassessment finds unresolved/recurrent same issue | Eligible authority to be approved | incident_status.change proposed; explicit reopen grant coverage unresolved | Human reassessment and accepted reason; feedback alone insufficient | New evidence and prior closure reference | New incident cycle/history; no silent rewrite of old closure |
| On hold / Awaiting resources / Escalated / Transferred / Reopened | Eligible prior/next principal state | Hold lifted, handoff accepted or reassessment complete | Actor eligible for exact target action | Target-specific permission plus current scope; mapping pending | Service confirms latest state and prerequisites; no automatic return | Resume/handoff/reassessment reason | Retain episode history and separately reconcile linked jobs |
| Duplicate | Corrected original active state | Authorized merge reversal | Conditional R10 | incident_merges.reverse | Reversible ledger; related work/count impacts reviewed | Correction basis | Restore accepted links/history via atomic reconciliation; state choice pending |
| Temporary verified hazard | Resolution verified | Authorized confirmation hazard no longer present | Conditional independent R04/R07 | incident_resolution.verify | Approved temporary path; no repair work required when appropriate | Independent resolution evidence | Verified resolution without fabricated work order |

### Proposed citizen-facing mapping

These messages describe the eligible citizen-visible entity and do not disclose confidential notes, other reporters or unredacted evidence. Show last accepted update/freshness; do not disguise offline queue as submission.

| Internal incident state | Proposed citizen communication | Qualification |
| --- | --- | --- |
| Reported | Submission received | Only after accepted report; incident creation/association may still be pending. |
| Under verification | Pending verification | Expose only approved scope and confirmed service outcome. |
| Verified | Verified issue | Expose only approved scope and confirmed service outcome. |
| Routed | Sent to responsible authority | Expose only approved scope and confirmed service outcome. |
| Acknowledged | Acknowledged | Expose only approved scope and confirmed service outcome. |
| Assessment scheduled | Assessment planned | Expose only approved scope and confirmed service outcome. |
| Prioritized | Action being prioritized | Expose only approved scope and confirmed service outcome. |
| Assigned | Responsible team assigned | Expose only approved scope and confirmed service outcome. |
| Repair scheduled | Repair planned | Expose only approved scope and confirmed service outcome. |
| In progress | Work underway | Expose only approved scope and confirmed service outcome. |
| Repair completed | Repair reported complete; verification pending | Completion alone is not closure or independent approval. |
| Resolution verified | Resolution verified | Expose only approved scope and confirmed service outcome. |
| Closed | Closed | Expose only approved scope and confirmed service outcome. |
| Rejected | Report not accepted; safe reason and eligible review path | Confirm entity applicability; detailed message/eligibility approval remains pending. |
| Duplicate | Linked to an existing issue; retain own report reference | Confirm entity applicability; detailed message/eligibility approval remains pending. |
| Expired | Temporary issue expired under approved policy | Confirm entity applicability; detailed message/eligibility approval remains pending. |
| Transferred | Responsibility transferred; accepted destination only | Confirm entity applicability; detailed message/eligibility approval remains pending. |
| Awaiting resources | Action awaiting resources | Confirm entity applicability; detailed message/eligibility approval remains pending. |
| On hold | Action on hold; approved public explanation | Confirm entity applicability; detailed message/eligibility approval remains pending. |
| Escalated | Issue escalated for further attention | Confirm entity applicability; detailed message/eligibility approval remains pending. |
| Reopened | Issue under renewed review | Confirm entity applicability; detailed message/eligibility approval remains pending. |

Requests for more information are a report/case event, not a new incident state. Pending delivery does not mean the decision was rejected. Citizen feedback may request reassessment but never automatically reopen a closed incident.

### Separate proposed entity lifecycles

These state names are proposals for their own entities, not additions to the incident labels. Each transition requires the referenced action, current scope, reason/evidence where applicable, audit and the failure contract above.

| Entity | Proposed path and branches | Gates and relationship effects |
| --- | --- | --- |
| Citizen report | Local draft → queued → synchronizing → accepted → under review → approved/rejected; failed sync or conflict returns to authorized retry; withdrawal requested → decided under policy | citizen_reports.create/withdraw; reports.approve/reject. Preserve original. Approval associates to existing incident or permits separately governed creation; never always create a new issue. |
| Verification/moderation case | Open → assigned/in review → awaiting evidence → decision recorded; escalated or returned for further review as approved | reports.verify/evidence_quality.assess/report_evidence.request. Queue assignment contract unresolved. Model output is supporting data, not state authority. |
| Infrastructure incident | Exactly the principal and alternative labels above | Governed by transition matrix; independent resolution and closure required. |
| Inspection | Proposed → scheduled/assigned → executing → findings submitted → reviewed; incomplete/unsafe/deferred → revised plan | inspections.schedule/record and assessments.record. Assignment and final acceptance permission coverage unresolved; no inspector repair-approval default. |
| Work order | Draft/proposed → created → assigned/scheduled → executing → completion submitted → independently approved; held/rescheduled/cancelled or returned for rework branches | work_orders.create/edit/assign/hold/cancel, maintenance_schedules.edit, work_progress.record, work_completion.submit. Approved review alone cannot close all linked incidents. |
| Repair completion review | Pending → in review → approved or returned; incomplete evidence → awaiting evidence; new submission creates traceable review cycle | repair_completion.approve/return, INDEP. Same human cannot independently approve their repair even under another role. |
| Appeal | Submitted → eligibility/assignment review → independent review → upheld/corrected/returned; awaiting evidence or independent reviewer remains pending | citizen_review.request and appeals.decide; correction needs its own exact action grant. Preserve original decision and any approved independence exception. |
| Reassessment request | Submitted → triaged → assessment pending → assessed → accepted action or declined with reason | citizen_review.request; authorized assessment/reopening/closure actions separately. No automatic state change from citizen feedback. |

### Merge, reversal and linked work reconciliation

Preserve immutable original report IDs/evidence and a ledger of before/after incident associations. Compare geography, time, category/subtype, asset, active status and physical identity; nearby distinct defects are not automatically merged. Compute unique eligible reporter confirmations as a set per resulting incident, not summed report counts. Additional evidence may affect priority but cannot override critical safety merely through volume.

Before merge/reversal, review linked inspections, assignments, work orders, unresolved defects and notifications. Keep many-to-many incident/work-order links with explicit scope-of-repair coverage. Never discard a shared job or duplicate its expenditure on every incident. Record accepted relationship changes and historical/as-of analytic versions; corrections may recalculate current counts but do not erase previously published decision context. Reversal restores only validated eligible relationships; conflicts remain unresolved for authorized correction. A completed job with incomplete linked jobs or unresolved defects cannot establish incident resolution. Preventive work may link assets without a report/incident. Failed verification returns work for rework under its own lifecycle and preserves original review evidence.

### Open transition decisions

Approve entity schemas, transition actors/grants, incident creation/routing execution, case/inspection assignment, reopening, hold resumption, temporary expiry/reconfirmation, notification wording and merge reversal rules before production. Exact error handling for unavailable audit services and critical safety remains a policy/service decision; no blanket privileged exception is invented. These proposals support frontend fixtures but do not claim production enforcement.
