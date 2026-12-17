# Traceability and final reconciliation

**Batch 07 — Draft specification coverage, not product acceptance or implementation evidence.** Neuvora · Roadwatch Ghana · 16 December 2026.

The supplied consolidated brief and preserved repository documents are the sources for this crosswalk. The [decision register](decision-register.md) holds unresolved approvals and [implementation readiness](../implementation/readiness.md) separates planning from delivery. Stable IDs are not renumbered. The inventory is a set of 479 interface specifications, not 479 routes or independent pages.

## Coverage and source hierarchy

| Register | Count | Canonical source and coverage |
| --- | --- | --- |
| Original team requirements F1–F60 | 60 source slots; details unavailable | The original source is absent from the inspected repository. No original wording, individual title or guessed mapping is supplied. Existing verified repository references remain unchanged; DEC27 blocks complete source reconciliation. |
| Baseline | 380: C127 / A223 / S30 | [Functional register](functional-requirements.md); every atomic ID has interface coverage below |
| Extensions | 63: AC20 / GV25 / DI18 | Separate from baseline; crosswalk below records overlaps and consumers |
| Categories | 22 | [Reporting taxonomy](reporting-taxonomy.md); all retained examples and IDs unchanged |
| Roles | 15 | [Role definitions](roles-and-access-control.md); existing templates unchanged |
| Permissions | 115 | [Permission matrix](permissions-matrix.md); A/C/D allocations and conditions unchanged |
| Access scenarios | 32 | Same matrix; documentation scenarios, not executed authorization tests |
| Journeys | 59: CJ15 / AJ20 / MJ10 / GJ14 | Four canonical journey documents; consumers below |
| Interfaces | 479 in 26 families | [Interface inventory](interface-inventory.md); exact allocations below |
| Metrics | 39 | [Metric catalogue](../analytics/metric-catalogue.md); proposed definitions and provenance |
| Incident lifecycle | 13 principal / 8 alternative labels | [Single lifecycle source](../workflows/incident-lifecycle.md); preserved original plus proposed entity/transition reconciliation |

An approved product/architecture constraint takes precedence over a proposed detail. A source link proves traceability, not acceptance. Protected earlier documents retain historical “future batch/not begun” language as dated delivery records; the current index/readiness supersedes those progress pointers only. No baseline requirement meaning or permission grant is silently corrected.

## Baseline to interface crosswalk

Every baseline requirement is listed once. Interface rows carry purpose, actions, permission context, states and inherited journey context in the inventory; follow those links for the next relationship. Many-to-many coverage is intentional. Shared requirements apply across all modules as well as their SHR reference entries. These are proposed consumers, not proof that every acceptance criterion has been implemented.

