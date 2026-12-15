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
