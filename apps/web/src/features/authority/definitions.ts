// Mirrors the proposed metric catalogue for the in-app definition inspector.
export const definitions = {
  MET01: [
    "Accepted report volume",
    "Count distinct accepted report IDs.",
    "Accepted submissions. Exclude local drafts, queued/unaccepted operations and technical retries. Retain rejected/duplicate outcomes as report activity.",
  ],
  MET02: [
    "Unique incident volume",
    "Count distinct canonical incident IDs created in period under selected as-of association version.",
    "Exclude uncreated suggestions and merged aliases from current count. Retain historical/as-of totals and disclose merge corrections.",
  ],
  MET03: [
    "Unique eligible confirmations",
    "Count distinct eligible (incident_id, reporter_id) pairs. Per incident count distinct eligible reporters.",
    "Approved eligibility only. One reporter once per incident. Exclude revoked/ineligible confirmations. Deduplicate after merge.",
  ],
  MET04: [
    "Active incident backlog",
    "Count canonical incidents in approved active-state set at as_of.",
    "Exclude closed/invalid duplicates. Temporary expiry and rejected applicability require approved active set. Hold/transferred ownership as of snapshot.",
  ],
  MET05: [
    "Backlog age",
    "as_of minus current cycle start. Show median, p90 and distribution. Retain original lifetime separately.",
    "Current active cycles only. Reopen starts separately recorded cycle. Exclude invalid/missing timestamps and show their count.",
  ],
  MET06: [
    "Severity and priority distribution",
    "Separate counts by approved severity and priority values. Each share = group count / eligible scoped incidents.",
    "Use authorized assessed values. Unknown severity/priority shown separately. Do not combine into one score.",
  ],
  MET07: [
    "Response and acknowledgement time",
    "first_acknowledged_at minus incident_reported_at. Median, p90 and full distribution.",
    "Acknowledgements in period. One first accepted event per first cycle. Exclude negative/missing times. Never treat unacknowledged as zero.",
  ],
  MET08: [
    "Resolution time",
    "resolution_verified_at minus cycle_started_at. Median, p90 and distribution.",
    "Verified cycles ending in period. Initial and reopened cycles shown separately. Exclude missing/negative durations. Incomplete cycles remain censored backlog.",
  ],
  MET09: [
    "Verification rate",
    "100 × reports with accepted human verification outcome / eligible decided reports.",
    "Distinct report IDs with final/current decision as of cutoff. Show approve/reject/inconclusive mix. Exclude pending from denominator but publish pending count.",
  ],
  MET10: [
    "Work completion count and mix",
    "Count distinct independently approved work orders by preventive/corrective/emergency purpose.",
    "Exclude submitted-only completion and returned rework. Count job once at approved cycle under selected policy. Mixed purpose needs classification rule.",
  ],
  MET11: [
    "On-time completion",
    "100 × independently approved jobs whose recorded completion_at <= frozen approved due_at / eligible approved jobs with valid due_at.",
    "Use approved schedule baseline frozen before execution. Exclude cancelled/unscheduled/invalid timestamps. Show coverage and reschedule history.",
  ],
  MET12: [
    "Maintenance delay duration",
    "Sum non-overlapping accepted delay intervals clipped to selected period. Median episode duration by reason.",
    "Authorized delay reasons. Open interval ends at as_of. Exclude overlapping double counts and invalid times. Disclose missing reasons.",
  ],
  MET13: [
    "Reopening rate",
    "100 × distinct cohort incidents with authorized reopening in approved follow-up window / eligible resolved cohort with complete observation window.",
    "One incident once. Feedback alone excluded. Require approved follow-up window and observation completeness. If unset show counts only.",
  ],
  MET14: [
    "Recurring defect occurrence",
    "Count distinct new verified incident IDs following a prior resolved comparable issue on same approved asset/section/category within approved window.",
    "Exclude aliases and reopened same-incident cycle. Require validated physical matching, window and source coverage. Otherwise show candidate recurrence only.",
  ],
  MET15: [
    "Geographic issue density",
    "Canonical eligible incident count / valid area km². Show raw reports separately.",
    "Use approved projection/area and uncertainty. Exclude unlocated from geometry but show count. Filter authorized disclosure level. Minimum disclosure policy pending.",
  ],
  MET16: [
    "Validated asset condition distribution",
    "Count distinct eligible assets by latest valid authorized condition assessment at as_of.",
    "Use approved condition scheme/version. No invented numerical index. Exclude obsolete invalid assessments. Show unassessed assets.",
  ],
  MET17: [
    "Inspection coverage",
    "100 × distinct eligible planned targets with accepted findings / distinct eligible planned targets due in selected period.",
    "Freeze plan version. Cancellation/partial findings policy explicit. Missing plan denominator means undefined. No-report asset inspections included.",
  ],
  MET18: [
    "Inspection findings mix",
    "Count accepted findings by approved category, evidence status and condition class.",
    "Distinguish preliminary and engineering-authorized. Multiple findings per inspection. Show unit explicitly.",
  ],
  MET19: [
    "Asset deterioration",
    "Compare consecutive valid assessments under same approved scale. Show class transitions. Numeric delta only if validated comparable scale exists.",
    "Exclude incompatible versions/units and unknown dates. Retain original observations. Selection requires both baseline and follow-up.",
  ],
  MET20: [
    "Team workload",
    "Count active assigned work orders per team. Effort sum only when approved comparable estimates exist.",
    "Use current assignment snapshot. Shared assignment must disclose membership/multiplicity. Exclude cancelled jobs. No employee surveillance.",
  ],
  MET21: [
    "Resource utilization",
    "100 × approved used resource-hours / approved available resource-hours over same period.",
    "Distinct resources. Remove overlapping use intervals. Include downtime per approved capacity policy. Missing capacity yields undefined.",
  ],
  MET22: [
    "Material allocation and consumption",
    "Sum accepted allocated quantity and actual consumption separately by compatible material/unit. Variance = actual - allocated.",
    "No cross-unit sum without approved conversion. Exclude rejected/reversed entries from current total but preserve correction history.",
  ],
  MET23: [
    "Estimated allocated and actual expenditure",
    "Sum each accepted cost basis separately. Actual minus approved estimate only for matched complete records.",
    "Deduplicate shared jobs. Exclude unaccepted entries. Incomplete costs stay missing, not zero. No fabricated accounting allocations.",
  ],
  MET24: [
    "Cost per completed repair",
    "Sum accepted complete actual cost of eligible approved jobs / count of those same jobs.",
    "Completion cohort by approval date. Incomplete costs excluded with coverage count. Do not multiply cost by linked incidents. Compare similar work scope.",
  ],
  MET25: [
    "Contractor outcomes",
    "Group MET11, MET12 and review-return counts by assigned contractor with workload/type context.",
    "Only eligible assigned work. Comparable scope and sample coverage. No invented composite rank.",
  ],
  MET26: [
    "Moderation backlog and review duration",
    "Count open eligible cases at as_of. Decision_at - review_started_at for decided cases, median/p90.",
    "Separate awaiting evidence/independent reviewer. Exclude invalid times. Do not represent total queue wait as active review time.",
  ],
  MET27: [
    "Moderation decision patterns",
    "Count accepted approve/reject/evidence-request/reclassification outcomes by current or historical view. State chosen mode.",
    "Preserve original versus superseding decisions. Distinguish distinct reports from decision events. Show complexity and category.",
  ],
  MET28: [
    "Duplicate association and merge corrections",
    "Count accepted association, merge and reversal events separately. Canonical incident counts from MET02.",
    "Idempotent retries excluded. Reversal does not delete original event. No distinct-defect automatic merge.",
  ],
  MET29: [
    "Privacy processing exceptions",
    "Count failed/incomplete processing jobs. Share = unresolved exception jobs / eligible attempted jobs as of cutoff.",
    "Deduplicate retry job lineage for current outcome. Show event versus evidence counts separately. Exclude unauthorized evidence content.",
  ],
  MET30: [
    "Appeal outcomes",
    "Count accepted upheld/corrected/returned outcomes. Share by eligible decided appeals.",
    "Pending independent reviewer excluded from denominator but shown. Preserve original decision and reviewer independence metadata.",
  ],
  MET31: [
    "AI precision",
    "TP / (TP + FP).",
    "Frozen labeled evaluation set and model version. One-to-one matching and score selection protocol approved. Duplicates counted according to protocol. No denominator means undefined.",
  ],
  MET32: [
    "AI recall and proposed detection target",
    "TP / (TP + FN). Proposed target >= 85% subject to source/protocol confirmation.",
    "Approved ground-truth annotation, matching tolerance, inclusion and evaluation split. Missing labels invalidate estimate.",
  ],
  MET33: [
    "AI F1 and error analysis",
    "F1 = 2PR/(P+R) when defined. Separately publish TP, FP, FN and error categories.",
    "Same model/dataset/protocol as MET31–32. Undefined input yields unavailable F1. Stratify supported road/image conditions without leaking identities.",
  ],
  MET34: [
    "Human corrections of model output",
    "Count explicit human corrections / eligible predictions receiving human review.",
    "Missing/unsupported predictions separate. Human decision not automatically ground truth. Record model version, prediction time and review outcome.",
  ],
  MET35: [
    "Service-level and governance exceptions",
    "Apply approved policy version to eligible records. Count exceptions. Rate = exceptions / eligible evaluated records.",
    "No policy/target means not evaluable. Retain historical version and unresolved scope. Do not infer legal compliance.",
  ],
  MET36: [
    "Platform health and data quality",
    "Error rate = failed eligible requests / total eligible requests. Latency median/p95. Data completeness = present valid required fields / expected required fields.",
    "Define service boundary, timeout classification and required-field schema. Exclude synthetic probes only under declared policy. Show synthetic data separately.",
  ],
  MET37: [
    "Active citizen contributors",
    "Count distinct eligible reporter IDs with accepted report or confirmation in period.",
    "Deduplicate across incidents. Exclude test identities and ineligible actions under approved policy. Never expose identity in aggregate.",
  ],
  MET38: [
    "Predicted deterioration and maintenance demand",
    "Use explicitly versioned validated-model contract when available. Mock values remain simulated. Model equation and calibration unresolved.",
    "Only declared input scope, forecast horizon, model/version and uncertainty. No forecast when required inputs unavailable.",
  ],
  MET39: [
    "Prescriptive maintenance scenario comparison",
    "Compare scenario outputs against a declared baseline under identical assumptions. Optimization/objective function unresolved.",
    "Use same scope/horizon/input version. Distinguish observed constraints, estimated costs and simulated outcomes. Exclude infeasible options explicitly.",
  ],
} as const;
export type MetricId = keyof typeof definitions;