| Requirement | Interface consumers |
| --- | --- |
| [A01.01](authority-functional-requirements.md#a0101--dedicated-authority-sign-in) | AUA01 |
| [A01.02](authority-functional-requirements.md#a0102--invitation-only-onboarding) | AUA02 |
| [A01.03](authority-functional-requirements.md#a0103--accept-an-authority-invitation) | AUA03 |
| [A01.04](authority-functional-requirements.md#a0104--email-and-identity-verification) | AUA04 |
| [A01.05](authority-functional-requirements.md#a0105--required-multi-factor-authentication) | AUA05 |
| [A01.06](authority-functional-requirements.md#a0106--password-recovery-and-reset) | AUA06 |
| [A01.07](authority-functional-requirements.md#a0107--organization-association-and-selection) | AUA07, AUA13 |
| [A01.08](authority-functional-requirements.md#a0108--resolve-roles-and-permissions) | AUA08 |
| [A01.09](authority-functional-requirements.md#a0109--resolve-jurisdiction-and-record-scope) | AUA09 |
| [A01.10](authority-functional-requirements.md#a0110--manage-authority-sessions-and-expiry) | AUA10 |
| [A01.11](authority-functional-requirements.md#a0111--handle-restricted-authority-accounts) | AUA11, AUA13 |
| [A01.12](authority-functional-requirements.md#a0112--access-denial-and-destination-recovery) | AUA12 |
| [A02.01](authority-functional-requirements.md#a0201--role-specific-executive-overview) | DSH01 |
| [A02.02](authority-functional-requirements.md#a0202--scoped-operational-kpi-summaries) | DSH02 |
| [A02.03](authority-functional-requirements.md#a0203--report-and-unique-incident-volume) | DSH03 |
| [A02.04](authority-functional-requirements.md#a0204--incident-severity-distribution) | DSH04 |
| [A02.05](authority-functional-requirements.md#a0205--incident-status-distribution) | DSH05 |
| [A02.06](authority-functional-requirements.md#a0206--unresolved-incident-backlog) | DSH06 |
| [A02.07](authority-functional-requirements.md#a0207--backlog-ageing) | DSH07 |
| [A02.08](authority-functional-requirements.md#a0208--reporting-and-incident-trends) | DSH08 |
| [A02.09](authority-functional-requirements.md#a0209--geographic-infrastructure-distribution) | DSH09 |
| [A02.10](authority-functional-requirements.md#a0210--maintenance-performance-summaries) | DSH10 |
| [A02.11](authority-functional-requirements.md#a0211--response-and-resolution-performance) | DSH11 |
| [A02.12](authority-functional-requirements.md#a0212--priority-incidents-and-actionable-exceptions) | DSH12 |
| [A02.13](authority-functional-requirements.md#a0213--dashboard-scope-filters) | DSH13 |
| [A02.14](authority-functional-requirements.md#a0214--period-comparisons-and-drilldown) | DSH13 |
| [A02.15](authority-functional-requirements.md#a0215--dashboard-reporting-and-export) | DSH14 |
| [A03.01](authority-functional-requirements.md#a0301--scoped-incident-register) | INC01 |
| [A03.02](authority-functional-requirements.md#a0302--incident-search) | INC02 |
| [A03.03](authority-functional-requirements.md#a0303--incident-filters-and-sorting) | INC03 |
| [A03.04](authority-functional-requirements.md#a0304--incident-overview-and-details) | INC04 |
| [A03.05](authority-functional-requirements.md#a0305--associated-reports-and-unique-confirmations) | INC05 |
| [A03.06](authority-functional-requirements.md#a0306--privacy-safe-evidence-review) | INC06 |
| [A03.07](authority-functional-requirements.md#a0307--incident-location-and-asset-context) | INC07 |
| [A03.08](authority-functional-requirements.md#a0308--acknowledge-an-incident) | INC08 |
| [A03.09](authority-functional-requirements.md#a0309--schedule-an-incident-assessment) | INC09, INS03 |
| [A03.10](authority-functional-requirements.md#a0310--record-an-infrastructure-assessment) | INC10, INS04, INS13 |
| [A03.11](authority-functional-requirements.md#a0311--assess-incident-severity) | INC11 |
| [A03.12](authority-functional-requirements.md#a0312--assess-incident-priority) | INC12 |
| [A03.13](authority-functional-requirements.md#a0313--record-authorized-priority-overrides) | INC13 |
| [A03.14](authority-functional-requirements.md#a0314--assign-and-reassign-incidents) | INC14 |
| [A03.15](authority-functional-requirements.md#a0315--transfer-incidents-between-authorities) | INC15, INC26 |
| [A03.16](authority-functional-requirements.md#a0316--record-operational-notes) | INC16 |
| [A03.17](authority-functional-requirements.md#a0317--manage-incident-status-transitions) | INC17 |
| [A03.18](authority-functional-requirements.md#a0318--manage-incident-escalations) | INC18 |
| [A03.19](authority-functional-requirements.md#a0319--manage-holds-and-resource-waits) | INC19, INC28 |
| [A03.20](authority-functional-requirements.md#a0320--review-duplicates-and-merge-incidents) | INC20, INC27 |
| [A03.21](authority-functional-requirements.md#a0321--manage-temporary-hazard-expiry-and-reconfirmation) | INC21 |
| [A03.22](authority-functional-requirements.md#a0322--view-linked-maintenance-work-orders) | INC22 |
| [A03.23](authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents) | INC23, INC29, MNT32 |
| [A03.24](authority-functional-requirements.md#a0324--incident-history-and-audit-trail) | INC24 |
| [A03.25](authority-functional-requirements.md#a0325--scoped-incident-export) | INC25, REP02 |
| [A04.01](authority-functional-requirements.md#a0401--scoped-authority-infrastructure-map) | GEO01 |
| [A04.02](authority-functional-requirements.md#a0402--administrative-and-jurisdiction-boundaries) | GEO02 |
| [A04.03](authority-functional-requirements.md#a0403--road-network-and-road-sections) | GEO03 |
| [A04.04](authority-functional-requirements.md#a0404--infrastructure-asset-map) | GEO04 |
| [A04.05](authority-functional-requirements.md#a0405--geographic-incident-search) | GEO05 |
| [A04.06](authority-functional-requirements.md#a0406--category-and-severity-map-filters) | GEO06 |
| [A04.07](authority-functional-requirements.md#a0407--configurable-map-layers) | GEO07 |
| [A04.08](authority-functional-requirements.md#a0408--marker-clustering-and-geographic-aggregation) | GEO08 |
| [A04.09](authority-functional-requirements.md#a0409--infrastructure-hotspot-analysis) | GEO08 |
| [A04.10](authority-functional-requirements.md#a0410--incident-density-visualization) | GEO09 |
| [A04.11](authority-functional-requirements.md#a0411--road-condition-visualization) | GEO10 |
| [A04.12](authority-functional-requirements.md#a0412--historical-geographic-comparisons) | GEO11 |
| [A04.13](authority-functional-requirements.md#a0413--maintenance-activity-map) | GEO12 |
| [A04.14](authority-functional-requirements.md#a0414--geographic-measurement-and-context) | GEO13 |
| [A04.15](authority-functional-requirements.md#a0415--geographic-record-drilldown) | GEO14 |
| [A04.16](authority-functional-requirements.md#a0416--accessible-map-alternatives-and-recovery) | GEO01 |
| [A05.01](authority-functional-requirements.md#a0501--maintenance-operations-overview) | MNT01 |
| [A05.02](authority-functional-requirements.md#a0502--work-order-register) | MNT02 |
| [A05.03](authority-functional-requirements.md#a0503--create-a-work-order) | MNT03, MNT25 |
| [A05.04](authority-functional-requirements.md#a0504--link-incidents-and-work-orders) | MNT04, MNT25, MNT32 |
| [A05.05](authority-functional-requirements.md#a0505--work-order-details-and-history) | MNT05 |
| [A05.06](authority-functional-requirements.md#a0506--preventive-maintenance-planning) | MNT06 |
| [A05.07](authority-functional-requirements.md#a0507--corrective-maintenance-planning) | MNT07 |
| [A05.08](authority-functional-requirements.md#a0508--emergency-maintenance-planning) | MNT08 |
| [A05.09](authority-functional-requirements.md#a0509--maintenance-schedule-and-calendar) | MNT09, MNT28 |
| [A05.10](authority-functional-requirements.md#a0510--schedule-inspections) | INS01, INS07, INS09, MNT10 |
| [A05.11](authority-functional-requirements.md#a0511--record-inspection-findings) | INS02, INS08, INS10–INS13, MNT11 |
| [A05.12](authority-functional-requirements.md#a0512--assign-maintenance-teams) | INS09, MNT12 |
| [A05.13](authority-functional-requirements.md#a0513--assign-contractors) | MNT13 |
| [A05.14](authority-functional-requirements.md#a0514--allocate-equipment-and-materials) | MNT14, MNT27 |
| [A05.15](authority-functional-requirements.md#a0515--work-order-priority-and-dependencies) | MNT15 |
| [A05.16](authority-functional-requirements.md#a0516--track-maintenance-progress) | MNT16 |
| [A05.17](authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling) | MNT17, MNT27, MNT33 |
| [A05.18](authority-functional-requirements.md#a0518--estimate-maintenance-costs) | MNT18 |
| [A05.19](authority-functional-requirements.md#a0519--record-actual-maintenance-expenditure) | MNT19, RES19 |
| [A05.20](authority-functional-requirements.md#a0520--before-and-after-repair-evidence) | MNT20, MNT26 |
| [A05.21](authority-functional-requirements.md#a0521--submit-work-completion) | MNT21, MNT29 |
| [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval) | MNT22, MNT29–MNT31 |
| [A05.23](authority-functional-requirements.md#a0523--maintenance-performance-analytics) | MNT23 |
| [A05.24](authority-functional-requirements.md#a0524--maintenance-history-and-reporting) | MNT24, REP02 |
| [A06.01](authority-functional-requirements.md#a0601--scoped-infrastructure-asset-register) | AST01 |
| [A06.02](authority-functional-requirements.md#a0602--create-and-update-asset-records) | AST02 |
| [A06.03](authority-functional-requirements.md#a0603--asset-identification-and-classification) | AST03 |
| [A06.04](authority-functional-requirements.md#a0604--asset-location-and-road-section) | AST04 |
| [A06.05](authority-functional-requirements.md#a0605--asset-ownership-and-jurisdiction) | AST05 |
| [A06.06](authority-functional-requirements.md#a0606--asset-details-and-supporting-documents) | AST06 |
| [A06.07](authority-functional-requirements.md#a0607--asset-condition-assessment) | INS05, AST07 |
| [A06.08](authority-functional-requirements.md#a0608--historical-asset-condition-records) | AST08 |
| [A06.09](authority-functional-requirements.md#a0609--asset-incidents-and-recurring-defects) | AST09 |
| [A06.10](authority-functional-requirements.md#a0610--asset-inspection-history) | INS06–INS08, AST10 |
| [A06.11](authority-functional-requirements.md#a0611--asset-maintenance-and-repair-history) | AST11 |
| [A06.12](authority-functional-requirements.md#a0612--monitor-asset-deterioration) | AST12 |
| [A06.13](authority-functional-requirements.md#a0613--asset-lifecycle-status) | AST13 |
| [A06.14](authority-functional-requirements.md#a0614--asset-condition-and-maintenance-analytics) | AST14 |
| [A06.15](authority-functional-requirements.md#a0615--asset-search-filters-and-scoped-export) | AST15 |
| [A07.01](authority-functional-requirements.md#a0701--resource-management-overview) | RES01 |
| [A07.02](authority-functional-requirements.md#a0702--personnel-register) | RES02 |
| [A07.03](authority-functional-requirements.md#a0703--manage-maintenance-teams) | RES03, RES15 |
| [A07.04](authority-functional-requirements.md#a0704--contractor-register) | RES04 |
| [A07.05](authority-functional-requirements.md#a0705--contractor-assignments-and-performance) | RES05 |
| [A07.06](authority-functional-requirements.md#a0706--equipment-inventory) | RES06 |
| [A07.07](authority-functional-requirements.md#a0707--equipment-availability-and-allocation) | RES07, RES16 |
| [A07.08](authority-functional-requirements.md#a0708--material-inventory) | RES08 |
| [A07.09](authority-functional-requirements.md#a0709--material-allocation-and-consumption) | RES09, RES17–RES18 |
| [A07.10](authority-functional-requirements.md#a0710--resource-capacity-and-availability) | RES10 |
| [A07.11](authority-functional-requirements.md#a0711--team-workload-distribution) | RES11 |
| [A07.12](authority-functional-requirements.md#a0712--resource-utilization-analytics) | RES12 |
| [A07.13](authority-functional-requirements.md#a0713--resource-costs-and-expenditure-analysis) | RES13, RES19 |
| [A07.14](authority-functional-requirements.md#a0714--resource-history-and-scoped-reporting) | RES14, RES20 |
| [A08.01](authority-functional-requirements.md#a0801--infrastructure-intelligence-centre) | ANA01 |
| [A08.02](authority-functional-requirements.md#a0802--global-analytics-filters-and-geographic-scope) | ANA02, REP03 |
| [A08.03](authority-functional-requirements.md#a0803--analytical-date-ranges-and-comparisons) | ANA03, REP03 |
| [A08.04](authority-functional-requirements.md#a0804--metric-definitions-and-data-provenance) | ANA04, ANA31–ANA32, REP04, REP11 |
| [A08.05](authority-functional-requirements.md#a0805--citizen-report-volume-analysis) | ANA05 |
| [A08.06](authority-functional-requirements.md#a0806--unique-incident-volume-analysis) | ANA06 |
| [A08.07](authority-functional-requirements.md#a0807--category-and-severity-analysis) | ANA07 |
| [A08.08](authority-functional-requirements.md#a0808--incident-status-and-backlog-analysis) | ANA08 |
| [A08.09](authority-functional-requirements.md#a0809--backlog-ageing-analysis) | ANA09 |
| [A08.10](authority-functional-requirements.md#a0810--geographic-distribution-and-hotspot-analysis) | ANA10 |
| [A08.11](authority-functional-requirements.md#a0811--road-and-asset-condition-analysis) | ANA11 |
| [A08.12](authority-functional-requirements.md#a0812--recurring-infrastructure-defect-analysis) | ANA12 |
| [A08.13](authority-functional-requirements.md#a0813--response-and-acknowledgement-performance) | ANA13 |
| [A08.14](authority-functional-requirements.md#a0814--resolution-time-analysis) | ANA14 |
| [A08.15](authority-functional-requirements.md#a0815--maintenance-completion-and-overdue-work-analysis) | ANA15 |
| [A08.16](authority-functional-requirements.md#a0816--preventive-versus-corrective-maintenance-analysis) | ANA16 |
| [A08.17](authority-functional-requirements.md#a0817--inspection-coverage-and-findings-analysis) | INS14, ANA17 |
| [A08.18](authority-functional-requirements.md#a0818--maintenance-expenditure-and-cost-analysis) | ANA18 |
| [A08.19](authority-functional-requirements.md#a0819--resource-capacity-and-utilization-analysis) | ANA19 |
| [A08.20](authority-functional-requirements.md#a0820--authority-and-jurisdiction-comparisons) | ANA20 |
| [A08.21](authority-functional-requirements.md#a0821--citizen-participation-and-confirmations) | ANA21 |
| [A08.22](authority-functional-requirements.md#a0822--repair-feedback-and-reopening-analysis) | ANA22 |
| [A08.23](authority-functional-requirements.md#a0823--moderation-and-verification-performance) | ANA23 |
| [A08.24](authority-functional-requirements.md#a0824--ai-assessment-quality-and-model-performance) | ANA24 |
| [A08.25](authority-functional-requirements.md#a0825--diagnostic-investigation-and-drilldown) | ANA25 |
| [A08.26](authority-functional-requirements.md#a0826--predictive-deterioration-analysis) | ANA26 |
| [A08.27](authority-functional-requirements.md#a0827--maintenance-demand-and-workload-forecasting) | ANA27 |
| [A08.28](authority-functional-requirements.md#a0828--prescriptive-maintenance-and-resource-scenarios) | ANA28, ANA33 |
| [A08.29](authority-functional-requirements.md#a0829--analytical-reporting-and-scoped-export) | ANA29, ANA34, REP01, REP05–REP10, REP12 |
| [A08.30](authority-functional-requirements.md#a0830--data-quality-and-analytical-limitations) | ANA30, ANA32 |
| [A09.01](authority-functional-requirements.md#a0901--moderation-operations-overview) | MOD01 |
| [A09.02](authority-functional-requirements.md#a0902--incoming-report-review-queue) | MOD02, MOD21 |
| [A09.03](authority-functional-requirements.md#a0903--queue-search-filters-and-prioritization) | MOD03 |
| [A09.04](authority-functional-requirements.md#a0904--report-review-details) | MOD04 |
| [A09.05](authority-functional-requirements.md#a0905--evidence-quality-assessment) | MOD05 |
| [A09.06](authority-functional-requirements.md#a0906--review-pothole-ai-assessments) | MOD06, MOD22–MOD23 |
| [A09.07](authority-functional-requirements.md#a0907--ai-confidence-and-limitations) | MOD07, MOD22 |
| [A09.08](authority-functional-requirements.md#a0908--human-verification-across-categories) | MOD08, MOD23 |
| [A09.09](authority-functional-requirements.md#a0909--approve-a-report) | MOD09, MOD24 |
| [A09.10](authority-functional-requirements.md#a0910--reject-a-report-with-a-reason) | MOD10, MOD24 |
| [A09.11](authority-functional-requirements.md#a0911--reclassify-a-report) | MOD11, MOD25 |
| [A09.12](authority-functional-requirements.md#a0912--request-additional-evidence) | MOD12 |
| [A09.13](authority-functional-requirements.md#a0913--compare-potential-duplicates) | MOD13, MOD25 |
| [A09.14](authority-functional-requirements.md#a0914--associate-reports-or-merge-incidents) | MOD14, MOD26 |
| [A09.15](authority-functional-requirements.md#a0915--correct-or-reverse-a-merge) | MOD15, MOD27 |
| [A09.16](authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization) | MOD16, MOD28 |
| [A09.17](authority-functional-requirements.md#a0917--review-reporter-trust-and-suspected-abuse) | MOD17 |
| [A09.18](authority-functional-requirements.md#a0918--apply-authorized-reporting-restrictions) | MOD18 |
| [A09.19](authority-functional-requirements.md#a0919--appeals-and-independent-review) | MOD19, MOD29 |
| [A09.20](authority-functional-requirements.md#a0920--moderation-quality-analytics-and-decision-history) | MOD20 |
| [A10.01](authority-functional-requirements.md#a1001--administration-overview) | ADM01 |
| [A10.02](authority-functional-requirements.md#a1002--authority-organization-register) | ADM02, ADM08 |
| [A10.03](authority-functional-requirements.md#a1003--create-and-configure-organizations) | ADM03, ADM08–ADM09 |
| [A10.04](authority-functional-requirements.md#a1004--organization-status-and-lifecycle) | ADM04, ADM10–ADM11 |
| [A10.05](authority-functional-requirements.md#a1005--manage-jurisdiction-boundaries) | ADM05, ADM12–ADM13 |
| [A10.06](authority-functional-requirements.md#a1006--review-jurisdiction-overlaps-and-gaps) | ADM06, ADM14–ADM15 |
| [A10.07](authority-functional-requirements.md#a1007--configure-road-and-asset-ownership) | ADM07, ADM16–ADM17 |
| [A10.08](authority-functional-requirements.md#a1008--authority-user-register) | USR01, USR07 |
| [A10.09](authority-functional-requirements.md#a1009--manage-officer-invitations-and-onboarding) | USR02, USR08–USR09 |
| [A10.10](authority-functional-requirements.md#a1010--manage-user-accounts-and-access) | USR03, USR10, USR16 |
| [A10.11](authority-functional-requirements.md#a1011--manage-authority-roles) | USR04, USR12 |
| [A10.12](authority-functional-requirements.md#a1012--manage-granular-permissions) | USR05, USR13–USR14 |
| [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope) | USR06, USR11, USR13, GOV15 |
| [A10.14](authority-functional-requirements.md#a1014--manage-the-reporting-taxonomy) | CFG01, CFG08–CFG09 |
| [A10.15](authority-functional-requirements.md#a1015--configure-category-specific-reporting-forms) | CFG02, CFG10–CFG11 |
| [A10.16](authority-functional-requirements.md#a1016--configure-incident-routing-rules) | CFG03, CFG12 |
| [A10.17](authority-functional-requirements.md#a1017--simulate-and-validate-routing) | CFG04, CFG13–CFG14 |
| [A10.18](authority-functional-requirements.md#a1018--configure-severity-and-priority-policy) | CFG05, CFG15–CFG16 |
| [A10.19](authority-functional-requirements.md#a1019--configure-service-levels-and-escalations) | CFG06, CFG17–CFG18 |
| [A10.20](authority-functional-requirements.md#a1020--version-approve-and-roll-back-configuration) | CFG07, CFG19–CFG23, CFG25 |
| [A10.21](authority-functional-requirements.md#a1021--manage-platform-communications) | COM01–COM10 |
| [A10.22](authority-functional-requirements.md#a1022--administrative-activity-and-configuration-history) | ADM18, USR17, CFG24, COM10 |
| [A11.01](authority-functional-requirements.md#a1101--platform-operations-overview) | PLT01 |
| [A11.02](authority-functional-requirements.md#a1102--service-availability-and-health) | PLT02, PLT18 |
| [A11.03](authority-functional-requirements.md#a1103--application-error-monitoring) | PLT03 |
| [A11.04](authority-functional-requirements.md#a1104--performance-and-capacity-monitoring) | PLT04 |
| [A11.05](authority-functional-requirements.md#a1105--ai-service-and-model-status) | PLT05 |
| [A11.06](authority-functional-requirements.md#a1106--ai-model-versions-and-evaluation) | PLT06 |
| [A11.07](authority-functional-requirements.md#a1107--ai-assessment-quality-and-failures) | PLT07 |
| [A11.08](authority-functional-requirements.md#a1108--data-quality-monitoring) | PLT08, PLT18 |
| [A11.09](authority-functional-requirements.md#a1109--ingestion-and-synchronization-monitoring) | PLT09 |
| [A11.10](authority-functional-requirements.md#a1110--integration-register) | PLT10 |
| [A11.11](authority-functional-requirements.md#a1111--integration-status-and-configuration-metadata) | PLT11 |
| [A11.12](authority-functional-requirements.md#a1112--integration-failures-and-recovery) | PLT12, PLT17 |
| [A11.13](authority-functional-requirements.md#a1113--privacy-processing-monitoring) | PLT13 |
| [A11.14](authority-functional-requirements.md#a1114--backup-and-recovery-status) | PLT14 |
| [A11.15](authority-functional-requirements.md#a1115--platform-configuration-and-feature-management) | PLT15, PLT19 |
| [A11.16](authority-functional-requirements.md#a1116--technical-incident-history-and-reporting) | PLT16, PLT20 |
| [A12.01](authority-functional-requirements.md#a1201--governance-and-oversight-overview) | GOV01 |
| [A12.02](authority-functional-requirements.md#a1202--national-and-regional-infrastructure-oversight) | GOV02 |
| [A12.03](authority-functional-requirements.md#a1203--authority-accountability-and-performance-review) | GOV03 |
| [A12.04](authority-functional-requirements.md#a1204--scoped-audit-log-exploration) | GOV04 |
| [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history) | USR17, GOV05, GOV15, GOV17 |
| [A12.06](authority-functional-requirements.md#a1206--service-level-compliance-monitoring) | GOV06 |
| [A12.07](authority-functional-requirements.md#a1207--escalation-and-unresolved-exception-oversight) | GOV07 |
| [A12.08](authority-functional-requirements.md#a1208--inter-authority-transfer-oversight) | GOV08 |
| [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review) | USR15, GOV09, GOV16 |
| [A12.10](authority-functional-requirements.md#a1210--privacy-and-data-protection-governance) | GOV10 |
| [A12.11](authority-functional-requirements.md#a1211--retention-and-data-subject-requests) | GOV11, GOV18 |
| [A12.12](authority-functional-requirements.md#a1212--approve-aggregate-statistics-for-publication) | COM11–COM14, GOV12 |
| [A12.13](authority-functional-requirements.md#a1213--governance-and-compliance-reporting) | REP01, REP11, COM15, GOV13 |
| [A12.14](authority-functional-requirements.md#a1214--scoped-audit-and-oversight-export) | COM15, GOV14 |
| [C01.01](citizen-functional-requirements.md#c0101--public-homepage) | PUB01 |
| [C01.02](citizen-functional-requirements.md#c0102--road-maintenance-mission) | PUB02 |
| [C01.03](citizen-functional-requirements.md#c0103--about-roadwatch-ghana-and-neuvora) | PUB03 |
| [C01.04](citizen-functional-requirements.md#c0104--how-roadwatch-ghana-works) | PUB04 |
| [C01.05](citizen-functional-requirements.md#c0105--approved-aggregate-impact-statistics) | PUB05 |
| [C01.06](citizen-functional-requirements.md#c0106--partnership-information) | PUB06 |
| [C01.07](citizen-functional-requirements.md#c0107--contact-and-enquiries) | PUB07 |
| [C01.08](citizen-functional-requirements.md#c0108--help-and-frequently-asked-questions) | PUB08 |
| [C01.09](citizen-functional-requirements.md#c0109--privacy-information) | PUB09 |
| [C01.10](citizen-functional-requirements.md#c0110--terms-of-use) | PUB10 |
| [C01.11](citizen-functional-requirements.md#c0111--accessibility-information) | PUB11 |
| [C01.12](citizen-functional-requirements.md#c0112--citizen-and-authority-entry-points) | PUB12 |
| [C02.01](citizen-functional-requirements.md#c0201--email-registration) | AUT01 |
| [C02.02](citizen-functional-requirements.md#c0202--email-verification) | AUT02 |
| [C02.03](citizen-functional-requirements.md#c0203--email-and-password-sign-in) | AUT03 |
| [C02.04](citizen-functional-requirements.md#c0204--google-sign-in) | AUT04 |
| [C02.05](citizen-functional-requirements.md#c0205--password-recovery-request) | AUT05 |
| [C02.06](citizen-functional-requirements.md#c0206--password-reset) | AUT06 |
| [C02.07](citizen-functional-requirements.md#c0207--citizen-session-management) | AUT07, AUT13 |
| [C02.08](citizen-functional-requirements.md#c0208--citizen-profile-management) | AUT08 |
| [C02.09](citizen-functional-requirements.md#c0209--optional-citizen-mfa-and-security-settings) | AUT09 |
| [C02.10](citizen-functional-requirements.md#c0210--account-deletion-request) | AUT10 |
| [C02.11](citizen-functional-requirements.md#c0211--personal-data-export-request) | AUT11 |
| [C02.12](citizen-functional-requirements.md#c0212--return-to-the-intended-action) | AUT12–AUT13 |
| [C03.01](citizen-functional-requirements.md#c0301--personalized-citizen-overview) | CIT01 |
| [C03.02](citizen-functional-requirements.md#c0302--start-a-new-report) | CIT02 |
| [C03.03](citizen-functional-requirements.md#c0303--nearby-infrastructure-updates) | CIT03 |
| [C03.04](citizen-functional-requirements.md#c0304--recent-report-activity) | CIT04 |
| [C03.05](citizen-functional-requirements.md#c0305--report-status-summaries) | CIT05 |
| [C03.06](citizen-functional-requirements.md#c0306--contribution-history) | CIT04 |
| [C03.07](citizen-functional-requirements.md#c0307--saved-locations) | CIT03 |
| [C03.08](citizen-functional-requirements.md#c0308--draft-access) | CIT02 |
| [C03.09](citizen-functional-requirements.md#c0309--relevant-workspace-notifications) | CIT05 |
| [C03.10](citizen-functional-requirements.md#c0310--follow-and-track-infrastructure-issues) | CIT06 |
| [C04.01](citizen-functional-requirements.md#c0401--approved-infrastructure-categories) | RPT01 |
| [C04.02](citizen-functional-requirements.md#c0402--search-the-reporting-taxonomy) | RPT02 |
| [C04.03](citizen-functional-requirements.md#c0403--subtype-selection) | RPT03 |
| [C04.04](citizen-functional-requirements.md#c0404--category-specific-report-forms) | RPT04 |
| [C04.05](citizen-functional-requirements.md#c0405--gps-location-capture) | RPT05 |
| [C04.06](citizen-functional-requirements.md#c0406--manual-location-selection) | RPT05 |
| [C04.07](citizen-functional-requirements.md#c0407--adjust-the-report-pin) | RPT05 |
| [C04.08](citizen-functional-requirements.md#c0408--road-name-and-landmark) | RPT06 |
| [C04.09](citizen-functional-requirements.md#c0409--geographic-validation) | RPT06 |
| [C04.10](citizen-functional-requirements.md#c0410--observed-date-and-time) | RPT07 |
| [C04.11](citizen-functional-requirements.md#c0411--photographic-evidence) | RPT08 |
| [C04.12](citizen-functional-requirements.md#c0412--additional-photographs) | RPT08 |
| [C04.13](citizen-functional-requirements.md#c0413--local-photo-compression) | RPT09 |
| [C04.14](citizen-functional-requirements.md#c0414--protect-report-evidence-and-identity) | RPT10 |
| [C04.15](citizen-functional-requirements.md#c0415--optional-voice-evidence) | RPT11 |
| [C04.16](citizen-functional-requirements.md#c0416--category-dependent-description) | RPT12 |
| [C04.17](citizen-functional-requirements.md#c0417--recurrence-information) | RPT13 |
| [C04.18](citizen-functional-requirements.md#c0418--traffic-impact-and-obstruction) | RPT14 |
| [C04.19](citizen-functional-requirements.md#c0419--emergency-and-safe-reporting-guidance) | RPT15 |
| [C04.20](citizen-functional-requirements.md#c0420--simulated-pothole-ai-assessment) | RPT16 |
| [C04.21](citizen-functional-requirements.md#c0421--assessment-feedback-and-evidence-retake) | RPT17 |
| [C04.22](citizen-functional-requirements.md#c0422--possible-duplicate-suggestions) | RPT18 |
| [C04.23](citizen-functional-requirements.md#c0423--confirm-an-existing-incident) | RPT19 |
| [C04.24](citizen-functional-requirements.md#c0424--different-or-uncertain-incident-match) | RPT20 |
| [C04.25](citizen-functional-requirements.md#c0425--save-a-report-draft) | RPT21 |
| [C04.26](citizen-functional-requirements.md#c0426--recover-a-saved-draft) | RPT22 |
| [C04.27](citizen-functional-requirements.md#c0427--offline-submission-queue) | RPT23 |
| [C04.28](citizen-functional-requirements.md#c0428--review-before-submission) | RPT24 |
| [C04.29](citizen-functional-requirements.md#c0429--confirm-submission-and-show-reference) | RPT25 |
| [C04.30](citizen-functional-requirements.md#c0430--recover-and-retry-a-submission) | RPT26 |
| [C05.01](citizen-functional-requirements.md#c0501--authenticated-infrastructure-map) | EXP01 |
| [C05.02](citizen-functional-requirements.md#c0502--accessible-incident-list) | EXP02 |
| [C05.03](citizen-functional-requirements.md#c0503--place-and-road-name-search) | EXP03 |
| [C05.04](citizen-functional-requirements.md#c0504--discover-nearby-incidents) | EXP04 |
| [C05.05](citizen-functional-requirements.md#c0505--filter-by-infrastructure-category) | EXP05 |
| [C05.06](citizen-functional-requirements.md#c0506--filter-by-severity-and-status) | EXP05 |
| [C05.07](citizen-functional-requirements.md#c0507--marker-clustering-and-zoom) | EXP06 |
| [C05.08](citizen-functional-requirements.md#c0508--incident-map-previews) | EXP06 |
| [C05.09](citizen-functional-requirements.md#c0509--incident-details) | EXP07 |
| [C05.10](citizen-functional-requirements.md#c0510--privacy-safe-incident-evidence) | EXP08 |
| [C05.11](citizen-functional-requirements.md#c0511--infrastructure-hotspot-visualization) | EXP09 |
| [C05.12](citizen-functional-requirements.md#c0512--map-layer-controls) | EXP10 |
| [C05.13](citizen-functional-requirements.md#c0513--explore-road-conditions) | EXP10 |
| [C05.14](citizen-functional-requirements.md#c0514--explore-maintenance-activity) | EXP11 |
| [C05.15](citizen-functional-requirements.md#c0515--compare-areas-and-time-periods) | EXP12 |
| [C05.16](citizen-functional-requirements.md#c0516--share-an-authenticated-incident-link) | EXP13 |
| [C05.17](citizen-functional-requirements.md#c0517--low-bandwidth-exploration) | EXP14 |
| [C05.18](citizen-functional-requirements.md#c0518--map-states-and-recovery) | EXP14 |
| [C06.01](citizen-functional-requirements.md#c0601--personal-report-register) | MYR01 |
| [C06.02](citizen-functional-requirements.md#c0602--search-personal-reports) | MYR02 |
| [C06.03](citizen-functional-requirements.md#c0603--filter-the-report-register) | MYR02 |
| [C06.04](citizen-functional-requirements.md#c0604--view-report-details) | MYR03 |
| [C06.05](citizen-functional-requirements.md#c0605--citizen-facing-status-timeline) | MYR04 |
| [C06.06](citizen-functional-requirements.md#c0606--associated-incident-information) | MYR05 |
| [C06.07](citizen-functional-requirements.md#c0607--submit-additional-evidence) | MYR06 |
| [C06.08](citizen-functional-requirements.md#c0608--request-report-withdrawal) | MYR07 |
| [C06.09](citizen-functional-requirements.md#c0609--manage-report-drafts) | MYR08 |
| [C06.10](citizen-functional-requirements.md#c0610--manage-the-offline-queue) | MYR08 |
| [C06.11](citizen-functional-requirements.md#c0611--retry-or-recover-a-failed-submission) | MYR09 |
| [C06.12](citizen-functional-requirements.md#c0612--confirm-an-issue-is-still-present) | MYR10 |
| [C06.13](citizen-functional-requirements.md#c0613--report-an-issue-that-appears-resolved) | MYR11 |
| [C06.14](citizen-functional-requirements.md#c0614--provide-repair-quality-feedback) | MYR12 |
| [C06.15](citizen-functional-requirements.md#c0615--request-reassessment) | MYR13 |
| [C06.16](citizen-functional-requirements.md#c0616--appeal-a-moderation-decision) | MYR14 |
| [C06.17](citizen-functional-requirements.md#c0617--follow-an-existing-incident) | MYR15 |
| [C06.18](citizen-functional-requirements.md#c0618--manage-followed-incidents) | MYR16 |
| [C07.01](citizen-functional-requirements.md#c0701--notification-centre) | NOT01 |
| [C07.02](citizen-functional-requirements.md#c0702--unread-notification-indicators) | NOT01 |
| [C07.03](citizen-functional-requirements.md#c0703--report-status-notifications) | NOT02 |
| [C07.04](citizen-functional-requirements.md#c0704--requests-for-additional-information) | NOT02 |
| [C07.05](citizen-functional-requirements.md#c0705--maintenance-progress-notifications) | NOT02 |
| [C07.06](citizen-functional-requirements.md#c0706--followed-incident-updates) | NOT03 |
| [C07.07](citizen-functional-requirements.md#c0707--saved-location-infrastructure-alerts) | NOT04 |
| [C07.08](citizen-functional-requirements.md#c0708--notification-preferences) | NOT05 |
| [C07.09](citizen-functional-requirements.md#c0709--manage-notification-read-state) | NOT01 |
| [C07.10](citizen-functional-requirements.md#c0710--share-an-incident-through-supported-channels) | EXP13 |
| [C07.11](citizen-functional-requirements.md#c0711--responsible-contribution-recognition) | NOT06 |
| [C07.12](citizen-functional-requirements.md#c0712--platform-announcements) | NOT06 |
| [C08.01](citizen-functional-requirements.md#c0801--view-profile-information-in-settings) | SET01 |
| [C08.02](citizen-functional-requirements.md#c0802--open-profile-editing-from-settings) | SET02 |
| [C08.03](citizen-functional-requirements.md#c0803--access-account-security-settings) | SET03 |
| [C08.04](citizen-functional-requirements.md#c0804--view-and-manage-sessions-in-settings) | SET04 |
| [C08.05](citizen-functional-requirements.md#c0805--privacy-preferences) | SET05 |
| [C08.06](citizen-functional-requirements.md#c0806--location-permission-preferences) | SET06 |
| [C08.07](citizen-functional-requirements.md#c0807--language-preferences) | SET07 |
| [C08.08](citizen-functional-requirements.md#c0808--light-dark-and-system-appearance) | SET08 |
| [C08.09](citizen-functional-requirements.md#c0809--text-size-and-accessibility-preferences) | SET09 |
| [C08.10](citizen-functional-requirements.md#c0810--reduced-motion-preferences) | SET10 |
| [C08.11](citizen-functional-requirements.md#c0811--data-saving-preferences) | SET11 |
| [C08.12](citizen-functional-requirements.md#c0812--offline-storage-and-queue-preferences) | SET12, SET16 |
| [C08.13](citizen-functional-requirements.md#c0813--help-and-support-access) | SET13 |
| [C08.14](citizen-functional-requirements.md#c0814--access-personal-data-export) | SET14 |
| [C08.15](citizen-functional-requirements.md#c0815--access-account-deletion) | SET15 |
| [S01](shared-functional-requirements.md#s01--responsive-application-layouts) | SHR01 |
| [S02](shared-functional-requirements.md#s02--consistent-design-system-and-reusable-interface-components) | SHR02 |
| [S03](shared-functional-requirements.md#s03--semantic-accessibility-and-wcag-22-aa-target) | SHR03 |
| [S04](shared-functional-requirements.md#s04--keyboard-navigation-and-focus-management) | SHR04 |
| [S05](shared-functional-requirements.md#s05--accessible-charts-tables-maps-and-alternative-data-representations) | REP12, SHR05 |
| [S06](shared-functional-requirements.md#s06--appearance-text-size-and-reduced-motion-preferences) | SHR06 |
| [S07](shared-functional-requirements.md#s07--loading-and-progressive-loading-states) | SHR07 |
| [S08](shared-functional-requirements.md#s08--empty-and-no-results-states) | SHR08 |
| [S09](shared-functional-requirements.md#s09--error-handling-recovery-and-retry) | REP09, COM09, SHR09 |
| [S10](shared-functional-requirements.md#s10--stale-partial-and-unavailable-data-states) | REP08, SHR10 |
| [S11](shared-functional-requirements.md#s11--form-validation-and-actionable-feedback) | SHR11 |
| [S12](shared-functional-requirements.md#s12--consistent-confirmations-and-destructive-action-safeguards) | SHR12 |
| [S13](shared-functional-requirements.md#s13--offline-drafts-and-local-persistence) | SET16, SHR13 |
| [S14](shared-functional-requirements.md#s14--offline-submission-queues-and-synchronization-states) | SHR14 |
| [S15](shared-functional-requirements.md#s15--data-saving-and-low-bandwidth-behavior) | SHR15 |
| [S16](shared-functional-requirements.md#s16--application-performance-and-efficient-rendering) | SHR16 |
| [S17](shared-functional-requirements.md#s17--large-datasets-pagination-and-virtualization-where-appropriate) | SHR17 |
| [S18](shared-functional-requirements.md#s18--localization-and-internationalization-readiness) | SHR18 |
| [S19](shared-functional-requirements.md#s19--consistent-date-time-currency-and-measurement-formatting) | SHR19 |
| [S20](shared-functional-requirements.md#s20--authentication-and-session-state-consistency) | SHR20 |
| [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions) | SHR21 |
| [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation) | INS10, REP06, COM05, COM12, SHR22 |
| [S23](shared-functional-requirements.md#s23--data-integrity-stable-identifiers-and-entity-relationships) | SHR23 |
| [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery) | INS12, MNT28, RES16, MOD21, CFG25, SHR24 |
| [S25](shared-functional-requirements.md#s25--consistent-analytical-definitions-provenance-and-freshness) | SHR25 |
| [S26](shared-functional-requirements.md#s26--typed-service-interfaces-and-api-contracts) | SHR26 |
| [S27](shared-functional-requirements.md#s27--realistic-reproducible-and-replaceable-mock-services) | SHR27 |
| [S28](shared-functional-requirements.md#s28--application-error-reporting-and-observability-interfaces) | SHR28 |
| [S29](shared-functional-requirements.md#s29--automated-testing-and-regression-prevention) | SHR29 |
| [S30](shared-functional-requirements.md#s30--integration-readiness-and-environment-configuration) | SHR30 |

## Extensions, overlaps and consumers

Baseline references are repeated as IDs only; each extension's canonical entry contains acceptance criteria, applicable permission/context and integration dependencies. Consumer matches follow either explicit extension references or shared baseline obligations; they do not imply a new feature or additional grant. Review the relevant decisions before using proposed safeguards operationally.

| Extension | Baseline overlap | Representative interface consumers | Journey consumers |
| --- | --- | --- | --- |
| [AC01](access-control-requirements.md#ac01--centralized-authentication-and-session-context) | C02.07, A01.07, A01.10, S20 | AUT07, AUT13, AUA07, AUA10, AUA13, SHR20 | CJ02–CJ03, AJ01 |
| [AC02](access-control-requirements.md#ac02--role-assignment-and-role-template-resolution) | A01.08, A10.11, A10.13, S21 | AUA08, USR04, USR06, USR11–USR13, GOV15, SHR21 | GJ05 |
| [AC03](access-control-requirements.md#ac03--granular-permission-resolution) | A01.08, A01.09, A10.12, S21 | AUA08–AUA09, USR05, USR13–USR14, SHR21 | GJ05 |
| [AC04](access-control-requirements.md#ac04--permission-aware-navigation) | C01.12, A02.01, S21 | PUB12, DSH01, SHR21 | CJ01, CJ04, CJ13, AJ02, MJ01 |
| [AC05](access-control-requirements.md#ac05--protected-route-access) | C02.12, C05.16, A01.12, S21 | AUT12–AUT13, AUA12, EXP13, SHR21 | CJ01, CJ03, CJ09 |
| [AC06](access-control-requirements.md#ac06--permission-aware-components-and-operational-actions) | A03.17, A05.22, S12, S21, S24 | INC17, INS12, MNT22, MNT28–MNT31, RES16, MOD21, CFG25, SHR12, SHR21, SHR24 | CJ05, CJ12, AJ04–AJ05, AJ09, AJ11, AJ13–AJ14, AJ17, MJ04 |
| [AC07](access-control-requirements.md#ac07--organization-membership-and-active-organization-scope) | A01.07, A01.09, A10.13, S21 | AUA07, AUA09, AUA13, USR06, USR11, USR13, GOV15, SHR21 | AJ02, AJ06, MJ01, GJ02 |
| [AC08](access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope) | A01.09, A06.05, A10.05, A10.06, A10.07 | AUA09, AST05, ADM05–ADM07, ADM12–ADM17 | AJ03, AJ06–AJ09, AJ11–AJ12, AJ14, AJ18, GJ03 |
| [AC09](access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access) | C04.14, C06.04, A03.06, A09.16, S22 | RPT10, MYR03, INC06, INS10, REP06, MOD16, MOD28, COM05, COM12, SHR22 | CJ04, CJ06–CJ07, CJ11–CJ13, CJ15, AJ03–AJ04, AJ10, AJ15–AJ16, AJ18–AJ19, MJ01–MJ02, MJ05–MJ07, GJ13 |
| [AC10](access-control-requirements.md#ac10--access-denied-and-authorized-destination-recovery) | A01.12, C02.12, S03, S04, S09, S21 | AUT12–AUT13, AUA12, REP09, COM09, SHR03–SHR04, SHR09, SHR21 | CJ03 |
| [AC11](access-control-requirements.md#ac11--session-expiry-and-access-state-changes) | A01.10, A01.11, S13, S14, S20, S24 | AUA10–AUA11, AUA13, SET16, INS12, MNT28, RES16, MOD21, CFG25, SHR13–SHR14, SHR20, SHR24 | CJ03, CJ08, CJ15, AJ15 |
| [AC12](access-control-requirements.md#ac12--safe-organization-and-role-context-switching) | A01.07, A01.08, S20, S21, S24 | AUA07–AUA08, AUA13, INS12, MNT28, RES16, MOD21, CFG25, SHR20–SHR21, SHR24 | AJ02, AJ06 |
| [AC13](access-control-requirements.md#ac13--reproducible-mock-identities-and-access-scenarios) | S21, S22, S27, S29, S30 | INS10, REP06, COM05, COM12, SHR21–SHR22, SHR27, SHR29–SHR30 | CJ02, MJ03 |
| [AC14](access-control-requirements.md#ac14--authority-mfa-and-verification-prerequisites) | A01.04, A01.05, A01.11, S20 | AUA04–AUA05, AUA11, AUA13, SHR20 | AJ01, GJ04 |
| [AC15](access-control-requirements.md#ac15--invitation-based-authority-onboarding) | A01.02, A01.03, A01.04, A10.09 | AUA02–AUA04, USR02, USR08–USR09 | AJ01, GJ04 |
| [AC16](access-control-requirements.md#ac16--positive-and-negative-access-validation) | S21, S22, S27, S29 | INS10, REP06, COM05, COM12, SHR21–SHR22, SHR27, SHR29 | Common access/integrity contract across all 59 |
| [AC17](access-control-requirements.md#ac17--sensitive-access-and-authorization-decision-auditability) | A12.04, A12.05, A12.09, S28 | USR15, USR17, GOV04–GOV05, GOV09, GOV15–GOV17, SHR28 | MJ03–MJ04, MJ07–MJ08, MJ10, GJ12 |
| [AC18](access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports) | A03.25, A08.25, A08.29, A12.12, S21, S22, S25 | REP07, REP10 | CJ04, CJ07, CJ09–CJ11, CJ13, AJ02–AJ03, AJ08, AJ12, AJ19–AJ20, MJ10, GJ01, GJ10, GJ14 |
| [AC19](access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements) | A05.22, A09.19, A10.10, A12.09 | MNT22, MNT29–MNT31, MOD19, MOD29, USR03, USR10, USR15–USR16, GOV09, GOV16 | CJ14, AJ05, AJ10, AJ13, AJ16–AJ17, MJ08–MJ09, GJ05, GJ09, GJ12 |
| [AC20](access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts) | A01.11, A10.12, A10.13, S20, S21, S24, S26, S30 | USR16, GOV17 | CJ08, AJ01, AJ15, GJ04, GJ11 |
| [GV01](governance-requirements.md#gv01--institutional-organization-lifecycle-governance) | A10.02, A10.03, A10.04, A12.05 | ADM02–ADM04, ADM08–ADM11, USR17, GOV05, GOV15, GOV17 | GJ02 |
| [GV02](governance-requirements.md#gv02--jurisdiction-definition-and-boundary-governance) | A10.05, A10.13, A01.09 | AUA09, ADM05, ADM12–ADM13, USR06, USR11, USR13, GOV15 | AJ07, GJ03 |
| [GV03](governance-requirements.md#gv03--jurisdiction-overlap-and-coverage-gap-resolution) | A10.06, A10.07, A03.15, A12.08 | INC15, INC26, ADM06–ADM07, ADM14–ADM17, GOV08 | AJ07, GJ03 |
| [GV04](governance-requirements.md#gv04--asset-ownership-and-institutional-responsibility-governance) | A06.05, A10.07, A10.13, A03.15 | INC15, INC26, AST05, ADM07, ADM16–ADM17, USR06, USR11, USR13, GOV15 | AJ07, AJ18, GJ03 |
| [GV05](governance-requirements.md#gv05--delegated-administrative-authority) | A10.09, A10.11, A10.12, A10.13, A12.09 | USR14 | AJ01, AJ19, GJ02, GJ05 |
| [GV06](governance-requirements.md#gv06--independent-approval-of-sensitive-access-changes) | A10.10, A10.11, A10.12, A10.13, A12.09 | USR15 | GJ04–GJ05 |
| [GV07](governance-requirements.md#gv07--exceptional-privileged-access-governance) | A10.13, A12.05, A12.09, S21 | GOV15–GOV16 | GJ12 |
| [GV08](governance-requirements.md#gv08--reporting-taxonomy-version-governance) | C04.01, C04.03, A09.11, A10.14, A10.20 | CFG09 | CJ05, MJ05, GJ06 |
| [GV09](governance-requirements.md#gv09--category-specific-reporting-form-governance) | C04.04, C04.11, C04.16, C04.19, A10.15, A10.20 | CFG11 | CJ05, MJ05, GJ06 |
| [GV10](governance-requirements.md#gv10--incident-routing-policy-governance) | A10.16, A10.07, A03.15, S23 | INC15, INC26, ADM07, ADM16–ADM17, CFG03, CFG12, SHR23 | GJ07 |
| [GV11](governance-requirements.md#gv11--routing-simulation-validation-and-approval) | A10.17, A10.20, S27 | CFG04, CFG07, CFG13–CFG14, CFG19–CFG23, CFG25, SHR27 | GJ07 |
| [GV12](governance-requirements.md#gv12--severity-and-priority-policy-governance) | A03.11, A03.12, A03.13, A10.18, A09.07 | INC11–INC13, MOD07, MOD22, CFG05, CFG15–CFG16 | AJ05, AJ13, GJ08 |
| [GV13](governance-requirements.md#gv13--service-level-and-escalation-policy-governance) | A10.19, A03.18, A12.06, S25 | INC18, CFG06, CFG17–CFG18, GOV06, SHR25 | GJ08 |
| [GV14](governance-requirements.md#gv14--configuration-versioning-and-controlled-rollback) | A10.20, A10.22, A11.15, S23, S24 | CFG20 | GJ06–GJ09 |
| [GV15](governance-requirements.md#gv15--inter-authority-coordination-and-transfer-governance) | A03.15, A12.08, A10.06, A10.07 | INC15, INC26, ADM06–ADM07, ADM14–ADM17, GOV08 | AJ07, GJ10 |
| [GV16](governance-requirements.md#gv16--independent-maintenance-completion-verification) | A05.20, A05.21, A05.22, A03.23, A12.09 | INC23, INC29, MNT20–MNT22, MNT26, MNT29–MNT32, USR15, GOV09, GOV16 | CJ11, CJ14, AJ10–AJ11, AJ13, AJ16–AJ17 |
| [GV17](governance-requirements.md#gv17--moderation-accountability-and-independent-appeals) | A09.10, A09.11, A09.14, A09.15, A09.18, A09.19 | MOD10–MOD11, MOD14–MOD15, MOD18–MOD19, MOD24–MOD27, MOD29 | CJ07, CJ12, CJ14, AJ17, MJ01–MJ04, MJ06, MJ08–MJ09 |
| [GV18](governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history) | A03.13, A10.22, A12.05, S24, S28 | INC13, INS12, MNT28, RES16, MOD21, ADM18, USR17, CFG24–CFG25, COM10, GOV05, GOV15, GOV17, SHR24, SHR28 | AJ05–AJ06, AJ09–AJ11, AJ13–AJ19, MJ04–MJ06, MJ08–MJ09 |
| [GV19](governance-requirements.md#gv19--audit-record-integrity-and-authorized-access) | A12.04, A12.05, A12.14, S22, S28 | INS10, REP06, USR17, COM05, COM12, COM15, GOV04–GOV05, GOV14–GOV15, GOV17, SHR22, SHR28 | MJ10, GJ12 |
| [GV20](governance-requirements.md#gv20--institutional-oversight-and-fair-performance-comparisons) | A08.20, A08.30, A12.02, A12.03, S25 | ANA20, ANA30, ANA32, GOV02–GOV03, SHR25 | CJ10, AJ08, AJ12, AJ20, MJ10, GJ01, GJ10 |
| [GV21](governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance) | C04.14, A09.16, A12.10, S22 | GOV18 | CJ02, CJ06, CJ09, CJ15, AJ04, MJ02, MJ07, GJ13 |
| [GV22](governance-requirements.md#gv22--retention-deletion-and-data-subject-request-governance) | C02.10, C02.11, A12.11, S22 | AUT10–AUT11, INS10, REP06, COM05, COM12, GOV11, GOV18, SHR22 | CJ15, GJ13 |
| [GV23](governance-requirements.md#gv23--aggregate-statistics-publication-and-disclosure-approval) | C01.05, A12.12, S22, S25 | PUB05, INS10, REP06, COM05, COM11–COM14, GOV12, SHR22, SHR25 | CJ01, GJ14 |
| [GV24](governance-requirements.md#gv24--integration-governance-and-sensitive-configuration-protection) | A11.11, A11.12, A11.14, A11.15, A10.20, S30 | CFG07, CFG19–CFG23, CFG25, PLT11–PLT12, PLT14–PLT15, PLT17, PLT19, SHR30 | GJ11 |
| [GV25](governance-requirements.md#gv25--governance-reporting-compliance-assessment-and-policy-review) | A12.13, A12.14, A10.22, A08.30, S25 | ANA30, ANA32, REP01, REP11, ADM18, USR17, CFG24, COM10, COM15, GOV13–GOV14, SHR25 | AJ20, GJ14 |
| [DI01](data-integrity-requirements.md#di01--stable-entity-identifiers-and-reference-integrity) | S23, A05.04 | MNT04, MNT25, MNT32, SHR23 | Common access/integrity contract across all 59 |
| [DI02](data-integrity-requirements.md#di02--separation-of-reports-incidents-and-operational-records) | S23, A03.05, A03.22 | INC05, INC22, SHR23 | Common access/integrity contract across all 59 |
| [DI03](data-integrity-requirements.md#di03--original-submission-preservation-and-correction-history) | A09.11, C06.07 | MYR06, MOD11, MOD25 | Common access/integrity contract across all 59 |
| [DI04](data-integrity-requirements.md#di04--duplicate-association-and-unique-reporter-counting) | C04.23, A03.05, A09.14 | RPT19, INC05, MOD14, MOD26 | Common access/integrity contract across all 59 |
| [DI05](data-integrity-requirements.md#di05--incident-merge-integrity-and-reversible-associations) | A09.14, A09.15, A03.20 | INC20, INC27, MOD14–MOD15, MOD26–MOD27 | Common access/integrity contract across all 59 |
| [DI06](data-integrity-requirements.md#di06--incident-and-work-order-relationship-integrity) | A05.04, A05.06, A03.23 | INC23, INC29, MNT04, MNT06, MNT25, MNT32 | Common access/integrity contract across all 59 |
| [DI07](data-integrity-requirements.md#di07--lifecycle-transition-validation) | A03.17, S24 | INC17, INS12, MNT28, RES16, MOD21, CFG25, SHR24 | Common access/integrity contract across all 59 |
| [DI08](data-integrity-requirements.md#di08--independent-completion-and-resolution-verification) | A05.22, A03.23 | INC23, INC29, MNT22, MNT29–MNT32 | Common access/integrity contract across all 59 |
| [DI09](data-integrity-requirements.md#di09--concurrent-updates-and-stale-record-protection) | S24, A03.17 | INC17, INS12, MNT28, RES16, MOD21, CFG25, SHR24 | Common access/integrity contract across all 59 |
| [DI10](data-integrity-requirements.md#di10--idempotent-submissions-and-duplicate-operation-prevention) | C04.30, S24 | RPT26, INS12, MNT28, RES16, MOD21, CFG25, SHR24 | Common access/integrity contract across all 59 |
| [DI11](data-integrity-requirements.md#di11--offline-draft-and-synchronization-integrity) | C04.25, C04.27, S13, S14 | RPT21, RPT23, SET16, SHR13–SHR14 | Common access/integrity contract across all 59 |
| [DI12](data-integrity-requirements.md#di12--evidence-provenance-versioning-and-privacy-safe-derivatives) | C04.13, C04.14, A09.16 | RPT09–RPT10, MOD16, MOD28 | Common access/integrity contract across all 59 |
| [DI13](data-integrity-requirements.md#di13--geospatial-accuracy-uncertainty-and-location-validation) | C04.05, C04.06, C04.09, A04.14 | RPT05–RPT06, GEO13 | Common access/integrity contract across all 59 |
| [DI14](data-integrity-requirements.md#di14--jurisdiction-and-asset-responsibility-history) | A06.05, A10.05, A10.07 | AST05, ADM05, ADM07, ADM12–ADM13, ADM16–ADM17 | Common access/integrity contract across all 59 |
| [DI15](data-integrity-requirements.md#di15--taxonomy-and-policy-version-traceability) | A10.14, A10.20 | CFG01, CFG07–CFG09, CFG19–CFG23, CFG25 | Common access/integrity contract across all 59 |
| [DI16](data-integrity-requirements.md#di16--analytical-consistency-and-aggregation-integrity) | S25, A08.04, A08.29 | ANA04, ANA29, ANA31–ANA32, ANA34, REP01, REP04–REP12, SHR25 | Common access/integrity contract across all 59 |
| [DI17](data-integrity-requirements.md#di17--missing-partial-stale-and-invalid-data-handling) | S10, A08.30, A11.08 | ANA30, ANA32, REP08, PLT08, PLT18, SHR10 | Common access/integrity contract across all 59 |
| [DI18](data-integrity-requirements.md#di18--data-correction-recovery-and-reconciliation-history) | S24, A12.05, A09.15 | INS12, MNT28, RES16, MOD15, MOD21, MOD27, USR17, CFG25, GOV05, GOV15, GOV17, SHR24 | Common access/integrity contract across all 59 |

## Journey to interface crosswalk

Each journey retains its own requirements, permission and data references. SHR01–SHR30 provide common behavior across all 59 journeys; the following column lists contextual module consumers in addition. Module coverage is not a one-to-one page allocation.

| Journey | Interface families |
| --- | --- |
| [CJ01 — Public website discovery and platform introduction](../workflows/citizen-user-journeys.md#cj01--public-website-discovery-and-platform-introduction) | PUB; SHR |
| [CJ02 — Citizen registration, email verification and onboarding](../workflows/citizen-user-journeys.md#cj02--citizen-registration-email-verification-and-onboarding) | AUT; SHR |
| [CJ03 — Citizen sign-in, account recovery and authenticated destination recovery](../workflows/citizen-user-journeys.md#cj03--citizen-sign-in-account-recovery-and-authenticated-destination-recovery) | AUT; SHR |
| [CJ04 — Citizen workspace and personalized overview](../workflows/citizen-user-journeys.md#cj04--citizen-workspace-and-personalized-overview) | CIT; SHR |
| [CJ05 — Report a road infrastructure issue](../workflows/citizen-user-journeys.md#cj05--report-a-road-infrastructure-issue) | RPT; SHR |
| [CJ06 — Location selection, evidence capture and AI-assisted feedback](../workflows/citizen-user-journeys.md#cj06--location-selection-evidence-capture-and-ai-assisted-feedback) | RPT; SHR |
| [CJ07 — Duplicate detection, existing incident confirmation and evidence contribution](../workflows/citizen-user-journeys.md#cj07--duplicate-detection-existing-incident-confirmation-and-evidence-contribution) | RPT; SHR |
| [CJ08 — Save drafts, report offline and synchronize queued submissions](../workflows/citizen-user-journeys.md#cj08--save-drafts-report-offline-and-synchronize-queued-submissions) | RPT; SHR |
| [CJ09 — Explore nearby infrastructure issues through authenticated maps and lists](../workflows/citizen-user-journeys.md#cj09--explore-nearby-infrastructure-issues-through-authenticated-maps-and-lists) | EXP; SHR |
| [CJ10 — Explore road conditions, maintenance activity and saved locations](../workflows/citizen-user-journeys.md#cj10--explore-road-conditions-maintenance-activity-and-saved-locations) | EXP; SHR |
| [CJ11 — Track submitted reports and incident progress](../workflows/citizen-user-journeys.md#cj11--track-submitted-reports-and-incident-progress) | MYR; SHR |
| [CJ12 — Respond to evidence requests, correct or withdraw eligible reports, and appeal decisions](../workflows/citizen-user-journeys.md#cj12--respond-to-evidence-requests-correct-or-withdraw-eligible-reports-and-appeal-decisions) | MYR; SHR |
| [CJ13 — Follow incidents, receive notifications and manage alerts](../workflows/citizen-user-journeys.md#cj13--follow-incidents-receive-notifications-and-manage-alerts) | NOT; SHR |
| [CJ14 — Confirm repair outcomes, provide feedback and request reassessment](../workflows/citizen-user-journeys.md#cj14--confirm-repair-outcomes-provide-feedback-and-request-reassessment) | MYR; SHR |
| [CJ15 — Manage account, privacy, accessibility, language and support preferences](../workflows/citizen-user-journeys.md#cj15--manage-account-privacy-accessibility-language-and-support-preferences) | SET; SHR |
| [AJ01 — Authority invitation, account activation and secure authentication](../workflows/authority-user-journeys.md#aj01--authority-invitation-account-activation-and-secure-authentication) | AUA; SHR |
| [AJ02 — Role-specific workspace, assignments and operational overview](../workflows/authority-user-journeys.md#aj02--role-specific-workspace-assignments-and-operational-overview) | DSH; SHR |
| [AJ03 — Incident register, search, filtering and operational triage](../workflows/authority-user-journeys.md#aj03--incident-register-search-filtering-and-operational-triage) | INC; SHR |
| [AJ04 — Incident acknowledgement, evidence review and initial assessment](../workflows/authority-user-journeys.md#aj04--incident-acknowledgement-evidence-review-and-initial-assessment) | INC; SHR |
| [AJ05 — Severity assessment, priority determination and authorized overrides](../workflows/authority-user-journeys.md#aj05--severity-assessment-priority-determination-and-authorized-overrides) | INC; SHR |
| [AJ06 — Incident assignment, coordination and operational handover](../workflows/authority-user-journeys.md#aj06--incident-assignment-coordination-and-operational-handover) | INC; SHR |
| [AJ07 — Jurisdiction exceptions, ownership uncertainty and inter-authority transfers](../workflows/authority-user-journeys.md#aj07--jurisdiction-exceptions-ownership-uncertainty-and-inter-authority-transfers) | INC; SHR |
| [AJ08 — Geospatial exploration, infrastructure hotspots and road condition intelligence](../workflows/authority-user-journeys.md#aj08--geospatial-exploration-infrastructure-hotspots-and-road-condition-intelligence) | GEO; SHR |
| [AJ09 — Infrastructure inspection planning and assignment](../workflows/authority-user-journeys.md#aj09--infrastructure-inspection-planning-and-assignment) | INS; SHR |
| [AJ10 — Inspection execution, condition assessment and findings submission](../workflows/authority-user-journeys.md#aj10--inspection-execution-condition-assessment-and-findings-submission) | INS; SHR |
| [AJ11 — Corrective maintenance planning and work order creation](../workflows/authority-user-journeys.md#aj11--corrective-maintenance-planning-and-work-order-creation) | MNT; SHR |
| [AJ12 — Preventive maintenance planning and recurring defect intervention](../workflows/authority-user-journeys.md#aj12--preventive-maintenance-planning-and-recurring-defect-intervention) | MNT; SHR |
| [AJ13 — Emergency maintenance coordination and urgent intervention](../workflows/authority-user-journeys.md#aj13--emergency-maintenance-coordination-and-urgent-intervention) | MNT; SHR |
| [AJ14 — Maintenance scheduling, dependencies and resource allocation](../workflows/authority-user-journeys.md#aj14--maintenance-scheduling-dependencies-and-resource-allocation) | MNT; SHR |
| [AJ15 — Assigned work execution, progress updates and operational exceptions](../workflows/authority-user-journeys.md#aj15--assigned-work-execution-progress-updates-and-operational-exceptions) | MNT; SHR |
| [AJ16 — Repair completion, evidence submission and independent verification](../workflows/authority-user-journeys.md#aj16--repair-completion-evidence-submission-and-independent-verification) | MNT; SHR |
| [AJ17 — Incident resolution, closure, escalation and reassessment](../workflows/authority-user-journeys.md#aj17--incident-resolution-closure-escalation-and-reassessment) | INC, MNT; SHR |
| [AJ18 — Infrastructure asset registration, condition history and lifecycle management](../workflows/authority-user-journeys.md#aj18--infrastructure-asset-registration-condition-history-and-lifecycle-management) | AST; SHR |
| [AJ19 — Personnel, teams, contractors, equipment, materials and expenditure management](../workflows/authority-user-journeys.md#aj19--personnel-teams-contractors-equipment-materials-and-expenditure-management) | RES; SHR |
| [AJ20 — Operational analytics, infrastructure intelligence and scoped reporting](../workflows/authority-user-journeys.md#aj20--operational-analytics-infrastructure-intelligence-and-scoped-reporting) | ANA, REP; SHR |
| [MJ01 — Moderation workspace, incoming queue and review prioritization](../workflows/moderation-user-journeys.md#mj01--moderation-workspace-incoming-queue-and-review-prioritization) | MOD; SHR |
| [MJ02 — Report inspection, evidence quality and human verification](../workflows/moderation-user-journeys.md#mj02--report-inspection-evidence-quality-and-human-verification) | MOD; SHR |
| [MJ03 — AI-assisted pothole assessment, confidence review and human intervention](../workflows/moderation-user-journeys.md#mj03--ai-assisted-pothole-assessment-confidence-review-and-human-intervention) | MOD; SHR |
| [MJ04 — Report approval, rejection and additional evidence requests](../workflows/moderation-user-journeys.md#mj04--report-approval-rejection-and-additional-evidence-requests) | MOD; SHR |
| [MJ05 — Report reclassification, location correction and information validation](../workflows/moderation-user-journeys.md#mj05--report-reclassification-location-correction-and-information-validation) | MOD; SHR |
| [MJ06 — Duplicate comparison, report association, incident merging and merge reversal](../workflows/moderation-user-journeys.md#mj06--duplicate-comparison-report-association-incident-merging-and-merge-reversal) | MOD; SHR |
| [MJ07 — Evidence privacy review, anonymization and controlled disclosure](../workflows/moderation-user-journeys.md#mj07--evidence-privacy-review-anonymization-and-controlled-disclosure) | MOD; SHR |
| [MJ08 — Reporter trust, abuse detection and authorized reporting restrictions](../workflows/moderation-user-journeys.md#mj08--reporter-trust-abuse-detection-and-authorized-reporting-restrictions) | MOD; SHR |
| [MJ09 — Moderation appeals, escalated review and decision correction](../workflows/moderation-user-journeys.md#mj09--moderation-appeals-escalated-review-and-decision-correction) | MOD; SHR |
| [MJ10 — Moderation quality assurance, verification analytics and decision history](../workflows/moderation-user-journeys.md#mj10--moderation-quality-assurance-verification-analytics-and-decision-history) | ANA, MOD; SHR |
| [GJ01 — Governance workspace, institutional oversight and accountability overview](../workflows/governance-user-journeys.md#gj01--governance-workspace-institutional-oversight-and-accountability-overview) | GOV; SHR |
| [GJ02 — Authority organization registration, configuration and lifecycle management](../workflows/governance-user-journeys.md#gj02--authority-organization-registration-configuration-and-lifecycle-management) | ADM; SHR |
| [GJ03 — Jurisdiction boundaries, asset responsibility and coverage-gap management](../workflows/governance-user-journeys.md#gj03--jurisdiction-boundaries-asset-responsibility-and-coverage-gap-management) | ADM; SHR |
| [GJ04 — Authority user invitations, account administration and membership management](../workflows/governance-user-journeys.md#gj04--authority-user-invitations-account-administration-and-membership-management) | USR; SHR |
| [GJ05 — Role assignment, granular permissions, delegated administration and access review](../workflows/governance-user-journeys.md#gj05--role-assignment-granular-permissions-delegated-administration-and-access-review) | USR; SHR |
| [GJ06 — Reporting taxonomy and category-specific form configuration](../workflows/governance-user-journeys.md#gj06--reporting-taxonomy-and-category-specific-form-configuration) | CFG; SHR |
| [GJ07 — Incident routing policy configuration, simulation and validation](../workflows/governance-user-journeys.md#gj07--incident-routing-policy-configuration-simulation-and-validation) | CFG; SHR |
| [GJ08 — Severity, priority, service-level and escalation policy management](../workflows/governance-user-journeys.md#gj08--severity-priority-service-level-and-escalation-policy-management) | CFG; SHR |
| [GJ09 — Configuration review, approval, activation, versioning and controlled rollback](../workflows/governance-user-journeys.md#gj09--configuration-review-approval-activation-versioning-and-controlled-rollback) | CFG; SHR |
| [GJ10 — Regional and national oversight, institutional performance and inter-authority coordination](../workflows/governance-user-journeys.md#gj10--regional-and-national-oversight-institutional-performance-and-inter-authority-coordination) | ANA, GOV; SHR |
| [GJ11 — Platform health, AI monitoring, data quality and integration governance](../workflows/governance-user-journeys.md#gj11--platform-health-ai-monitoring-data-quality-and-integration-governance) | PLT; SHR |
| [GJ12 — Audit history, sensitive decision review and exceptional privileged access](../workflows/governance-user-journeys.md#gj12--audit-history-sensitive-decision-review-and-exceptional-privileged-access) | GOV; SHR |
| [GJ13 — Privacy governance, retention, disclosure and data-subject requests](../workflows/governance-user-journeys.md#gj13--privacy-governance-retention-disclosure-and-data-subject-requests) | GOV; SHR |
| [GJ14 — Institutional communications, aggregate publication and governance reporting](../workflows/governance-user-journeys.md#gj14--institutional-communications-aggregate-publication-and-governance-reporting) | REP, COM, GOV; SHR |

## Interface family accounting

All individual IDs, types, titles, parent modules/routes, permissions, requirement/journey references, states and priorities are in the inventory. No individual title source was found beyond the supplied family allocation; derived titles and route choices remain proposals (DEC26). Each of the 479 entries has baseline references; none is an unreferenced interface. Types P/T/W/D/M/S and priorities P0–P4 have separate meanings.

| Family | Inclusive IDs | Count | Journey context |
| --- | --- | --- | --- |
| PUB | PUB01–PUB12 | 12 | CJ01 |
| AUT | AUT01–AUT13 | 13 | CJ02 CJ03 |
| AUA | AUA01–AUA13 | 13 | AJ01 |
| CIT | CIT01–CIT06 | 6 | CJ04 |
| RPT | RPT01–RPT26 | 26 | CJ05 CJ06 CJ07 CJ08 |
| EXP | EXP01–EXP14 | 14 | CJ09 CJ10 |
| MYR | MYR01–MYR16 | 16 | CJ11 CJ12 CJ14 |
| NOT | NOT01–NOT06 | 6 | CJ13 |
| SET | SET01–SET16 | 16 | CJ15 |
| DSH | DSH01–DSH14 | 14 | AJ02 |
| INC | INC01–INC29 | 29 | AJ03 AJ04 AJ05 AJ06 AJ07 AJ17 |
| GEO | GEO01–GEO14 | 14 | AJ08 |
| INS | INS01–INS14 | 14 | AJ09 AJ10 |
| MNT | MNT01–MNT33 | 33 | AJ11 AJ12 AJ13 AJ14 AJ15 AJ16 AJ17 |
| AST | AST01–AST15 | 15 | AJ18 |
| RES | RES01–RES20 | 20 | AJ19 |
| ANA | ANA01–ANA34 | 34 | AJ20 MJ10 GJ10 |
| REP | REP01–REP12 | 12 | AJ20 GJ14 |
| MOD | MOD01–MOD29 | 29 | MJ01 MJ02 MJ03 MJ04 MJ05 MJ06 MJ07 MJ08 MJ09 MJ10 |
| ADM | ADM01–ADM18 | 18 | GJ02 GJ03 |
| USR | USR01–USR17 | 17 | GJ04 GJ05 |
| CFG | CFG01–CFG25 | 25 | GJ06 GJ07 GJ08 GJ09 |
| COM | COM01–COM15 | 15 | GJ14 |
| PLT | PLT01–PLT20 | 20 | GJ11 |
| GOV | GOV01–GOV18 | 18 | GJ01 GJ10 GJ12 GJ13 GJ14 |
| SHR | SHR01–SHR30 | 30 | All 59 journeys |

## Category coverage

All categories share C04.01–C04.04, A09.08, A10.14–A10.15; RPT category/form selection, EXP/GEO category filtering, MOD human verification and CFG versioned administration. Their journey path is CJ05/CJ06 → MJ02/MJ05 → AJ03/AJ08 with GJ06 governance; analytical use is MET01–MET06/MET15. AI-assisted pothole assessment does not limit other categories' reportability or certify engineering findings. Subtype examples remain examples, not invented subtype IDs.

| Category | Canonical title | Additional constraint |
| --- | --- | --- |
| [RW01](reporting-taxonomy.md#rw01--road-surface-defects) | Road surface defects | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW02](reporting-taxonomy.md#rw02--unpaved-and-gravel-road-deterioration) | Unpaved and gravel road deterioration | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW03](reporting-taxonomy.md#rw03--road-shoulders-and-edges) | Road shoulders and edges | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW04](reporting-taxonomy.md#rw04--drainage-infrastructure) | Drainage infrastructure | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW05](reporting-taxonomy.md#rw05--flooding-and-water-related-hazards) | Flooding and water-related hazards | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW06](reporting-taxonomy.md#rw06--bridges-and-structural-assets) | Bridges and structural assets | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW07](reporting-taxonomy.md#rw07--traffic-signals) | Traffic signals | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW08](reporting-taxonomy.md#rw08--road-signs-and-directional-information) | Road signs and directional information | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW09](reporting-taxonomy.md#rw09--road-markings-and-delineation) | Road markings and delineation | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW10](reporting-taxonomy.md#rw10--street-lighting-and-electrical-infrastructure) | Street lighting and electrical infrastructure | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW11](reporting-taxonomy.md#rw11--speed-control-infrastructure) | Speed control infrastructure | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW12](reporting-taxonomy.md#rw12--roadside-safety-barriers) | Roadside safety barriers | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW13](reporting-taxonomy.md#rw13--pedestrian-infrastructure) | Pedestrian infrastructure | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW14](reporting-taxonomy.md#rw14--accessibility-infrastructure) | Accessibility infrastructure | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW15](reporting-taxonomy.md#rw15--public-transport-and-cycling-infrastructure) | Public transport and cycling infrastructure | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW16](reporting-taxonomy.md#rw16--physical-road-obstructions) | Physical road obstructions | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW17](reporting-taxonomy.md#rw17--geological-and-environmental-hazards) | Geological and environmental hazards | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW18](reporting-taxonomy.md#rw18--roadworks-and-construction-defects) | Roadworks and construction defects | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW19](reporting-taxonomy.md#rw19--road-encroachment-and-obstruction-of-public-space) | Road encroachment and obstruction of public space | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW20](reporting-taxonomy.md#rw20--temporary-traffic-incidents) | Temporary traffic incidents | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW21](reporting-taxonomy.md#rw21--road-design-and-recurring-safety-concerns) | Road design and recurring safety concerns | Citizen observation distinct from verified assessment; safe evidence rules pending |
| [RW22](reporting-taxonomy.md#rw22--unclassified-infrastructure-issues) | Unclassified infrastructure issues | Description and moderation reclassification review; never replaces RW01–RW21 |

## Roles, permissions and access scenarios

Role scope, all A/C/D cells and conditions remain canonical in the existing matrix. The tables below are lookup paths, not new allocations. Runtime eligibility requires the actual action grant, identity, organization/mandate, target/field scope and conditions together. R15 has no bypass. Interface matches below include overlapping baseline consumers and do not grant every action on that surface.

| Role | Representative journey context | Access source |
| --- | --- | --- |
| [R01 — Public visitor](roles-and-access-control.md#r01--public-visitor) | CJ01 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R02 — Registered citizen](roles-and-access-control.md#r02--registered-citizen) | CJ02–CJ15 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R03 — Authority officer](roles-and-access-control.md#r03--authority-officer) | AJ02–AJ08, AJ17 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R04 — Infrastructure inspector](roles-and-access-control.md#r04--infrastructure-inspector) | AJ09–AJ10, AJ16 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R05 — Maintenance officer](roles-and-access-control.md#r05--maintenance-officer) | AJ11–AJ17 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R06 — Maintenance contractor](roles-and-access-control.md#r06--maintenance-contractor) | AJ15–AJ16 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R07 — Maintenance supervisor](roles-and-access-control.md#r07--maintenance-supervisor) | AJ14–AJ17 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R08 — Authority administrator](roles-and-access-control.md#r08--authority-administrator) | GJ02–GJ05 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R09 — Moderator](roles-and-access-control.md#r09--moderator) | MJ01–MJ10 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R10 — Moderation supervisor](roles-and-access-control.md#r10--moderation-supervisor) | MJ01–MJ10 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R11 — Regional oversight officer](roles-and-access-control.md#r11--regional-oversight-officer) | GJ01, GJ10 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R12 — National oversight officer](roles-and-access-control.md#r12--national-oversight-officer) | GJ01, GJ10, GJ14 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R13 — Analyst / auditor](roles-and-access-control.md#r13--analyst--auditor) | AJ20, MJ10, GJ10, GJ12 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R14 — Platform administrator](roles-and-access-control.md#r14--platform-administrator) | GJ09, GJ11 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |
| [R15 — Super administrator](roles-and-access-control.md#r15--super-administrator) | GJ05, GJ12 (only eligible grants) | [All 115 allocation rows](permissions-matrix.md#permission-catalogue-and-domain-matrices) |

| Existing permission | Canonical domain | Representative consumer interfaces | Existing scenario links |
| --- | --- | --- | --- |
| `public_information.view` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | PUB01–PUB12 | PV21 |
| `citizen_account.manage` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | AUT07–AUT09, AUT12–AUT13, CIT03, SET01–SET16 | No dedicated PV scenario; future action-specific tests needed |
| `personal_data.export` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | AUT11 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_account.delete` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | AUT10 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_reports.create` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | CIT02, RPT01–RPT26 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_reports.view` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | CIT01–CIT06, MYR01–MYR05, MYR08–MYR09 | PV02 |
| `citizen_evidence.submit` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | MYR06 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_reports.withdraw` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | MYR07 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_confirmations.create` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | MYR10–MYR12 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_review.request` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | MYR13–MYR14 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_infrastructure.view` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | CIT01, CIT03–CIT06, EXP01–EXP12, EXP14 | PV01 |
| `citizen_incidents.follow` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | MYR15–MYR16 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_notifications.manage` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | NOT01–NOT06 | No dedicated PV scenario; future action-specific tests needed |
| `citizen_links.share` | [Public and citizen access](permissions-matrix.md#public-and-citizen-access) | EXP13 | No dedicated PV scenario; future action-specific tests needed |
| `authority_workspace.view` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | DSH01–DSH13 | PV28 |
| `incidents.view` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC01–INC05, INC07, INC22, INC24 | PV04, PV05, PV14, PV18 |
| `incidents.acknowledge` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC08 | No dedicated PV scenario; future action-specific tests needed |
| `incidents.assign` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC14 | PV15 |
| `incidents.transfer` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC15, INC26 | PV27 |
| `incident_severity.assess` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC11 | No dedicated PV scenario; future action-specific tests needed |
| `incident_priority.assess` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC12 | No dedicated PV scenario; future action-specific tests needed |
| `incident_priority.override` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC13 | PV22 |
| `incident_notes.create` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC16 | No dedicated PV scenario; future action-specific tests needed |
| `incident_status.change` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC17, INC19, INC28 | No dedicated PV scenario; future action-specific tests needed |
| `incidents.escalate` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC18 | No dedicated PV scenario; future action-specific tests needed |
| `incidents.merge` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC20, INC27, MOD14, MOD26 | No dedicated PV scenario; future action-specific tests needed |
| `incident_merges.reverse` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | MOD15, MOD27 | PV24 |
| `temporary_hazards.expire` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC21 | PV25 |
| `incident_resolution.verify` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC23, INC29, MNT32 | No dedicated PV scenario; future action-specific tests needed |
| `incidents.close` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC23, INC29, MNT32 | No dedicated PV scenario; future action-specific tests needed |
| `incidents.export` | [Authority workspace and incidents](permissions-matrix.md#authority-workspace-and-incidents) | INC25, REP02 | No dedicated PV scenario; future action-specific tests needed |
| `geospatial.view` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | GEO01–GEO14 | No dedicated PV scenario; future action-specific tests needed |
| `inspections.schedule` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | INC09, INS01, INS03, INS07, INS09, MNT10 | No dedicated PV scenario; future action-specific tests needed |
| `inspections.record` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | INS02, INS08, INS10–INS13, MNT11 | No dedicated PV scenario; future action-specific tests needed |
| `assessments.record` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | INC10, INS04–INS05, INS13, AST07 | No dedicated PV scenario; future action-specific tests needed |
| `assets.view` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | INS06–INS08, AST01, AST03–AST06, AST08–AST12, AST14 | PV31 |
| `assets.create` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | AST02 | No dedicated PV scenario; future action-specific tests needed |
| `assets.edit` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | AST02, AST13 | No dedicated PV scenario; future action-specific tests needed |
| `assets.export` | [Geospatial, inspections and assets](permissions-matrix.md#geospatial-inspections-and-assets) | AST15 | No dedicated PV scenario; future action-specific tests needed |
| `work_orders.view` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT01–MNT02, MNT05, MNT23 | No dedicated PV scenario; future action-specific tests needed |
| `work_orders.create` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT03, MNT06–MNT08, MNT25 | No dedicated PV scenario; future action-specific tests needed |
| `work_orders.edit` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT04, MNT15, MNT25, MNT32 | No dedicated PV scenario; future action-specific tests needed |
| `work_orders.assign` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | INS09, MNT12–MNT13 | No dedicated PV scenario; future action-specific tests needed |
| `maintenance_schedules.edit` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT09, MNT28 | No dedicated PV scenario; future action-specific tests needed |
| `work_progress.record` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT16, MNT20, MNT26 | No dedicated PV scenario; future action-specific tests needed |
| `work_orders.hold` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT17, MNT27, MNT33 | No dedicated PV scenario; future action-specific tests needed |
| `work_orders.cancel` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT17, MNT27, MNT33 | No dedicated PV scenario; future action-specific tests needed |
| `work_completion.submit` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT21, MNT29 | PV06 |
| `repair_completion.approve` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT22, MNT29–MNT31 | PV07, PV08, PV09, PV17 |
| `repair_completion.return` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT22, MNT29–MNT31 | No dedicated PV scenario; future action-specific tests needed |
| `maintenance.export` | [Maintenance work and scheduling](permissions-matrix.md#maintenance-work-and-scheduling) | MNT24, REP02 | No dedicated PV scenario; future action-specific tests needed |
| `resources.view` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | RES01–RES02, RES04–RES06, RES08, RES10–RES12 | No dedicated PV scenario; future action-specific tests needed |
| `teams.edit` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | RES03, RES15 | No dedicated PV scenario; future action-specific tests needed |
| `resource_allocations.edit` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | MNT14, MNT27, RES07, RES09, RES16–RES18 | No dedicated PV scenario; future action-specific tests needed |
| `material_consumption.record` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | RES09, RES17–RES18 | No dedicated PV scenario; future action-specific tests needed |
| `resource_costs.view` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | MNT18–MNT19, RES13, RES19 | No dedicated PV scenario; future action-specific tests needed |
| `cost_estimates.edit` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | MNT18 | No dedicated PV scenario; future action-specific tests needed |
| `expenditure.record` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | MNT19, RES19 | No dedicated PV scenario; future action-specific tests needed |
| `resources.export` | [Resources and expenditure](permissions-matrix.md#resources-and-expenditure) | RES14, RES20 | No dedicated PV scenario; future action-specific tests needed |
| `analytics.view` | [Analytics and reporting](permissions-matrix.md#analytics-and-reporting) | INS14, ANA01–ANA24, ANA30–ANA32, REP03–REP04, REP11 | No dedicated PV scenario; future action-specific tests needed |
| `analytics.drilldown` | [Analytics and reporting](permissions-matrix.md#analytics-and-reporting) | ANA25 | PV19 |
| `analytics.scenario` | [Analytics and reporting](permissions-matrix.md#analytics-and-reporting) | ANA26–ANA28, ANA33 | No dedicated PV scenario; future action-specific tests needed |
| `analytics.export` | [Analytics and reporting](permissions-matrix.md#analytics-and-reporting) | DSH14, ANA29, ANA34, REP01, REP05–REP10, REP12 | PV19 |
| `moderation.view` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD01–MOD04, MOD20–MOD21 | No dedicated PV scenario; future action-specific tests needed |
| `evidence_redacted.view` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | INC06, MOD04 | PV10 |
| `evidence_quality.assess` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD05 | No dedicated PV scenario; future action-specific tests needed |
| `reports.verify` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD06–MOD08, MOD22–MOD23 | No dedicated PV scenario; future action-specific tests needed |
| `reports.approve` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD09, MOD24 | No dedicated PV scenario; future action-specific tests needed |
| `reports.reject` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD10, MOD24 | PV23 |
| `reports.reclassify` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD11, MOD25 | No dedicated PV scenario; future action-specific tests needed |
| `report_evidence.request` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD12 | No dedicated PV scenario; future action-specific tests needed |
| `report_associations.edit` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD13–MOD14, MOD25–MOD26 | No dedicated PV scenario; future action-specific tests needed |
| `evidence_privacy.review` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD16, MOD28 | No dedicated PV scenario; future action-specific tests needed |
| `evidence_unredacted.view` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | INC06, MOD16, MOD28 | PV11 |
| `reporter_identity.view` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD17 | PV03 |
| `reporter_trust.review` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD17 | No dedicated PV scenario; future action-specific tests needed |
| `reporting_restrictions.apply` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD18 | No dedicated PV scenario; future action-specific tests needed |
| `appeals.decide` | [Moderation, evidence and appeals](permissions-matrix.md#moderation-evidence-and-appeals) | MOD19, MOD29 | PV12 |
| `organizations.view` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | ADM02, ADM06, ADM08, ADM14–ADM15 | No dedicated PV scenario; future action-specific tests needed |
| `organizations.create` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | ADM03, ADM08–ADM09 | No dedicated PV scenario; future action-specific tests needed |
| `organizations.edit` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | ADM03–ADM04, ADM08–ADM11 | No dedicated PV scenario; future action-specific tests needed |
| `jurisdictions.configure` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | ADM05, ADM07, ADM12–ADM13, ADM16–ADM17 | No dedicated PV scenario; future action-specific tests needed |
| `authority_users.view` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | USR01, USR07 | No dedicated PV scenario; future action-specific tests needed |
| `authority_invitations.create` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | USR02, USR08–USR09 | No dedicated PV scenario; future action-specific tests needed |
| `authority_accounts.suspend` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | USR03, USR10, USR16 | No dedicated PV scenario; future action-specific tests needed |
| `roles.configure` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | USR04–USR05, USR12–USR14 | No dedicated PV scenario; future action-specific tests needed |
| `access_grants.assign` | [Institutional and access administration](permissions-matrix.md#institutional-and-access-administration) | USR04–USR06, USR11–USR14, GOV15 | PV13 |
| `taxonomy.configure` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG01, CFG08–CFG09 | No dedicated PV scenario; future action-specific tests needed |
| `report_forms.configure` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG02, CFG10–CFG11 | No dedicated PV scenario; future action-specific tests needed |
| `routing.configure` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG03, CFG12 | No dedicated PV scenario; future action-specific tests needed |
| `routing.simulate` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG04, CFG13–CFG14 | No dedicated PV scenario; future action-specific tests needed |
| `severity_policy.configure` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG05, CFG15–CFG16 | No dedicated PV scenario; future action-specific tests needed |
| `priority_policy.configure` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG05, CFG15–CFG16 | No dedicated PV scenario; future action-specific tests needed |
| `service_levels.configure` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG06, CFG17–CFG18 | No dedicated PV scenario; future action-specific tests needed |
| `configuration.approve` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG07, CFG19–CFG23, CFG25 | No dedicated PV scenario; future action-specific tests needed |
| `configuration.rollback` | [Policies and communications](permissions-matrix.md#policies-and-communications) | CFG07, CFG19–CFG23, CFG25 | No dedicated PV scenario; future action-specific tests needed |
| `communications.draft` | [Policies and communications](permissions-matrix.md#policies-and-communications) | COM01–COM10 | No dedicated PV scenario; future action-specific tests needed |
| `communications.publish` | [Policies and communications](permissions-matrix.md#policies-and-communications) | COM01–COM10 | No dedicated PV scenario; future action-specific tests needed |
| `platform_monitoring.view` | [Platform and integrations](permissions-matrix.md#platform-and-integrations) | PLT01–PLT09, PLT13–PLT14, PLT18 | No dedicated PV scenario; future action-specific tests needed |
| `integrations.view` | [Platform and integrations](permissions-matrix.md#platform-and-integrations) | PLT10–PLT11 | PV30 |
| `integration_recovery.request` | [Platform and integrations](permissions-matrix.md#platform-and-integrations) | PLT12, PLT17 | No dedicated PV scenario; future action-specific tests needed |
| `platform_features.configure` | [Platform and integrations](permissions-matrix.md#platform-and-integrations) | PLT15, PLT19 | PV16 |
| `platform_reports.export` | [Platform and integrations](permissions-matrix.md#platform-and-integrations) | PLT16, PLT20 | No dedicated PV scenario; future action-specific tests needed |
| `oversight.view` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | GOV01–GOV02, GOV06–GOV07 | No dedicated PV scenario; future action-specific tests needed |
| `accountability.review` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | GOV03 | No dedicated PV scenario; future action-specific tests needed |
| `coordination.review` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | GOV08 | No dedicated PV scenario; future action-specific tests needed |
| `audit.view` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | USR17, GOV04–GOV05, GOV15, GOV17 | No dedicated PV scenario; future action-specific tests needed |
| `audit.export` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | COM15, GOV14 | PV26 |
| `privacy_governance.review` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | GOV10 | No dedicated PV scenario; future action-specific tests needed |
| `data_subject_requests.review` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | GOV11, GOV18 | No dedicated PV scenario; future action-specific tests needed |
| `aggregate_publication.approve` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | COM11–COM14, GOV12 | PV29 |
| `governance_reports.export` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | REP01, REP11, COM15, GOV13–GOV14 | No dedicated PV scenario; future action-specific tests needed |
| `exceptional_access.request` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | USR06, USR11, USR13, USR17, GOV05, GOV15, GOV17 | No dedicated PV scenario; future action-specific tests needed |
| `exceptional_access.approve` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | USR06, USR11, USR13, USR15, GOV09, GOV15–GOV16 | PV32 |
| `exceptional_access.use` | [Governance, audit and privacy](permissions-matrix.md#governance-audit-and-privacy) | USR17, GOV05, GOV15, GOV17 | PV20 |

The 32 preserved scenarios cover selected risks, not exhaustive permission/transition tests. No new permission is fabricated to fill gaps: inspection assignment, resource CRUD, report/location correction, reopening, appeal correction and approval-to-service execution remain DEC05/DEC09/DEC12/DEC15/DEC17/DEC21.

| Scenario | Existing action(s) | Related proposed interface consumers |
| --- | --- | --- |
| [PV01 — Public visitor opens an incident link](permissions-matrix.md#permission-validation-scenarios) | `citizen_infrastructure.view` | CIT01, CIT03–CIT06, EXP01–EXP12, EXP14 |
| [PV02 — Citizen reads their own report](permissions-matrix.md#permission-validation-scenarios) | `citizen_reports.view` | CIT01–CIT06, MYR01–MYR05, MYR08–MYR09 |
| [PV03 — Citizen requests another reporter's private data](permissions-matrix.md#permission-validation-scenarios) | `reporter_identity.view` | MOD17 |
| [PV04 — Officer reads an assigned incident](permissions-matrix.md#permission-validation-scenarios) | `incidents.view` | INC01–INC05, INC07, INC22, INC24 |
| [PV05 — Officer reads an out-of-scope incident](permissions-matrix.md#permission-validation-scenarios) | `incidents.view` | INC01–INC05, INC07, INC22, INC24 |
| [PV06 — Contractor submits completion evidence](permissions-matrix.md#permission-validation-scenarios) | `work_completion.submit` | MNT21, MNT29 |
| [PV07 — Contractor attempts repair approval](permissions-matrix.md#permission-validation-scenarios) | `repair_completion.approve` | MNT22, MNT29–MNT31 |
| [PV08 — Supervisor tries to approve their own completed work](permissions-matrix.md#permission-validation-scenarios) | `repair_completion.approve` | MNT22, MNT29–MNT31 |
| [PV09 — Authorized independent inspector approves a repair](permissions-matrix.md#permission-validation-scenarios) | `repair_completion.approve` | MNT22, MNT29–MNT31 |
| [PV10 — Moderator reviews redacted evidence](permissions-matrix.md#permission-validation-scenarios) | `evidence_redacted.view` | INC06, MOD04 |
| [PV11 — Moderator without sensitive authorization opens an original](permissions-matrix.md#permission-validation-scenarios) | `evidence_unredacted.view` | INC06, MOD16, MOD28 |
| [PV12 — Original decision-maker attempts appeal decision](permissions-matrix.md#permission-validation-scenarios) | `appeals.decide` | MOD19, MOD29 |
| [PV13 — Authority administrator attempts self-escalation](permissions-matrix.md#permission-validation-scenarios) | `access_grants.assign` | USR04–USR06, USR11–USR14, GOV15 |
| [PV14 — Officer switches from organization A to B](permissions-matrix.md#permission-validation-scenarios) | `incidents.view` | INC01–INC05, INC07, INC22, INC24 |
| [PV15 — Regional oversight attempts operational assignment](permissions-matrix.md#permission-validation-scenarios) | `incidents.assign` | INC14 |
| [PV16 — National oversight attempts technical configuration](permissions-matrix.md#permission-validation-scenarios) | `platform_features.configure` | PLT15, PLT19 |
| [PV17 — Platform administrator attempts repair approval](permissions-matrix.md#permission-validation-scenarios) | `repair_completion.approve` | MNT22, MNT29–MNT31 |
| [PV18 — Permission revoked during an active session](permissions-matrix.md#permission-validation-scenarios) | `incidents.view` | INC01–INC05, INC07, INC22, INC24 |
| [PV19 — Analyst attempts unauthorized export or drilldown](permissions-matrix.md#permission-validation-scenarios) | `analytics.export`, `analytics.drilldown` | DSH14, ANA25, ANA29, ANA34, REP01, REP05–REP10, REP12 |
| [PV20 — Super administrator uses unapproved exceptional access](permissions-matrix.md#permission-validation-scenarios) | `exceptional_access.use` | USR17, GOV05, GOV15, GOV17 |
| [PV21 — Public visitor reads approved aggregate statistics](permissions-matrix.md#permission-validation-scenarios) | `public_information.view` | PUB01–PUB12 |
| [PV22 — Officer overrides priority with an explicit grant](permissions-matrix.md#permission-validation-scenarios) | `incident_priority.override` | INC13 |
| [PV23 — Moderator tries rejecting solely for low AI confidence](permissions-matrix.md#permission-validation-scenarios) | `reports.reject` | MOD10, MOD24 |
| [PV24 — Moderator reverses an authorized mistaken merge](permissions-matrix.md#permission-validation-scenarios) | `incident_merges.reverse` | MOD15, MOD27 |
| [PV25 — Moderator requests expiry of a permanent road defect](permissions-matrix.md#permission-validation-scenarios) | `temporary_hazards.expire` | INC21 |
| [PV26 — Auditor receives a purpose-bound audit export](permissions-matrix.md#permission-validation-scenarios) | `audit.export` | COM15, GOV14 |
| [PV27 — Unrelated roles try combining a grant in A with scope in B](permissions-matrix.md#permission-validation-scenarios) | `incidents.transfer` | INC15, INC26 |
| [PV28 — Authority account has not completed required MFA](permissions-matrix.md#permission-validation-scenarios) | `authority_workspace.view` | DSH01–DSH13 |
| [PV29 — National reviewer approves a safe aggregate version](permissions-matrix.md#permission-validation-scenarios) | `aggregate_publication.approve` | COM11–COM14, GOV12 |
| [PV30 — Technical administrator requests secret-bearing metadata](permissions-matrix.md#permission-validation-scenarios) | `integrations.view` | PLT10–PLT11 |
| [PV31 — Contractor follows an unrelated asset link](permissions-matrix.md#permission-validation-scenarios) | `assets.view` | INS06–INS08, AST01, AST03–AST06, AST08–AST12, AST14 |
| [PV32 — Independent privileged reviewer approves bounded access](permissions-matrix.md#permission-validation-scenarios) | `exceptional_access.approve` | USR06, USR11, USR13, USR15, GOV09, GOV15–GOV16 |

## Analytical and lifecycle dependency crosswalk

Metric calculations and their limits remain in the catalogue. Relevant requirement IDs are linked there; consumer interfaces below use the inventory. All filters preserve authorized scope and provenance. No metric makes an operational decision or proves legal/engineering compliance.

| Metric | Baseline coverage | Interfaces |
| --- | --- | --- |
| [MET01 — Accepted report volume](../analytics/metric-catalogue.md#met01--accepted-report-volume) | C04.29 A08.05 | DSH03 ANA05 |
| [MET02 — Unique incident volume](../analytics/metric-catalogue.md#met02--unique-incident-volume) | A03.05 A08.06 | INC01 ANA06 |
| [MET03 — Unique eligible confirmations](../analytics/metric-catalogue.md#met03--unique-eligible-confirmations) | C04.23 A03.05 A08.21 | INC05 ANA21 |
| [MET04 — Active incident backlog](../analytics/metric-catalogue.md#met04--active-incident-backlog) | A02.06 A08.08 | DSH06 ANA08 |
| [MET05 — Backlog age](../analytics/metric-catalogue.md#met05--backlog-age) | A02.07 A08.09 | DSH07 ANA09 |
| [MET06 — Severity and priority distribution](../analytics/metric-catalogue.md#met06--severity-and-priority-distribution) | A03.11 A03.12 A08.07 | INC11 INC12 ANA07 |
| [MET07 — Response and acknowledgement time](../analytics/metric-catalogue.md#met07--response-and-acknowledgement-time) | A03.08 A08.13 | DSH11 ANA13 |
| [MET08 — Resolution time](../analytics/metric-catalogue.md#met08--resolution-time) | A03.23 A08.14 | DSH11 ANA14 |
| [MET09 — Verification rate](../analytics/metric-catalogue.md#met09--verification-rate) | A09.08 A08.23 | MOD08 ANA23 |
| [MET10 — Work completion count and mix](../analytics/metric-catalogue.md#met10--work-completion-count-and-mix) | A05.22 A05.23 A08.16 | MNT22 ANA16 |
| [MET11 — On-time completion](../analytics/metric-catalogue.md#met11--on-time-completion) | A05.09 A05.17 A08.15 | MNT09 ANA15 |
| [MET12 — Maintenance delay duration](../analytics/metric-catalogue.md#met12--maintenance-delay-duration) | A05.17 A08.15 | MNT17 ANA15 |
| [MET13 — Reopening rate](../analytics/metric-catalogue.md#met13--reopening-rate) | A03.23 A08.22 | INC23 ANA22 |
| [MET14 — Recurring defect occurrence](../analytics/metric-catalogue.md#met14--recurring-defect-occurrence) | A06.09 A08.12 | AST09 ANA12 |
| [MET15 — Geographic issue density](../analytics/metric-catalogue.md#met15--geographic-issue-density) | A04.09 A04.10 A08.10 | GEO08 ANA10 |
| [MET16 — Validated asset condition distribution](../analytics/metric-catalogue.md#met16--validated-asset-condition-distribution) | A06.07 A08.11 | AST07 ANA11 |
| [MET17 — Inspection coverage](../analytics/metric-catalogue.md#met17--inspection-coverage) | A05.10 A05.11 A08.17 | INS14 ANA17 |
| [MET18 — Inspection findings mix](../analytics/metric-catalogue.md#met18--inspection-findings-mix) | A05.11 A08.17 | INS02 ANA17 |
| [MET19 — Asset deterioration](../analytics/metric-catalogue.md#met19--asset-deterioration) | A06.12 A08.26 | AST12 ANA26 |
| [MET20 — Team workload](../analytics/metric-catalogue.md#met20--team-workload) | A07.11 A08.19 | RES11 ANA19 |
| [MET21 — Resource utilization](../analytics/metric-catalogue.md#met21--resource-utilization) | A07.12 A08.19 | RES12 ANA19 |
| [MET22 — Material allocation and consumption](../analytics/metric-catalogue.md#met22--material-allocation-and-consumption) | A07.09 A05.14 | RES09 MNT14 |
| [MET23 — Estimated allocated and actual expenditure](../analytics/metric-catalogue.md#met23--estimated-allocated-and-actual-expenditure) | A05.18 A05.19 A08.18 | RES13 ANA18 |
| [MET24 — Cost per completed repair](../analytics/metric-catalogue.md#met24--cost-per-completed-repair) | A05.22 A08.18 | MNT22 ANA18 |
| [MET25 — Contractor outcomes](../analytics/metric-catalogue.md#met25--contractor-outcomes) | A07.05 A08.15 | RES05 ANA15 |
| [MET26 — Moderation backlog and review duration](../analytics/metric-catalogue.md#met26--moderation-backlog-and-review-duration) | A09.01 A09.20 A08.23 | MOD01 MOD20 |
| [MET27 — Moderation decision patterns](../analytics/metric-catalogue.md#met27--moderation-decision-patterns) | A09.09 A09.10 A09.11 A09.12 A09.20 | MOD09 MOD10 MOD20 |
| [MET28 — Duplicate association and merge corrections](../analytics/metric-catalogue.md#met28--duplicate-association-and-merge-corrections) | A09.14 A09.15 | MOD14 MOD15 |
| [MET29 — Privacy processing exceptions](../analytics/metric-catalogue.md#met29--privacy-processing-exceptions) | A09.16 A11.13 | MOD16 PLT13 |
| [MET30 — Appeal outcomes](../analytics/metric-catalogue.md#met30--appeal-outcomes) | A09.19 A09.20 | MOD19 MOD20 |
| [MET31 — AI precision](../analytics/metric-catalogue.md#met31--ai-precision) | A08.24 A11.06 | ANA24 PLT06 |
| [MET32 — AI recall and proposed detection target](../analytics/metric-catalogue.md#met32--ai-recall-and-proposed-detection-target) | A08.24 A11.06 | ANA24 PLT06 |
| [MET33 — AI F1 and error analysis](../analytics/metric-catalogue.md#met33--ai-f1-and-error-analysis) | A08.24 A09.07 A11.06 | ANA24 MOD07 PLT06 |
| [MET34 — Human corrections of model output](../analytics/metric-catalogue.md#met34--human-corrections-of-model-output) | A09.06 A09.07 A09.08 | MOD06 MOD07 MOD08 |
| [MET35 — Service-level and governance exceptions](../analytics/metric-catalogue.md#met35--service-level-and-governance-exceptions) | A12.06 A12.07 A10.19 | GOV06 GOV07 CFG06 |
| [MET36 — Platform health and data quality](../analytics/metric-catalogue.md#met36--platform-health-and-data-quality) | A11.02 A11.03 A11.04 A11.08 S28 | PLT02 PLT03 PLT04 PLT08 |
| [MET37 — Active citizen contributors](../analytics/metric-catalogue.md#met37--active-citizen-contributors) | A08.21 C07.11 | ANA21 |
| [MET38 — Predicted deterioration and maintenance demand](../analytics/metric-catalogue.md#met38--predicted-deterioration-and-maintenance-demand) | A08.26 A08.27 | ANA26 ANA27 |
| [MET39 — Prescriptive maintenance scenario comparison](../analytics/metric-catalogue.md#met39--prescriptive-maintenance-scenario-comparison) | A08.28 | ANA28 ANA33 |

| Entity / dependency | Requirements and journeys | Interface / metric coverage | Trusted integration / decisions |
| --- | --- | --- | --- |
| Reports and local operations | C04, C06; DI02, DI03, DI10, DI11; CJ05–CJ08, CJ11–CJ12 | RPT, MYR, MOD; MET01, MET09 | Accepted submission, versioned original evidence, idempotency and synchronization; DEC09–DEC11, DEC29 |
| Verification/moderation cases | A09, GV17, DI12; MJ01–MJ10 | MOD; MET26–MET34 | Human review, privacy derivatives, separate appeal decisions; DEC04, DEC21–DEC23 |
| Incidents: 13 principal / 8 alternative labels | A03, DI04–DI09; AJ03–AJ08, AJ17 | INC, GEO, EXP, MYR; MET02–MET09, MET13–MET15 | Lifecycle permission checks, merges, independent resolution, routing; DEC08, DEC10, DEC12, DEC19 |
| Inspections | A05.10–A05.12, DI07; AJ09–AJ10 | INS, AST; MET17–MET19 | Qualified assignment, findings and completion validation; DEC15, DEC18 |
| Work orders and linked defects | A05, DI06–DI08; AJ11–AJ17 | MNT, RES; MET10–MET12, MET20–MET25 | Atomic links, scheduling/resources and incomplete coverage; DEC16–DEC18 |
| Repair completion reviews | A05.22, GV16, DI08; AJ16–AJ17 | MNT, INC; MET08, MET10, MET11 | Independent approval distinct from incident resolution; DEC18 |
| Appeals | A09.19, GV17, DI18; MJ09 | MOD; MET30 | Independent review, accepted decision correction authority; DEC21 |
| Reassessment requests | C06.15, A03.23, DI07, DI18; CJ14, AJ17 | MYR, INC; MET13 | Feedback does not reopen; new authorized lifecycle cycle; DEC12 |
| Governance/configuration | AC01–AC20, GV01–GV25, DI14–DI15; GJ01–GJ14 | ADM, USR, CFG, COM, GOV; MET35 | Identity, mandate, field scopes, review/execution, audit and finite exceptional access; DEC01–DEC07 |
| Analytical provenance and platform services | S23–S30, DI16–DI18; AJ20, MJ10, GJ11 | ANA, REP, PLT, SHR; MET01–MET39 | Reproducible fixtures, versioned definitions, source/freshness and real telemetry; DEC20, DEC23, DEC29 |

See [proposed lifecycle reconciliation](../workflows/incident-lifecycle.md#batch-04e-proposed-reconciliation) for all transition details, notification/audit/recovery contract and citizen mappings. Notification delivery, routing, AI, evidence anonymization, authorization, audit integrity, merge concurrency and live maintenance services are deferred integrations; frontend mocks provide no production security.

## Findings and validation limits

No baseline ID is uncovered by the proposed inventory and no interface is orphaned from baseline references. Extension consumers intentionally overlap baseline behaviors, especially access, privacy, audit, lifecycle and shared reliability. All 59 journeys have contextual module consumers. Exact acceptance-to-test cases, every transition permission and full end-to-end coverage are not yet approved or implemented. Some permissions have no dedicated existing PV scenario; this is visible above, not disguised as test coverage.

The original 29-topic crosswalk is preserved in the [decision register](decision-register.md#original-29-topic-crosswalk); 30 consolidated open decisions include new source, tooling, integration and approval gaps. F1–F60 cannot be reconciled conclusively without the original source. Approved source scope resolves the public-access interpretation for this specification but does not change root PLAN.md. Lifecycle labels, baseline documents, roles, permission allocations and earlier journeys remain preserved. Current validation evidence belongs in [progress](../implementation/progress.md); no application, authorization, AI, accessibility or backend tests are claimed.
