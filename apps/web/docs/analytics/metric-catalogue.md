# Metric catalogue

**Batch 06 — 39 proposed metric definitions; product-owner, analytical and service-contract approval pending.** IDs MET01–MET39 are stable draft identifiers, not operational targets. See [analytics and intelligence](analytics-and-intelligence.md), [interface inventory](../requirements/interface-inventory.md), [DI16–DI17](../requirements/data-integrity-requirements.md) and [decision register](../requirements/decision-register.md).

## Calculation and filter contract

Each definition below includes this common contract. Restrict eligible records/fields before aggregation; preserve active organization, jurisdiction, role/mandate and disclosure rules. Canonical incident membership and eligibility use a declared as-of version; historic snapshots remain traceable after corrections. Never sum distinct counts across overlapping groups or average rates without their numerators/denominators. Deduplicate work orders before cost aggregation across many-to-many incident links. Show sample size, missing/excluded count, data coverage, definition/version and selected filter context beside the metric.

Date windows are half-open [start,end) in Africa/Accra presentation time with service timestamps normalized consistently. **Flow** uses the named event timestamp in the window. **Stock** is state at selected as_of; never sum daily stocks as arrivals. **Completion cohort** uses the named accepted endpoint in period and its valid start. **Interval** clips intervals to the window and removes overlaps at the entity/unit level. **Resolution/plan/pair/review/policy cohorts** use the explicitly named anchor and complete eligibility rules below. **Evaluation cohort** uses a frozen run/dataset/model, never mixes labels or versions. **Forecast/scenario** uses declared generation time, cutoff and future horizon, not historical fact.

Geographic filters use the record's authorized location/responsibility effective at the metric event or snapshot; history/current reinterpretation modes must be labeled. Unknown locations are excluded from spatial denominator with visible count, never dropped from non-spatial totals silently. Aggregated public versions require separate disclosure approval; small groups and combined filters follow approved suppression/generalization policy, with no invented threshold.

All sources are future typed services/stateful fixtures. Display source event/update time and ingestion/as_of time; freshness cadence is a service decision, not an invented SLA. Missing required inputs or denominator zero produce unavailable/undefined, not zero. A valid observed zero is shown as zero only with known eligible coverage. Negative/impossible intervals are invalid and counted as exclusions. Quantile interpolation and precision must be fixed in the approved contract; display distributions/median and p90/p95 where noted rather than only means. Ratios are recomputed from pooled eligible components. Predictions and mocks are labeled; no implementation, validated model performance or institutional benchmark is claimed.

## MET01 — Accepted report volume

- **Purpose and unit** — Submission activity. Report / count.
- **Calculation** — Count distinct accepted report IDs.
- **Numerator/denominator** — N=accepted reports; D=not applicable.
- **Inclusion/exclusion** — Accepted submissions; exclude local drafts, queued/unaccepted operations and technical retries; retain rejected/duplicate outcomes as report activity.
- **Timestamps and date/geographic behavior** — submission_accepted_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Reporting service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Volume reflects participation, not physical condition.
- **Recommended visualization** — Line by day with table; accessible table and textual summary required.
- **Requirements and interfaces** — [C04.29](../requirements/citizen-functional-requirements.md#c0429--confirm-submission-and-show-reference), [A08.05](../requirements/authority-functional-requirements.md#a0805--citizen-report-volume-analysis); DSH03 ANA05 in the interface inventory.

## MET02 — Unique incident volume

- **Purpose and unit** — Distinct issue creation. Incident / count.
- **Calculation** — Count distinct canonical incident IDs created in period under selected as-of association version.
- **Numerator/denominator** — N=canonical created incidents; D=not applicable.
- **Inclusion/exclusion** — Exclude uncreated suggestions and merged aliases from current count; retain historical/as-of totals and disclose merge corrections.
- **Timestamps and date/geographic behavior** — incident_created_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Incident/merge ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Creation is not verified engineering finding; compare verification mix.
- **Recommended visualization** — Line and category bars; accessible table and textual summary required.
- **Requirements and interfaces** — [A03.05](../requirements/authority-functional-requirements.md#a0305--associated-reports-and-unique-confirmations), [A08.06](../requirements/authority-functional-requirements.md#a0806--unique-incident-volume-analysis); INC01 ANA06 in the interface inventory.

## MET03 — Unique eligible confirmations

- **Purpose and unit** — Independent participation per issue. Incident-reporter pair / count.
- **Calculation** — Count distinct eligible (incident_id, reporter_id) pairs; per incident count distinct eligible reporters.
- **Numerator/denominator** — N=eligible unique pairs; D=not applicable.
- **Inclusion/exclusion** — Approved eligibility only; one reporter once per incident; exclude revoked/ineligible confirmations; deduplicate after merge.
- **Timestamps and date/geographic behavior** — confirmation_accepted_at plus as_of eligibility; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Confirmation/identity eligibility service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Not total reports and not automatic priority; population coverage unknown.
- **Recommended visualization** — Distribution and incident table; accessible table and textual summary required.
- **Requirements and interfaces** — [C04.23](../requirements/citizen-functional-requirements.md#c0423--confirm-an-existing-incident), [A03.05](../requirements/authority-functional-requirements.md#a0305--associated-reports-and-unique-confirmations), [A08.21](../requirements/authority-functional-requirements.md#a0821--citizen-participation-and-confirmations); INC05 ANA21 in the interface inventory.

## MET04 — Active incident backlog

- **Purpose and unit** — Outstanding eligible issues. Incident / count.
- **Calculation** — Count canonical incidents in approved active-state set at as_of.
- **Numerator/denominator** — N=active issues; D=not applicable.
- **Inclusion/exclusion** — Exclude closed/invalid duplicates; temporary expiry and rejected applicability require approved active set; hold/transferred ownership as of snapshot.
- **Timestamps and date/geographic behavior** — as_of and state event time; Stock contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Incident state ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Missing state is unknown; backlog is not incident arrivals.
- **Recommended visualization** — Status bars and trend snapshots; accessible table and textual summary required.
- **Requirements and interfaces** — [A02.06](../requirements/authority-functional-requirements.md#a0206--unresolved-incident-backlog), [A08.08](../requirements/authority-functional-requirements.md#a0808--incident-status-and-backlog-analysis); DSH06 ANA08 in the interface inventory.

## MET05 — Backlog age

- **Purpose and unit** — Age of unresolved work. Active incident cycle / elapsed hours.
- **Calculation** — as_of minus current cycle start; show median, p90 and distribution; retain original lifetime separately.
- **Numerator/denominator** — N=valid active-cycle durations; D=count valid durations for coverage, not a rate.
- **Inclusion/exclusion** — Current active cycles only; reopen starts separately recorded cycle; exclude invalid/missing timestamps and show their count.
- **Timestamps and date/geographic behavior** — cycle_started_at, original_reported_at, as_of; Stock contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Versioned incident event ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Aging does not justify expiry of permanent defects; no SLA target assumed.
- **Recommended visualization** — Histogram plus ordered backlog table; accessible table and textual summary required.
- **Requirements and interfaces** — [A02.07](../requirements/authority-functional-requirements.md#a0207--backlog-ageing), [A08.09](../requirements/authority-functional-requirements.md#a0809--backlog-ageing-analysis); DSH07 ANA09 in the interface inventory.

## MET06 — Severity and priority distribution

- **Purpose and unit** — Compare physical risk and response order. Incident / count and percent.
- **Calculation** — Separate counts by approved severity and priority values; each share = group count / eligible scoped incidents.
- **Numerator/denominator** — N=group count; D=eligible incidents for each field.
- **Inclusion/exclusion** — Use authorized assessed values; unknown severity/priority shown separately; do not combine into one score.
- **Timestamps and date/geographic behavior** — assessment_effective_at and as_of; Stock contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Assessment/priority history; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Confidence is not severity; critical safety outweighs volume alone.
- **Recommended visualization** — Separate aligned bars; accessible table and textual summary required.
- **Requirements and interfaces** — [A03.11](../requirements/authority-functional-requirements.md#a0311--assess-incident-severity), [A03.12](../requirements/authority-functional-requirements.md#a0312--assess-incident-priority), [A08.07](../requirements/authority-functional-requirements.md#a0807--category-and-severity-analysis); INC11 INC12 ANA07 in the interface inventory.

## MET07 — Response and acknowledgement time

- **Purpose and unit** — Time to accepted acknowledgement. Incident first cycle / hours.
- **Calculation** — first_acknowledged_at minus incident_reported_at; median, p90 and full distribution.
- **Numerator/denominator** — N=valid elapsed observations; D=valid acknowledged incidents; show missing/unacknowledged coverage separately.
- **Inclusion/exclusion** — Acknowledgements in period; one first accepted event per first cycle; exclude negative/missing times; never treat unacknowledged as zero.
- **Timestamps and date/geographic behavior** — incident_reported_at, first_acknowledged_at; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Incident acknowledgement ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Choice of reported versus routed anchor is proposed; handoff delay visible separately, no target.
- **Recommended visualization** — Distribution with cohort table; accessible table and textual summary required.
- **Requirements and interfaces** — [A03.08](../requirements/authority-functional-requirements.md#a0308--acknowledge-an-incident), [A08.13](../requirements/authority-functional-requirements.md#a0813--response-and-acknowledgement-performance); DSH11 ANA13 in the interface inventory.

## MET08 — Resolution time

- **Purpose and unit** — Time until independent resolution. Incident cycle / hours.
- **Calculation** — resolution_verified_at minus cycle_started_at; median, p90 and distribution.
- **Numerator/denominator** — N=valid cycle durations; D=valid verified cycles.
- **Inclusion/exclusion** — Verified cycles ending in period; initial and reopened cycles shown separately; exclude missing/negative durations; incomplete cycles remain censored backlog.
- **Timestamps and date/geographic behavior** — cycle_started_at, resolution_verified_at; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Independent resolution/event ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Not work completion or closure time; successful-only cohort bias must accompany backlog view.
- **Recommended visualization** — Distribution and period trend; accessible table and textual summary required.
- **Requirements and interfaces** — [A03.23](../requirements/authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents), [A08.14](../requirements/authority-functional-requirements.md#a0814--resolution-time-analysis); DSH11 ANA14 in the interface inventory.

## MET09 — Verification rate

- **Purpose and unit** — Share of decided reports human-verified. Report / percent.
- **Calculation** — 100 × reports with accepted human verification outcome / eligible decided reports.
- **Numerator/denominator** — N=human-verified reports; D=eligible decided reports.
- **Inclusion/exclusion** — Distinct report IDs with final/current decision as of cutoff; show approve/reject/inconclusive mix; exclude pending from denominator but publish pending count.
- **Timestamps and date/geographic behavior** — verification_decision_at; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Moderation decision ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Definition of verified outcomes requires policy; not accuracy or reviewer quality.
- **Recommended visualization** — Stacked outcomes plus denominator; accessible table and textual summary required.
- **Requirements and interfaces** — [A09.08](../requirements/authority-functional-requirements.md#a0908--human-verification-across-categories), [A08.23](../requirements/authority-functional-requirements.md#a0823--moderation-and-verification-performance); MOD08 ANA23 in the interface inventory.

## MET10 — Work completion count and mix

- **Purpose and unit** — Accepted independently reviewed work. Work order / count.
- **Calculation** — Count distinct independently approved work orders by preventive/corrective/emergency purpose.
- **Numerator/denominator** — N=approved work orders; D=not applicable.
- **Inclusion/exclusion** — Exclude submitted-only completion and returned rework; count job once at approved cycle under selected policy; mixed purpose needs classification rule.
- **Timestamps and date/geographic behavior** — repair_approval_at; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Work/review service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Not closed incidents or number of physical defects repaired.
- **Recommended visualization** — Purpose bars and trend; accessible table and textual summary required.
- **Requirements and interfaces** — [A05.22](../requirements/authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [A05.23](../requirements/authority-functional-requirements.md#a0523--maintenance-performance-analytics), [A08.16](../requirements/authority-functional-requirements.md#a0816--preventive-versus-corrective-maintenance-analysis); MNT22 ANA16 in the interface inventory.

## MET11 — On-time completion

- **Purpose and unit** — Schedule adherence without invented SLA. Work order / percent.
- **Calculation** — 100 × independently approved jobs whose recorded completion_at <= frozen approved due_at / eligible approved jobs with valid due_at.
- **Numerator/denominator** — N=on-time eligible jobs; D=approved jobs with valid frozen schedule.
- **Inclusion/exclusion** — Use approved schedule baseline frozen before execution; exclude cancelled/unscheduled/invalid timestamps; show coverage and reschedule history.
- **Timestamps and date/geographic behavior** — completion_at, repair_approval_at, frozen_due_at; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Schedule/completion/review ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Definition proposed; retrospective rescheduling cannot silently improve result; no service target.
- **Recommended visualization** — On-time/late bars and duration distribution; accessible table and textual summary required.
- **Requirements and interfaces** — [A05.09](../requirements/authority-functional-requirements.md#a0509--maintenance-schedule-and-calendar), [A05.17](../requirements/authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling), [A08.15](../requirements/authority-functional-requirements.md#a0815--maintenance-completion-and-overdue-work-analysis); MNT09 ANA15 in the interface inventory.

## MET12 — Maintenance delay duration

- **Purpose and unit** — Understand recorded execution waits. Work order delay episode / hours.
- **Calculation** — Sum non-overlapping accepted delay intervals clipped to selected period; median episode duration by reason.
- **Numerator/denominator** — N=interval hours; D=eligible episodes for distribution.
- **Inclusion/exclusion** — Authorized delay reasons; open interval ends at as_of; exclude overlapping double counts and invalid times; disclose missing reasons.
- **Timestamps and date/geographic behavior** — delay_started_at, delay_ended_at/as_of; Interval contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Work hold/progress ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Delay cause is recorded explanation, not proven causal attribution.
- **Recommended visualization** — Reason bars and interval table; accessible table and textual summary required.
- **Requirements and interfaces** — [A05.17](../requirements/authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling), [A08.15](../requirements/authority-functional-requirements.md#a0815--maintenance-completion-and-overdue-work-analysis); MNT17 ANA15 in the interface inventory.

## MET13 — Reopening rate

- **Purpose and unit** — Review post-resolution failures or renewed issues. Incident resolved cohort / percent.
- **Calculation** — 100 × distinct cohort incidents with authorized reopening in approved follow-up window / eligible resolved cohort with complete observation window.
- **Numerator/denominator** — N=reopened incidents; D=fully observed eligible resolved incidents.
- **Inclusion/exclusion** — One incident once; feedback alone excluded; require approved follow-up window and observation completeness; if unset show counts only.
- **Timestamps and date/geographic behavior** — resolution_verified_at, reopened_at, as_of; Resolution cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Incident/reassessment ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Window and same-issue definition pending; no automatic reopening threshold.
- **Recommended visualization** — Cohort table and trend with coverage; accessible table and textual summary required.
- **Requirements and interfaces** — [A03.23](../requirements/authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents), [A08.22](../requirements/authority-functional-requirements.md#a0822--repair-feedback-and-reopening-analysis); INC23 ANA22 in the interface inventory.

## MET14 — Recurring defect occurrence

- **Purpose and unit** — Identify repeat defects separately from reopening. Asset/road-section category / count or rate pending.
- **Calculation** — Count distinct new verified incident IDs following a prior resolved comparable issue on same approved asset/section/category within approved window.
- **Numerator/denominator** — N=eligible recurrence events; D=not defined until population coverage approved.
- **Inclusion/exclusion** — Exclude aliases and reopened same-incident cycle; require validated physical matching, window and source coverage; otherwise show candidate recurrence only.
- **Timestamps and date/geographic behavior** — new_verified_at, prior_resolution_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Asset/incident history; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Same location alone does not prove recurrence; rate unresolved.
- **Recommended visualization** — Asset history table and scoped map; accessible table and textual summary required.
- **Requirements and interfaces** — [A06.09](../requirements/authority-functional-requirements.md#a0609--asset-incidents-and-recurring-defects), [A08.12](../requirements/authority-functional-requirements.md#a0812--recurring-infrastructure-defect-analysis); AST09 ANA12 in the interface inventory.

## MET15 — Geographic issue density

- **Purpose and unit** — Locate concentrations of reported issues. Approved grid/area / incidents per km².
- **Calculation** — Canonical eligible incident count / valid area km²; show raw reports separately.
- **Numerator/denominator** — N=eligible incidents; D=valid covered area.
- **Inclusion/exclusion** — Use approved projection/area and uncertainty; exclude unlocated from geometry but show count; filter authorized disclosure level; minimum disclosure policy pending.
- **Timestamps and date/geographic behavior** — incident_created_at or explicit as_of snapshot; Geographic contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Geospatial/incident service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Reporting density is not validated road condition; coverage/population bias remains.
- **Recommended visualization** — Map only with accessible ranked table; accessible table and textual summary required.
- **Requirements and interfaces** — [A04.09](../requirements/authority-functional-requirements.md#a0409--infrastructure-hotspot-analysis), [A04.10](../requirements/authority-functional-requirements.md#a0410--incident-density-visualization), [A08.10](../requirements/authority-functional-requirements.md#a0810--geographic-distribution-and-hotspot-analysis); GEO08 ANA10 in the interface inventory.

## MET16 — Validated asset condition distribution

- **Purpose and unit** — Review actual assessed infrastructure state. Asset / count by condition class.
- **Calculation** — Count distinct eligible assets by latest valid authorized condition assessment at as_of.
- **Numerator/denominator** — N=assets per class; D=assessed eligible assets; unknown coverage separate.
- **Inclusion/exclusion** — Use approved condition scheme/version; no invented numerical index; exclude obsolete invalid assessments; show unassessed assets.
- **Timestamps and date/geographic behavior** — condition_observed_at, approved_at, as_of; Stock contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Asset/assessment service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Condition scheme and validity period require engineering approval.
- **Recommended visualization** — Class bars and asset map/table; accessible table and textual summary required.
- **Requirements and interfaces** — [A06.07](../requirements/authority-functional-requirements.md#a0607--asset-condition-assessment), [A08.11](../requirements/authority-functional-requirements.md#a0811--road-and-asset-condition-analysis); AST07 ANA11 in the interface inventory.

## MET17 — Inspection coverage

- **Purpose and unit** — Compare inspected scope with approved plan. Inspection target / percent.
- **Calculation** — 100 × distinct eligible planned targets with accepted findings / distinct eligible planned targets due in selected period.
- **Numerator/denominator** — N=targets inspected; D=approved due targets.
- **Inclusion/exclusion** — Freeze plan version; cancellation/partial findings policy explicit; missing plan denominator means undefined; no-report asset inspections included.
- **Timestamps and date/geographic behavior** — planned_due_at, findings_accepted_at; Plan cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Inspection/planning service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Not road-network coverage unless complete authoritative target population exists.
- **Recommended visualization** — Coverage bars and target table; accessible table and textual summary required.
- **Requirements and interfaces** — [A05.10](../requirements/authority-functional-requirements.md#a0510--schedule-inspections), [A05.11](../requirements/authority-functional-requirements.md#a0511--record-inspection-findings), [A08.17](../requirements/authority-functional-requirements.md#a0817--inspection-coverage-and-findings-analysis); INS14 ANA17 in the interface inventory.

## MET18 — Inspection findings mix

- **Purpose and unit** — Understand observations and assessment limits. Inspection finding / count.
- **Calculation** — Count accepted findings by approved category, evidence status and condition class.
- **Numerator/denominator** — N=findings; D=eligible accepted findings for optional shares.
- **Inclusion/exclusion** — Distinguish preliminary and engineering-authorized; multiple findings per inspection; show unit explicitly.
- **Timestamps and date/geographic behavior** — findings_accepted_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Inspection/assessment service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Findings count is not distinct incidents or assets.
- **Recommended visualization** — Category bars and detail table; accessible table and textual summary required.
- **Requirements and interfaces** — [A05.11](../requirements/authority-functional-requirements.md#a0511--record-inspection-findings), [A08.17](../requirements/authority-functional-requirements.md#a0817--inspection-coverage-and-findings-analysis); INS02 ANA17 in the interface inventory.

## MET19 — Asset deterioration

- **Purpose and unit** — Compare compatible assessments. Asset assessment pair / change.
- **Calculation** — Compare consecutive valid assessments under same approved scale; show class transitions; numeric delta only if validated comparable scale exists.
- **Numerator/denominator** — N=compatible assessment pairs; D=eligible pairs for transition shares.
- **Inclusion/exclusion** — Exclude incompatible versions/units and unknown dates; retain original observations; selection requires both baseline and follow-up.
- **Timestamps and date/geographic behavior** — baseline_observed_at, followup_observed_at; Pair cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Asset assessment history; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — No engineering scoring formula invented; observation intervals vary.
- **Recommended visualization** — Transition table or small-multiple trends; accessible table and textual summary required.
- **Requirements and interfaces** — [A06.12](../requirements/authority-functional-requirements.md#a0612--monitor-asset-deterioration), [A08.26](../requirements/authority-functional-requirements.md#a0826--predictive-deterioration-analysis); AST12 ANA26 in the interface inventory.

## MET20 — Team workload

- **Purpose and unit** — Reveal assignments and capacity conflicts. Team / assigned jobs or approved effort hours.
- **Calculation** — Count active assigned work orders per team; effort sum only when approved comparable estimates exist.
- **Numerator/denominator** — N=active jobs/effort; D=not applicable; capacity ratio only with approved available hours.
- **Inclusion/exclusion** — Use current assignment snapshot; shared assignment must disclose membership/multiplicity; exclude cancelled jobs; no employee surveillance.
- **Timestamps and date/geographic behavior** — assignment_effective_at, as_of; Stock contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Team/assignment service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Job counts do not imply equal complexity or individual productivity.
- **Recommended visualization** — Team bars and assignment table; accessible table and textual summary required.
- **Requirements and interfaces** — [A07.11](../requirements/authority-functional-requirements.md#a0711--team-workload-distribution), [A08.19](../requirements/authority-functional-requirements.md#a0819--resource-capacity-and-utilization-analysis); RES11 ANA19 in the interface inventory.

## MET21 — Resource utilization

- **Purpose and unit** — Review eligible use against availability. Equipment/resource / percent.
- **Calculation** — 100 × approved used resource-hours / approved available resource-hours over same period.
- **Numerator/denominator** — N=valid used hours; D=valid available hours.
- **Inclusion/exclusion** — Distinct resources; remove overlapping use intervals; include downtime per approved capacity policy; missing capacity yields undefined.
- **Timestamps and date/geographic behavior** — use interval, availability interval; Interval contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Equipment/allocation service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — No capacity guarantees; policy must define downtime and compatible units.
- **Recommended visualization** — Utilization bars with coverage table; accessible table and textual summary required.
- **Requirements and interfaces** — [A07.12](../requirements/authority-functional-requirements.md#a0712--resource-utilization-analytics), [A08.19](../requirements/authority-functional-requirements.md#a0819--resource-capacity-and-utilization-analysis); RES12 ANA19 in the interface inventory.

## MET22 — Material allocation and consumption

- **Purpose and unit** — Compare commitments with actual use. Material/unit/work order / quantity.
- **Calculation** — Sum accepted allocated quantity and actual consumption separately by compatible material/unit; variance = actual - allocated.
- **Numerator/denominator** — N=quantities; D=not applicable.
- **Inclusion/exclusion** — No cross-unit sum without approved conversion; exclude rejected/reversed entries from current total but preserve correction history.
- **Timestamps and date/geographic behavior** — allocation_at, consumption_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Material ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Consumption is not procurement or stock valuation; corrections affect as-of totals.
- **Recommended visualization** — Paired bars and ledger table; accessible table and textual summary required.
- **Requirements and interfaces** — [A07.09](../requirements/authority-functional-requirements.md#a0709--material-allocation-and-consumption), [A05.14](../requirements/authority-functional-requirements.md#a0514--allocate-equipment-and-materials); RES09 MNT14 in the interface inventory.

## MET23 — Estimated allocated and actual expenditure

- **Purpose and unit** — Understand cost basis and completeness. Work order / GHS.
- **Calculation** — Sum each accepted cost basis separately; actual minus approved estimate only for matched complete records.
- **Numerator/denominator** — N=GHS per basis; D=not applicable.
- **Inclusion/exclusion** — Deduplicate shared jobs; exclude unaccepted entries; incomplete costs stay missing, not zero; no fabricated accounting allocations.
- **Timestamps and date/geographic behavior** — estimate_version_at, allocation_at, expenditure_at; Flow or explicit snapshot contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Cost/work ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Not financial accounts or procurement spend; basis/date differences visible.
- **Recommended visualization** — Paired bars and cost table; accessible table and textual summary required.
- **Requirements and interfaces** — [A05.18](../requirements/authority-functional-requirements.md#a0518--estimate-maintenance-costs), [A05.19](../requirements/authority-functional-requirements.md#a0519--record-actual-maintenance-expenditure), [A08.18](../requirements/authority-functional-requirements.md#a0818--maintenance-expenditure-and-cost-analysis); RES13 ANA18 in the interface inventory.

## MET24 — Cost per completed repair

- **Purpose and unit** — Assess cost across comparable approved work. Independently approved work order / GHS per job.
- **Calculation** — Sum accepted complete actual cost of eligible approved jobs / count of those same jobs.
- **Numerator/denominator** — N=complete actual GHS; D=eligible approved jobs with complete cost.
- **Inclusion/exclusion** — Completion cohort by approval date; incomplete costs excluded with coverage count; do not multiply cost by linked incidents; compare similar work scope.
- **Timestamps and date/geographic behavior** — repair_approval_at, expenditure recorded through as_of; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Work/review/cost service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Repair means work-order unit here, not pothole or incident; delay in cost recording biases cohort.
- **Recommended visualization** — Distribution and comparable-job table; accessible table and textual summary required.
- **Requirements and interfaces** — [A05.22](../requirements/authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [A08.18](../requirements/authority-functional-requirements.md#a0818--maintenance-expenditure-and-cost-analysis); MNT22 ANA18 in the interface inventory.

## MET25 — Contractor outcomes

- **Purpose and unit** — Review scoped delivery with case context. Contractor/job / distributions.
- **Calculation** — Group MET11, MET12 and review-return counts by assigned contractor with workload/type context.
- **Numerator/denominator** — N/D=underlying metric populations; never average percentages unweighted.
- **Inclusion/exclusion** — Only eligible assigned work; comparable scope and sample coverage; no invented composite rank.
- **Timestamps and date/geographic behavior** — Underlying outcome timestamps; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Contractor/work/review services; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — No contract penalty or unadjusted league table; job mix differs.
- **Recommended visualization** — Small multiples and cohort table; accessible table and textual summary required.
- **Requirements and interfaces** — [A07.05](../requirements/authority-functional-requirements.md#a0705--contractor-assignments-and-performance), [A08.15](../requirements/authority-functional-requirements.md#a0815--maintenance-completion-and-overdue-work-analysis); RES05 ANA15 in the interface inventory.

## MET26 — Moderation backlog and review duration

- **Purpose and unit** — Understand pending case work. Case / count and hours.
- **Calculation** — Count open eligible cases at as_of; decision_at - review_started_at for decided cases, median/p90.
- **Numerator/denominator** — N=pending cases or valid durations; D=eligible decided cases for duration coverage.
- **Inclusion/exclusion** — Separate awaiting evidence/independent reviewer; exclude invalid times; do not represent total queue wait as active review time.
- **Timestamps and date/geographic behavior** — review_started_at, decision_at, as_of; Stock plus completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Moderation case ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — One report can have review cycles; episode unit explicit; targets unapproved.
- **Recommended visualization** — Age distribution and workload table; accessible table and textual summary required.
- **Requirements and interfaces** — [A09.01](../requirements/authority-functional-requirements.md#a0901--moderation-operations-overview), [A09.20](../requirements/authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history), [A08.23](../requirements/authority-functional-requirements.md#a0823--moderation-and-verification-performance); MOD01 MOD20 in the interface inventory.

## MET27 — Moderation decision patterns

- **Purpose and unit** — Review decisions without simplistic quality ranking. Report decision / count and percent.
- **Calculation** — Count accepted approve/reject/evidence-request/reclassification outcomes by current or historical view; state chosen mode.
- **Numerator/denominator** — N=outcome count; D=eligible decisions in same view.
- **Inclusion/exclusion** — Preserve original versus superseding decisions; distinguish distinct reports from decision events; show complexity and category.
- **Timestamps and date/geographic behavior** — decision_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Moderation decision ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Approval rate alone is not reviewer quality.
- **Recommended visualization** — Outcome bars and decision table; accessible table and textual summary required.
- **Requirements and interfaces** — [A09.09](../requirements/authority-functional-requirements.md#a0909--approve-a-report), [A09.10](../requirements/authority-functional-requirements.md#a0910--reject-a-report-with-a-reason), [A09.11](../requirements/authority-functional-requirements.md#a0911--reclassify-a-report), [A09.12](../requirements/authority-functional-requirements.md#a0912--request-additional-evidence), [A09.20](../requirements/authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history); MOD09 MOD10 MOD20 in the interface inventory.

## MET28 — Duplicate association and merge corrections

- **Purpose and unit** — Assess matching outcomes. Association/merge operation / count.
- **Calculation** — Count accepted association, merge and reversal events separately; canonical incident counts from MET02.
- **Numerator/denominator** — N=events per type; D=not applicable.
- **Inclusion/exclusion** — Idempotent retries excluded; reversal does not delete original event; no distinct-defect automatic merge.
- **Timestamps and date/geographic behavior** — operation_accepted_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Association/merge ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Event volume is not unique defect volume or verified match accuracy.
- **Recommended visualization** — Operation trend and impact table; accessible table and textual summary required.
- **Requirements and interfaces** — [A09.14](../requirements/authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents), [A09.15](../requirements/authority-functional-requirements.md#a0915--correct-or-reverse-a-merge); MOD14 MOD15 in the interface inventory.

## MET29 — Privacy processing exceptions

- **Purpose and unit** — Review disclosure blockers. Evidence processing job / count and percent.
- **Calculation** — Count failed/incomplete processing jobs; share = unresolved exception jobs / eligible attempted jobs as of cutoff.
- **Numerator/denominator** — N=unresolved exception jobs; D=eligible attempted jobs.
- **Inclusion/exclusion** — Deduplicate retry job lineage for current outcome; show event versus evidence counts separately; exclude unauthorized evidence content.
- **Timestamps and date/geographic behavior** — processing_started_at, completed_at, as_of; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Privacy processing metadata; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — No claim of anonymization quality from success status alone.
- **Recommended visualization** — Exception table and trend; accessible table and textual summary required.
- **Requirements and interfaces** — [A09.16](../requirements/authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization), [A11.13](../requirements/authority-functional-requirements.md#a1113--privacy-processing-monitoring); MOD16 PLT13 in the interface inventory.

## MET30 — Appeal outcomes

- **Purpose and unit** — Review reconsidered decisions. Appeal / count and percent.
- **Calculation** — Count accepted upheld/corrected/returned outcomes; share by eligible decided appeals.
- **Numerator/denominator** — N=outcome appeals; D=decided eligible appeals.
- **Inclusion/exclusion** — Pending independent reviewer excluded from denominator but shown; preserve original decision and reviewer independence metadata.
- **Timestamps and date/geographic behavior** — appeal_decided_at; Completion cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Appeal/decision service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Appeal rate is not misconduct; eligibility and case mix matter.
- **Recommended visualization** — Outcome bars with pending table; accessible table and textual summary required.
- **Requirements and interfaces** — [A09.19](../requirements/authority-functional-requirements.md#a0919--appeals-and-independent-review), [A09.20](../requirements/authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history); MOD19 MOD20 in the interface inventory.

## MET31 — AI precision

- **Purpose and unit** — Evaluate false-positive behavior. Matched pothole detection / ratio.
- **Calculation** — TP / (TP + FP).
- **Numerator/denominator** — N=true positive detections; D=all evaluated positive detections.
- **Inclusion/exclusion** — Frozen labeled evaluation set and model version; one-to-one matching and score selection protocol approved; duplicates counted according to protocol; no denominator means undefined.
- **Timestamps and date/geographic behavior** — evaluation_run_at; dataset observation dates; Evaluation cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Validated evaluation artifacts; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Not per-report confidence; dataset leakage and selection bias must be reviewed.
- **Recommended visualization** — Precision/recall table and error examples; accessible table and textual summary required.
- **Requirements and interfaces** — [A08.24](../requirements/authority-functional-requirements.md#a0824--ai-assessment-quality-and-model-performance), [A11.06](../requirements/authority-functional-requirements.md#a1106--ai-model-versions-and-evaluation); ANA24 PLT06 in the interface inventory.

## MET32 — AI recall and proposed detection target

- **Purpose and unit** — Measure detection of actual labeled potholes. Ground-truth pothole / ratio.
- **Calculation** — TP / (TP + FN); proposed target >= 85% subject to source/protocol confirmation.
- **Numerator/denominator** — N=matched actual potholes; D=all eligible actual potholes.
- **Inclusion/exclusion** — Approved ground-truth annotation, matching tolerance, inclusion and evaluation split; missing labels invalidate estimate.
- **Timestamps and date/geographic behavior** — evaluation_run_at and dataset dates; Evaluation cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Validated evaluation artifacts; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Original wording unavailable for independent verification; treat target as proposed recall, never confidence or certified accuracy.
- **Recommended visualization** — Recall with dataset coverage and uncertainty table; accessible table and textual summary required.
- **Requirements and interfaces** — [A08.24](../requirements/authority-functional-requirements.md#a0824--ai-assessment-quality-and-model-performance), [A11.06](../requirements/authority-functional-requirements.md#a1106--ai-model-versions-and-evaluation); ANA24 PLT06 in the interface inventory.

## MET33 — AI F1 and error analysis

- **Purpose and unit** — Balance evaluated detection errors. Evaluation run / ratio and counts.
- **Calculation** — F1 = 2PR/(P+R) when defined; separately publish TP, FP, FN and error categories.
- **Numerator/denominator** — N/D=precision/recall components; publish raw counts.
- **Inclusion/exclusion** — Same model/dataset/protocol as MET31–32; undefined input yields unavailable F1; stratify supported road/image conditions without leaking identities.
- **Timestamps and date/geographic behavior** — evaluation_run_at; Evaluation cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Validated evaluation artifacts; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — No automatic retraining or validated accuracy claim; uncertainty method pending.
- **Recommended visualization** — Error matrix/count table with stratified bars; accessible table and textual summary required.
- **Requirements and interfaces** — [A08.24](../requirements/authority-functional-requirements.md#a0824--ai-assessment-quality-and-model-performance), [A09.07](../requirements/authority-functional-requirements.md#a0907--ai-confidence-and-limitations), [A11.06](../requirements/authority-functional-requirements.md#a1106--ai-model-versions-and-evaluation); ANA24 MOD07 PLT06 in the interface inventory.

## MET34 — Human corrections of model output

- **Purpose and unit** — Understand disagreements requiring review. Reviewed prediction / count and percent.
- **Calculation** — Count explicit human corrections / eligible predictions receiving human review.
- **Numerator/denominator** — N=corrected reviewed predictions; D=reviewed eligible predictions.
- **Inclusion/exclusion** — Missing/unsupported predictions separate; human decision not automatically ground truth; record model version, prediction time and review outcome.
- **Timestamps and date/geographic behavior** — prediction_at, human_review_at; Review cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — AI prediction/human review ledger; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Disagreement is not evaluated error until reference validation.
- **Recommended visualization** — Correction trend and case table; accessible table and textual summary required.
- **Requirements and interfaces** — [A09.06](../requirements/authority-functional-requirements.md#a0906--review-pothole-ai-assessments), [A09.07](../requirements/authority-functional-requirements.md#a0907--ai-confidence-and-limitations), [A09.08](../requirements/authority-functional-requirements.md#a0908--human-verification-across-categories); MOD06 MOD07 MOD08 in the interface inventory.

## MET35 — Service-level and governance exceptions

- **Purpose and unit** — Identify policy-defined exceptions. Eligible incident/work/case / count and percent.
- **Calculation** — Apply approved policy version to eligible records; count exceptions; rate = exceptions / eligible evaluated records.
- **Numerator/denominator** — N=policy exceptions; D=records with applicable valid policy/data.
- **Inclusion/exclusion** — No policy/target means not evaluable; retain historical version and unresolved scope; do not infer legal compliance.
- **Timestamps and date/geographic behavior** — policy_effective_at, event times, as_of; Policy cohort contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Policy/operational/audit services; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Targets and mandates remain unapproved; governance interpretation needs review.
- **Recommended visualization** — Exception table and policy-version breakdown; accessible table and textual summary required.
- **Requirements and interfaces** — [A12.06](../requirements/authority-functional-requirements.md#a1206--service-level-compliance-monitoring), [A12.07](../requirements/authority-functional-requirements.md#a1207--escalation-and-unresolved-exception-oversight), [A10.19](../requirements/authority-functional-requirements.md#a1019--configure-service-levels-and-escalations); GOV06 GOV07 CFG06 in the interface inventory.

## MET36 — Platform health and data quality

- **Purpose and unit** — Identify technical gaps in evidence. Service request/dataset / rates and latency.
- **Calculation** — Error rate = failed eligible requests / total eligible requests; latency median/p95; data completeness = present valid required fields / expected required fields.
- **Numerator/denominator** — N/D=explicit request/field populations; zero denominator undefined.
- **Inclusion/exclusion** — Define service boundary, timeout classification and required-field schema; exclude synthetic probes only under declared policy; show synthetic data separately.
- **Timestamps and date/geographic behavior** — request_started_at/ended_at, source_updated_at, ingestion_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Sanitized telemetry and quality metadata; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — No uptime/capacity budget or monitoring implementation claimed; missing telemetry not healthy zero.
- **Recommended visualization** — Time series and exception/coverage table; accessible table and textual summary required.
- **Requirements and interfaces** — [A11.02](../requirements/authority-functional-requirements.md#a1102--service-availability-and-health), [A11.03](../requirements/authority-functional-requirements.md#a1103--application-error-monitoring), [A11.04](../requirements/authority-functional-requirements.md#a1104--performance-and-capacity-monitoring), [A11.08](../requirements/authority-functional-requirements.md#a1108--data-quality-monitoring), [S28](../requirements/shared-functional-requirements.md#s28--application-error-reporting-and-observability-interfaces); PLT02 PLT03 PLT04 PLT08 in the interface inventory.

## MET37 — Active citizen contributors

- **Purpose and unit** — Measure reporting participation. Eligible reporter / count.
- **Calculation** — Count distinct eligible reporter IDs with accepted report or confirmation in period.
- **Numerator/denominator** — N=unique eligible reporters; D=not applicable; population participation rate unresolved.
- **Inclusion/exclusion** — Deduplicate across incidents; exclude test identities and ineligible actions under approved policy; never expose identity in aggregate.
- **Timestamps and date/geographic behavior** — submission/confirmation_accepted_at; Flow contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Scoped report/confirmation service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Not unique incident confirmations; no population denominator or representative sample assumed.
- **Recommended visualization** — Trend and privacy-safe area table; accessible table and textual summary required.
- **Requirements and interfaces** — [A08.21](../requirements/authority-functional-requirements.md#a0821--citizen-participation-and-confirmations), [C07.11](../requirements/citizen-functional-requirements.md#c0711--responsible-contribution-recognition); ANA21 in the interface inventory.

## MET38 — Predicted deterioration and maintenance demand

- **Purpose and unit** — Explore future scenarios. Asset/area/horizon / predicted class or demand unit.
- **Calculation** — Use explicitly versioned validated-model contract when available; mock values remain simulated; model equation and calibration unresolved.
- **Numerator/denominator** — N/D=model-dependent, not approved.
- **Inclusion/exclusion** — Only declared input scope, forecast horizon, model/version and uncertainty; no forecast when required inputs unavailable.
- **Timestamps and date/geographic behavior** — prediction_generated_at, input_cutoff_at, forecast_horizon; Forecast contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Replaceable mock or future validated prediction service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — No operational decision or accuracy guarantee; distinguish estimated baseline from predicted output.
- **Recommended visualization** — Forecast interval line or scenario table; accessible table and textual summary required.
- **Requirements and interfaces** — [A08.26](../requirements/authority-functional-requirements.md#a0826--predictive-deterioration-analysis), [A08.27](../requirements/authority-functional-requirements.md#a0827--maintenance-demand-and-workload-forecasting); ANA26 ANA27 in the interface inventory.

## MET39 — Prescriptive maintenance scenario comparison

- **Purpose and unit** — Compare candidate interventions for human review. Scenario / compatible cost capacity and outcome units.
- **Calculation** — Compare scenario outputs against a declared baseline under identical assumptions; optimization/objective function unresolved.
- **Numerator/denominator** — N/D=per underlying metric; no composite score without approval.
- **Inclusion/exclusion** — Use same scope/horizon/input version; distinguish observed constraints, estimated costs and simulated outcomes; exclude infeasible options explicitly.
- **Timestamps and date/geographic behavior** — scenario_generated_at, input_cutoff_at, horizon; Scenario contract above, with authorized event/snapshot geography. Never combine incompatible scopes.
- **Aggregation and missing data** — Common contract; retain entity-level observations/components for deduplication and distributions. Missing inputs/invalid duration/zero denominator are unavailable with visible coverage.
- **Source and freshness** — Replaceable scenario service; service/fixture provenance, version, updated_at and as_of required; live integration/cadence pending.
- **Interpretation and limitations** — Recommendations do not assign work or set priority; approval required for consequential decisions.
- **Recommended visualization** — Comparison table with uncertainty and constraints; accessible table and textual summary required.
- **Requirements and interfaces** — [A08.28](../requirements/authority-functional-requirements.md#a0828--prescriptive-maintenance-and-resource-scenarios); ANA28 ANA33 in the interface inventory.
