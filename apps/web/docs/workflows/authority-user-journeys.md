# Roadwatch Ghana authority user journeys

**Batch 04B — Proposed detailed journey formulations, pending product-owner approval and reconciliation.** Neuvora · Roadwatch Ghana · 15 December 2026.

Source: the supplied Batch 04B brief, following Batch 04A at `36084b3`. No existing AJ01–AJ20 allocation was found in frontend documentation; the proposed allocation is used here. These 20 journeys describe planned behavior within the single interconnected authority experience of the approved [architecture](../architecture/overview.md). They do not establish implemented services, finalized layouts or screen identifiers; Batch 05 will reconcile the interface inventory.

Planning baseline: [authority requirements](../requirements/authority-functional-requirements.md), [shared requirements](../requirements/shared-functional-requirements.md), [taxonomy](../requirements/reporting-taxonomy.md), [incident lifecycle](incident-lifecycle.md), [citizen journeys](citizen-user-journeys.md), [roles](../requirements/roles-and-access-control.md), [permission matrix](../requirements/permissions-matrix.md), [access control extensions](../requirements/access-control-requirements.md) and [governance extensions](../requirements/governance-requirements.md).

## Common journey conditions

Every journey below inherits these conditions in addition to its specific prerequisites and scope:

- **Identity and permission** — Active authority identity, email authentication, required verification/MFA and current membership are prerequisites to protected access. AJ01 allows only permitted onboarding/recovery before those prerequisites are met. Role labels describe candidate actors; each action retains its existing A/C/D allocation, explicit conditional grant, scope and workflow conditions. Listing several actors/permissions never grants their union to one person.
- **Scope** — Bind permission, active organization, authorized jurisdiction, asset responsibility, assignment and field access to the same context. Cross-organization oversight needs an explicit mandate. Geography alone does not establish ownership. R06 remains limited to assigned work and necessary fields. Technical administration, inspector status, regional/national rank and R15 do not provide operational approval bypasses.
- **Recovery** — Distinguish loading, empty, failed, stale and partial data. Preserve permitted input on recoverable failure. Cancel an unaccepted edit without altering accepted service state; do not imply client cancellation reverses an already accepted operation. Reauthorize retries and prevent duplicate mutations through future idempotency contracts. Conflicts require current accepted state and explicit resolution, not silent overwrites.
- **Access changes** — Expiry, suspension, revoked grants or organization switching invalidates affected views, selections, exports, notifications, caches and pending responses. Keep drafts/operations bound to their original context; never replay a privileged change in another organization. Preserve local input only where approved storage/privacy policy permits.
- **Experience** — Desktop-first operational work must remain usable on tablet/mobile web. Provide semantic tables, chart summaries, form labels, visible keyboard focus, touch controls, non-map alternatives and reduced motion. Use en-GH, Africa/Accra and GHS where applicable. These are future accessibility expectations, not tested compliance.
- **Analytics** — Indicators are subject to their underlying dataset/field grants and separate drilldown/export authorization. State scope, period, definitions, units, denominators, source, freshness and uncertainty. Missing values are not zero. Distinguish observed, estimated, simulated and predicted values. Reporting density is not validated road condition; correlation is not causation. Batch 06 owns detailed metric formulas and visualization standards.
- **History** — Preserve actor, active organization, action/entity, timestamp, relevant prior/resulting state, reason, authorization/approval reference, outcome and correlation reference under approved audit policy. Protect audit access and avoid secrets/unnecessary personal data. Ordinary operational interfaces cannot edit audit records; frontend history cannot prove backend integrity.
- **Delivery boundary** — Frontend forms, permission-aware controls and stateful, reproducible, replaceable mock services may later model these flows. They do not enforce production authorization. Trusted backend services must enforce record/field/action scope, concurrency, assignment, evidence, routing, maintenance, inventory and audit integrity. Real identity, integrations, storage and providers remain deferred. No dependency, paid service or implementation is introduced.

The shared requirements most relevant throughout are [S03](../requirements/shared-functional-requirements.md#s03--semantic-accessibility-and-wcag-22-aa-target), [S04](../requirements/shared-functional-requirements.md#s04--keyboard-navigation-and-focus-management), [S05](../requirements/shared-functional-requirements.md#s05--accessible-charts-tables-maps-and-alternative-data-representations), [S07](../requirements/shared-functional-requirements.md#s07--loading-and-progressive-loading-states), [S08](../requirements/shared-functional-requirements.md#s08--empty-and-no-results-states), [S09](../requirements/shared-functional-requirements.md#s09--error-handling-recovery-and-retry), [S10](../requirements/shared-functional-requirements.md#s10--stale-partial-and-unavailable-data-states), [S20](../requirements/shared-functional-requirements.md#s20--authentication-and-session-state-consistency), [S21](../requirements/shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions), [S22](../requirements/shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation), [S23](../requirements/shared-functional-requirements.md#s23--data-integrity-stable-identifiers-and-entity-relationships), [S24](../requirements/shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery), [S25](../requirements/shared-functional-requirements.md#s25--consistent-analytical-definitions-provenance-and-freshness), [S26](../requirements/shared-functional-requirements.md#s26--typed-service-interfaces-and-api-contracts), [S27](../requirements/shared-functional-requirements.md#s27--realistic-reproducible-and-replaceable-mock-services), [S29](../requirements/shared-functional-requirements.md#s29--automated-testing-and-regression-prevention), [S30](../requirements/shared-functional-requirements.md#s30--integration-readiness-and-environment-configuration).

## Entity and lifecycle interpretation

| Entity or event | Relationship and boundary |
| --- | --- |
| Citizen report | An individual submission; retain original evidence and provenance. Multiple reports may contribute to one incident without multiplying unique eligible confirmations. |
| Infrastructure incident | A distinct issue with separately recorded verification state; a reported concern is not automatically a verified engineering assessment. |
| Asset | A stable infrastructure record with location, responsibility and condition history; it may exist without reports or incidents. |
| Inspection | A separately identifiable assessment activity linked to an incident, asset, preventive programme, recurrence finding or authorized request. |
| Maintenance work order | A distinct scope of work with schedule, assignments, resources and costs. Support many-to-many incident/work-order links where operationally appropriate; work may originate without a report or incident. |
| Completion and verification | Execution, submitted completion evidence, independent repair approval, incident resolution verification and closure remain distinct. No completed work order automatically closes related incidents. |
| Citizen feedback | Evidence or a request for review. It does not independently approve work or automatically reopen an incident. |

The approved [13 primary stages and eight alternative states](incident-lifecycle.md) remain unchanged. Work-order terms such as proposed work, scheduled work, execution progress, completion awaiting review and returned for rework describe **proposed workflow concepts**, not an approved state enumeration. A candidate sequence is creation → assignment/scheduling → execution → completion submission → independent review, with reasoned hold/reschedule or return-for-rework branches where authorized. Exact transitions, cancellation, rejection, inspection assignment and incident effects are reserved for Batch 04E; DI01–DI18 are not drafted here.

## AJ01 — Authority invitation, account activation and secure authentication

- **Primary and supporting actors** — Invited authority user; delegated R08/R15 inviter and identity service.
- **Operational objective** — Activate authorized institutional access.
- **Entry points and triggers** — Invitation, sign-in, recovery or protected destination.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`authority_invitations.create`](../requirements/permissions-matrix.md#institutional-and-access-administration), [`authority_workspace.view`](../requirements/permissions-matrix.md#authority-workspace-and-incidents). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Only the invitation's eligible association is selectable; onboarding exposes no operational records.
- **Baseline requirement references** — [A01.01](../requirements/authority-functional-requirements.md#a0101--dedicated-authority-sign-in), [A01.02](../requirements/authority-functional-requirements.md#a0102--invitation-only-onboarding), [A01.03](../requirements/authority-functional-requirements.md#a0103--accept-an-authority-invitation), [A01.04](../requirements/authority-functional-requirements.md#a0104--email-and-identity-verification), [A01.05](../requirements/authority-functional-requirements.md#a0105--required-multi-factor-authentication), [A01.06](../requirements/authority-functional-requirements.md#a0106--password-recovery-and-reset), [A01.07](../requirements/authority-functional-requirements.md#a0107--organization-association-and-selection), [A01.10](../requirements/authority-functional-requirements.md#a0110--manage-authority-sessions-and-expiry), [A01.11](../requirements/authority-functional-requirements.md#a0111--handle-restricted-authority-accounts), [A01.12](../requirements/authority-functional-requirements.md#a0112--access-denial-and-destination-recovery).
- **Permission and extension references** — Permissions above; [AC01](../requirements/access-control-requirements.md#ac01--centralized-authentication-and-session-context), [AC14](../requirements/access-control-requirements.md#ac14--authority-mfa-and-verification-prerequisites), [AC15](../requirements/access-control-requirements.md#ac15--invitation-based-authority-onboarding), [AC20](../requirements/access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts), [GV05](../requirements/governance-requirements.md#gv05--delegated-administrative-authority).
- **Required information and inputs** — Invitation, verified email/identity, required MFA and eligible organization.

**Main successful interaction flow**

1. Open invitation.
2. Validate its eligibility.
3. Complete identity verification and required MFA.
4. Authenticate by email.
5. Select authorized organization.
6. Recheck intended destination.

- **Alternative paths** — Expired/revoked invitation stays inactive and offers authorized renewal; recovery follows approved identity policy.
- **Error, cancellation and recovery** — Failed verification preserves safe input; suspended account or expired session denies protected access; cancel returns safe entry. Common recovery conditions apply.
- **Entity relationships and state changes** — Invitation/account/session state changes only after identity-service acceptance.
- **Expected user feedback** — Activation progress and safe denial/recovery without confidential identity details.
- **Contextual analytics and operational indicators** — Only own onboarding state; operational indicators unavailable before authorization.
- **Audit and decision history** — Invitation issuer, accepted association, verification outcome and access decisions; no credentials in audit. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible forms, focus/error summaries and mobile MFA/recovery; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Active authority session in an eligible organization.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real identity, invitations, MFA and session services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Provider, invitation validity, recovery and MFA methods pending.

## AJ02 — Role-specific workspace, assignments and operational overview

- **Primary and supporting actors** — Authority user R03–R15 within actual grants; assignment services.
- **Operational objective** — Understand permitted workload and act on priorities.
- **Entry points and triggers** — Authenticated entry, assignment notification or organization switch.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`authority_workspace.view`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incidents.view`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`work_orders.view`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`analytics.view`](../requirements/permissions-matrix.md#analytics-and-reporting). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A02.01](../requirements/authority-functional-requirements.md#a0201--role-specific-executive-overview), [A02.02](../requirements/authority-functional-requirements.md#a0202--scoped-operational-kpi-summaries), [A02.03](../requirements/authority-functional-requirements.md#a0203--report-and-unique-incident-volume), [A02.06](../requirements/authority-functional-requirements.md#a0206--unresolved-incident-backlog), [A02.07](../requirements/authority-functional-requirements.md#a0207--backlog-ageing), [A02.12](../requirements/authority-functional-requirements.md#a0212--priority-incidents-and-actionable-exceptions), [A02.13](../requirements/authority-functional-requirements.md#a0213--dashboard-scope-filters), [A01.07](../requirements/authority-functional-requirements.md#a0107--organization-association-and-selection).
- **Permission and extension references** — Permissions above; [AC04](../requirements/access-control-requirements.md#ac04--permission-aware-navigation), [AC07](../requirements/access-control-requirements.md#ac07--organization-membership-and-active-organization-scope), [AC12](../requirements/access-control-requirements.md#ac12--safe-organization-and-role-context-switching), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports).
- **Required information and inputs** — Current role grants, assignments, scoped summaries, filters.

**Main successful interaction flow**

1. Select eligible organization.
2. Resolve role-specific entry and indicators.
3. Review assigned tasks and exceptions.
4. Open an authorized record.

- **Alternative paths** — First-use/empty assignments show guidance; partial summaries show coverage; R06 receives assigned work only.
- **Error, cancellation and recovery** — Switching context clears or isolates old caches and late responses; revoked permission removes affected data; failed load offers scoped retry. Common recovery conditions apply.
- **Entity relationships and state changes** — Workspace selection changes context only; opening a task changes no operational state.
- **Expected user feedback** — Current organization, assignment freshness and actionable next step.
- **Contextual analytics and operational indicators** — Scoped incident volume/backlog/ageing and assigned maintenance workload; no implicit analytics grant.
- **Audit and decision history** — Log context/access changes as policy requires; operational decisions logged only on accepted actions. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Desktop-first semantic summaries with responsive tablet/mobile lists and non-color indicators; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Authorized user identifies a task or an explicit no-assignment state.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Final role-specific composition and metric definitions pending.

## AJ03 — Incident register, search, filtering and operational triage

- **Primary and supporting actors** — R03 officer; eligible scoped operational reviewers.
- **Operational objective** — Find and triage responsible incidents.
- **Entry points and triggers** — Register entry, dashboard exception or notification.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`incidents.view`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`analytics.view`](../requirements/permissions-matrix.md#analytics-and-reporting). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A03.01](../requirements/authority-functional-requirements.md#a0301--scoped-incident-register), [A03.02](../requirements/authority-functional-requirements.md#a0302--incident-search), [A03.03](../requirements/authority-functional-requirements.md#a0303--incident-filters-and-sorting), [A03.04](../requirements/authority-functional-requirements.md#a0304--incident-overview-and-details), [A03.05](../requirements/authority-functional-requirements.md#a0305--associated-reports-and-unique-confirmations), [A03.24](../requirements/authority-functional-requirements.md#a0324--incident-history-and-audit-trail), [A02.06](../requirements/authority-functional-requirements.md#a0206--unresolved-incident-backlog).
- **Permission and extension references** — Permissions above; [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports).
- **Required information and inputs** — Search terms, category/severity/status, jurisdiction and permitted incident/report relations.

**Main successful interaction flow**

1. Open scoped register.
2. Search/filter.
3. Inspect permitted detail and associated reports.
4. Distinguish volume from unique incidents.
5. Choose an authorized assessment/assignment action.

- **Alternative paths** — No results differs from missing data; duplicates retain original reports; contested responsibility moves to AJ07.
- **Error, cancellation and recovery** — Concurrent update refreshes accepted record before action; cancel filters changes no incident; errors preserve safe query. Common recovery conditions apply.
- **Entity relationships and state changes** — Read-only triage until a separately permitted action; many reports may relate to one incident.
- **Expected user feedback** — Result scope, freshness, uncertainty and action eligibility.
- **Contextual analytics and operational indicators** — Incident counts, unique confirmations, backlog ageing and severity/priority distribution separately.
- **Audit and decision history** — Record history accessible only within permitted fields; audit export needs distinct grant. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible sortable tables and readable mobile list; filters keyboard/touch operable; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — A responsible incident is identified with a valid next step.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Triage policy, detail fields and exact lifecycle action eligibility pending.

## AJ04 — Incident acknowledgement, evidence review and initial assessment

- **Primary and supporting actors** — R03 officer; R04 inspector and eligible R07 reviewer.
- **Operational objective** — Acknowledge responsibility and prepare assessment.
- **Entry points and triggers** — New routed incident or assigned triage task.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`incidents.acknowledge`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`evidence_redacted.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals), [`inspections.schedule`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`assessments.record`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A03.06](../requirements/authority-functional-requirements.md#a0306--privacy-safe-evidence-review), [A03.07](../requirements/authority-functional-requirements.md#a0307--incident-location-and-asset-context), [A03.08](../requirements/authority-functional-requirements.md#a0308--acknowledge-an-incident), [A03.09](../requirements/authority-functional-requirements.md#a0309--schedule-an-incident-assessment), [A03.10](../requirements/authority-functional-requirements.md#a0310--record-an-infrastructure-assessment).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV21](../requirements/governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance).
- **Required information and inputs** — Responsible incident, permitted evidence, location/asset context and preliminary observations.

**Main successful interaction flow**

1. Confirm responsibility/state.
2. Acknowledge with required context.
3. Inspect privacy-processed evidence.
4. Record permitted preliminary assessment or schedule inspection.
5. Await service confirmation.

- **Alternative paths** — Original evidence requires separate purpose-specific grant; missing evidence permits authorized follow-up; unknown ownership routes to AJ07.
- **Error, cancellation and recovery** — Missing/failed privacy processing blocks unauthorized disclosure; failed acknowledgement leaves prior state; preserve recoverable notes. Common recovery conditions apply.
- **Entity relationships and state changes** — Acknowledgement and assessment history are separate; observation is not automatically verified engineering severity.
- **Expected user feedback** — Accepted acknowledgement, pending assessment or clear blocked condition.
- **Contextual analytics and operational indicators** — Response/acknowledgement context and assessment backlog, with missing timestamps identified.
- **Audit and decision history** — Actor, scope, evidence references, assessment basis and accepted/rejected outcome. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible evidence descriptions, tables and forms without requiring a map; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Acknowledgement/assessment or inspection request accepted under eligible grants.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Evidence sufficiency, acknowledgment eligibility and assessment authority pending.

## AJ05 — Severity assessment, priority determination and authorized overrides

- **Primary and supporting actors** — R04 severity assessor; R03 priority officer; explicitly granted R07 or other catalogue-eligible assessor.
- **Operational objective** — Determine justified severity and operational priority.
- **Entry points and triggers** — Assessment findings, deterioration, new confirmations or priority review.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`incident_severity.assess`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incident_priority.assess`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incident_priority.override`](../requirements/permissions-matrix.md#authority-workspace-and-incidents). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A03.11](../requirements/authority-functional-requirements.md#a0311--assess-incident-severity), [A03.12](../requirements/authority-functional-requirements.md#a0312--assess-incident-priority), [A03.13](../requirements/authority-functional-requirements.md#a0313--record-authorized-priority-overrides), [A10.18](../requirements/authority-functional-requirements.md#a1018--configure-severity-and-priority-policy).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV12](../requirements/governance-requirements.md#gv12--severity-and-priority-policy-governance), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Physical findings, safety risk, eligible unique confirmations, importance/exposure, age, sensitive locations, deterioration, accessibility and evidence confidence.

**Main successful interaction flow**

1. Review findings and uncertainty.
2. Record authorized physical severity.
3. Assess separate operational priority using approved factors.
4. If explicitly permitted propose override with reason/review.
5. Retain accepted result/history.

- **Alternative paths** — Critical low-report incident can outrank minor high-volume incident; low AI confidence invites human assessment, not automatic rejection.
- **Error, cancellation and recovery** — Missing required basis/reason or stale record blocks acceptance; cancel retains prior assessment; conflict offers refreshed state. Common recovery conditions apply.
- **Entity relationships and state changes** — Severity and priority stored as distinct decisions with policy context; override does not rewrite original assessment.
- **Expected user feedback** — Separate labels and prior/current values; pending/rejected override never appears active.
- **Contextual analytics and operational indicators** — Severity/priority distributions, unresolved age and confidence; no invented formula or causal conclusion.
- **Audit and decision history** — Basis, policy version, reviewer/approval where required, override reason and previous/resulting values. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible scales with explanatory text; no color-only risk levels; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Authorized assessment/priority accepted or explicit unresolved review.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Engineering thresholds, scoring weights, review chain and eligibility pending.

## AJ06 — Incident assignment, coordination and operational handover

- **Primary and supporting actors** — R03 officer; conditionally granted R05/R07 and eligible receiving personnel.
- **Operational objective** — Assign responsible work without losing context.
- **Entry points and triggers** — Unassigned incident, workload change or reassignment request.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`incidents.assign`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incident_notes.create`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incidents.view`](../requirements/permissions-matrix.md#authority-workspace-and-incidents). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A03.14](../requirements/authority-functional-requirements.md#a0314--assign-and-reassign-incidents), [A03.16](../requirements/authority-functional-requirements.md#a0316--record-operational-notes), [A03.24](../requirements/authority-functional-requirements.md#a0324--incident-history-and-audit-trail), [A07.11](../requirements/authority-functional-requirements.md#a0711--team-workload-distribution).
- **Permission and extension references** — Permissions above; [AC07](../requirements/access-control-requirements.md#ac07--organization-membership-and-active-organization-scope), [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [AC12](../requirements/access-control-requirements.md#ac12--safe-organization-and-role-context-switching), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Incident, eligible assignee/team, jurisdiction/responsibility, current workload, handover notes.

**Main successful interaction flow**

1. Confirm responsible scope.
2. Review eligible assignee and workload.
3. Record assignment/handover reason and permitted notes.
4. Submit.
5. Confirm accepted assignment.

- **Alternative paths** — Unavailable assignee uses another eligible option or leaves assignment unresolved; cross-authority change follows AJ07.
- **Error, cancellation and recovery** — Conflicting assignment or scope change requires refresh; cancellation leaves original assignment; no replay across organizations. Common recovery conditions apply.
- **Entity relationships and state changes** — Incident assignment/history changes; no automatic work order, inspection assignment or transfer.
- **Expected user feedback** — Current and proposed assignee, pending acceptance and any conflict.
- **Contextual analytics and operational indicators** — Assigned workload, unassigned backlog and conflicting commitments only within granted scope.
- **Audit and decision history** — Previous/new assignee, actor, reason, scope and outcome. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible assignee search and clear responsive handover form; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Eligible assignment accepted with traceable handover.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Handover acceptance, assignment conflict and inspection-assignment scope pending.

## AJ07 — Jurisdiction exceptions, ownership uncertainty and inter-authority transfers

- **Primary and supporting actors** — R03/R07 with explicit transfer grant; delegated R08/R15 responsibility administrators and scoped oversight reviewers.
- **Operational objective** — Resolve responsibility or hand off an incident safely.
- **Entry points and triggers** — Overlapping boundaries, missing owner, inaccurate coordinates or routing exception.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`incidents.transfer`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`jurisdictions.configure`](../requirements/permissions-matrix.md#institutional-and-access-administration), [`coordination.review`](../requirements/permissions-matrix.md#governance-audit-and-privacy). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Both transfer contexts require explicit authorization; unknown ownership stays unresolved.
- **Baseline requirement references** — [A03.15](../requirements/authority-functional-requirements.md#a0315--transfer-incidents-between-authorities), [A10.05](../requirements/authority-functional-requirements.md#a1005--manage-jurisdiction-boundaries), [A10.06](../requirements/authority-functional-requirements.md#a1006--review-jurisdiction-overlaps-and-gaps), [A10.07](../requirements/authority-functional-requirements.md#a1007--configure-road-and-asset-ownership), [A12.08](../requirements/authority-functional-requirements.md#a1208--inter-authority-transfer-oversight).
- **Permission and extension references** — Permissions above; [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [GV02](../requirements/governance-requirements.md#gv02--jurisdiction-definition-and-boundary-governance), [GV03](../requirements/governance-requirements.md#gv03--jurisdiction-overlap-and-coverage-gap-resolution), [GV04](../requirements/governance-requirements.md#gv04--asset-ownership-and-institutional-responsibility-governance), [GV15](../requirements/governance-requirements.md#gv15--inter-authority-coordination-and-transfer-governance).
- **Required information and inputs** — Incident/location confidence, asset ownership sources, competing responsibility, destination and reason.

**Main successful interaction flow**

1. Review geography and ownership separately.
2. Retain uncertainties.
3. Seek authorized responsibility resolution.
4. Select eligible transfer destination.
5. Request/accept handoff through approved process.
6. Display service-confirmed outcome.

- **Alternative paths** — Unknown owner remains unresolved; overlapping jurisdictions do not establish hierarchy; recipient rejection preserves traceable source context.
- **Error, cancellation and recovery** — Invalid destination or changed scope blocks transfer; failed request is not completed; cancel preserves current accepted responsibility. Common recovery conditions apply.
- **Entity relationships and state changes** — Transfer has pending/accepted outcome distinct from ownership policy changes; history and permitted sender/recipient visibility retained.
- **Expected user feedback** — Unresolved responsibility, pending handoff or accepted transfer clearly shown.
- **Contextual analytics and operational indicators** — Routing exceptions, gaps, overlap and transfer ageing with incomplete data identified.
- **Audit and decision history** — Source/destination, mandate references, reason, approval, prior/resulting responsibility and outcome. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible boundary list and text alternative to geographic review; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Authorized handoff or recorded unresolved exception.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Institutional mandates, authoritative datasets, transfer acceptance and historical visibility pending.

## AJ08 — Geospatial exploration, infrastructure hotspots and road condition intelligence

- **Primary and supporting actors** — Catalogue-eligible operational user; explicitly granted analyst/oversight reviewer.
- **Operational objective** — Interpret authorized geographic patterns and details.
- **Entry points and triggers** — Map, dashboard hotspot, road or asset query.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`geospatial.view`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`incidents.view`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`assets.view`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`analytics.drilldown`](../requirements/permissions-matrix.md#analytics-and-reporting). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A04.01](../requirements/authority-functional-requirements.md#a0401--scoped-authority-infrastructure-map), [A04.02](../requirements/authority-functional-requirements.md#a0402--administrative-and-jurisdiction-boundaries), [A04.03](../requirements/authority-functional-requirements.md#a0403--road-network-and-road-sections), [A04.04](../requirements/authority-functional-requirements.md#a0404--infrastructure-asset-map), [A04.05](../requirements/authority-functional-requirements.md#a0405--geographic-incident-search), [A04.08](../requirements/authority-functional-requirements.md#a0408--marker-clustering-and-geographic-aggregation), [A04.09](../requirements/authority-functional-requirements.md#a0409--infrastructure-hotspot-analysis), [A04.10](../requirements/authority-functional-requirements.md#a0410--incident-density-visualization), [A04.11](../requirements/authority-functional-requirements.md#a0411--road-condition-visualization), [A04.12](../requirements/authority-functional-requirements.md#a0412--historical-geographic-comparisons), [A04.15](../requirements/authority-functional-requirements.md#a0415--geographic-record-drilldown), [A04.16](../requirements/authority-functional-requirements.md#a0416--accessible-map-alternatives-and-recovery).
- **Permission and extension references** — Permissions above; [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV20](../requirements/governance-requirements.md#gv20--institutional-oversight-and-fair-performance-comparisons).
- **Required information and inputs** — Scoped roads/assets, boundaries, category layers, coordinates/confidence, period and condition provenance.

**Main successful interaction flow**

1. Open authorized geography/list.
2. Choose area/layers/filters.
3. Inspect hotspots and condition separately.
4. Compare coverage/time.
5. Drill down only to explicitly authorized detail.

- **Alternative paths** — Unknown location remains uncertain; missing tiles use list/table; density does not establish validated condition.
- **Error, cancellation and recovery** — Failed/stale/partial feeds show freshness and limits; session change removes protected overlays; retry preserves safe filters. Common recovery conditions apply.
- **Entity relationships and state changes** — Exploration changes view only; no automatic incident assignment or ownership.
- **Expected user feedback** — Scope, sources, uncertainty and observed/simulated distinctions.
- **Contextual analytics and operational indicators** — Geographic distribution/hotspots, road/asset condition, recurring defects and coverage; correlation is not causation.
- **Audit and decision history** — Sensitive detail/export requires separate authorization; preserve query scope in authorized reporting. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Non-map lists and tables, keyboard layer controls, touch navigation and low-bandwidth fallback; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Permitted pattern/detail understood with limitations.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real geospatial source, tile, geocoding and scoped data services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Map provider, tile service, geocoding, geospatial sources and metric definitions pending.

## AJ09 — Infrastructure inspection planning and assignment

- **Primary and supporting actors** — R03/R05 scheduler; conditionally granted R04/R07 and eligible inspector.
- **Operational objective** — Plan an inspection for an incident, asset or preventive need.
- **Entry points and triggers** — Incident, scheduled asset assessment, preventive programme, recurring defect or authorized request.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`inspections.schedule`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`incidents.assign`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`work_orders.assign`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A03.09](../requirements/authority-functional-requirements.md#a0309--schedule-an-incident-assessment), [A05.10](../requirements/authority-functional-requirements.md#a0510--schedule-inspections), [A05.12](../requirements/authority-functional-requirements.md#a0512--assign-maintenance-teams), [A06.10](../requirements/authority-functional-requirements.md#a0610--asset-inspection-history).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Inspection purpose, related records, location, proposed schedule and qualified available inspector.

**Main successful interaction flow**

1. Identify inspection trigger and related entities.
2. Review responsibility and coverage.
3. Propose schedule and eligible inspector.
4. Validate assignment authority.
5. Submit only supported authorized scheduling/assignment.
6. Confirm service outcome.

- **Alternative paths** — No citizen report is required for asset/preventive inspection; no available inspector leaves plan unresolved.
- **Error, cancellation and recovery** — Conflicting assignments or missing assignment contract blocks acceptance; reschedule with reason; cancel retains accepted plan. Common recovery conditions apply.
- **Entity relationships and state changes** — Inspection is distinct from incident/work order; schedule does not itself grant repair approval.
- **Expected user feedback** — Planned/accepted schedule versus unresolved assignment.
- **Contextual analytics and operational indicators** — Inspection coverage, due assessments and inspector workload, without invented targets.
- **Audit and decision history** — Purpose, linked entity, schedule/assignment decisions and reason/history. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible calendar alternatives and responsive planning forms; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Inspection scheduled with authorized assignment, or explicit assignment gap.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — No dedicated inspection-assignment permission is established; decide if schedule contract includes assignment. Incident/work-order assignment cannot be repurposed automatically.

## AJ10 — Inspection execution, condition assessment and findings submission

- **Primary and supporting actors** — Assigned R04 inspector; conditionally granted R05 and authorized assessors.
- **Operational objective** — Record safe findings and recommend next action.
- **Entry points and triggers** — Assigned inspection or authorized operational assessment.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`inspections.record`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`assessments.record`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`incident_severity.assess`](../requirements/permissions-matrix.md#authority-workspace-and-incidents). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A05.11](../requirements/authority-functional-requirements.md#a0511--record-inspection-findings), [A03.10](../requirements/authority-functional-requirements.md#a0310--record-an-infrastructure-assessment), [A06.07](../requirements/authority-functional-requirements.md#a0607--asset-condition-assessment), [A06.08](../requirements/authority-functional-requirements.md#a0608--historical-asset-condition-records), [A06.10](../requirements/authority-functional-requirements.md#a0610--asset-inspection-history).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV16](../requirements/governance-requirements.md#gv16--independent-maintenance-completion-verification), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Inspection identity, asset/incident, observed time/location, evidence, findings and recommendation.

**Main successful interaction flow**

1. Confirm assignment and safe access.
2. Collect permitted observations/evidence.
3. Distinguish preliminary from authorized engineering findings.
4. Record condition and recommendation.
5. Submit and await acceptance.

- **Alternative paths** — Unsafe site access records inability/limitations and requests revised plan; incomplete evidence stays unresolved.
- **Error, cancellation and recovery** — Interrupted upload or concurrent record change preserves permitted input; retry after reauthorization; cancel does not fabricate completed inspection. Common recovery conditions apply.
- **Entity relationships and state changes** — Inspection/findings link to assets/incidents and condition history; recommendation does not create approved work or repair verification.
- **Expected user feedback** — Accepted findings, incomplete evidence or unresolved submission.
- **Contextual analytics and operational indicators** — Inspection coverage/findings, condition trends and repeat defects with uncertainty.
- **Audit and decision history** — Assessor, source evidence, observation/assessment distinction, time and decision outcome. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Mobile/tablet field forms, accessible evidence input, offline failure recovery without success claim; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Findings accepted with traceable condition recommendation.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Inspection standards, required evidence, qualified assessors and offline policy pending.

## AJ11 — Corrective maintenance planning and work order creation

- **Primary and supporting actors** — R05 maintenance officer; conditionally granted R07; responsible incident/asset personnel.
- **Operational objective** — Plan work addressing verified defects.
- **Entry points and triggers** — Incident assessment, asset defect or authorized operational request.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`work_orders.create`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`work_orders.edit`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`assets.view`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`cost_estimates.edit`](../requirements/permissions-matrix.md#resources-and-expenditure). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A05.03](../requirements/authority-functional-requirements.md#a0503--create-a-work-order), [A05.04](../requirements/authority-functional-requirements.md#a0504--link-incidents-and-work-orders), [A05.07](../requirements/authority-functional-requirements.md#a0507--corrective-maintenance-planning), [A05.15](../requirements/authority-functional-requirements.md#a0515--work-order-priority-and-dependencies), [A05.18](../requirements/authority-functional-requirements.md#a0518--estimate-maintenance-costs).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [GV16](../requirements/governance-requirements.md#gv16--independent-maintenance-completion-verification), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Defect findings, related incidents/assets, scope, dependencies, estimate and priority.

**Main successful interaction flow**

1. Review findings and responsibility.
2. Select related incidents/assets.
3. Define work scope and dependencies.
4. Estimate costs in GHS with basis.
5. Create proposed work.
6. Confirm accepted work-order reference.

- **Alternative paths** — One work order may address several incidents; an incident may need several work orders; operational defect may have no citizen report.
- **Error, cancellation and recovery** — Invalid linkage or conflict blocks acceptance; preserve draft on service failure; cancel creates no accepted work. Common recovery conditions apply.
- **Entity relationships and state changes** — Work order is separate entity with explicit many-to-many links where appropriate; creation does not change verified incident resolution.
- **Expected user feedback** — Reference, accepted plan and unresolved requirements clearly shown.
- **Contextual analytics and operational indicators** — Corrective backlog, linked defects, estimated cost and dependencies.
- **Audit and decision history** — Creator, rationale, links, estimate provenance and accepted/rejected change history. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible scope/relationship forms and mobile summaries of desktop planning; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Scoped corrective work order accepted.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Link semantics, work-order state vocabulary and approval rules pending Batch 04E.

## AJ12 — Preventive maintenance planning and recurring defect intervention

- **Primary and supporting actors** — R05 planner; conditionally granted R07 with inspection/asset support.
- **Operational objective** — Plan maintenance before failure or repeated deterioration.
- **Entry points and triggers** — Asset schedule, inspection, recurring-defect analysis or preventive programme.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`work_orders.create`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`work_orders.edit`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`assets.view`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`analytics.scenario`](../requirements/permissions-matrix.md#analytics-and-reporting). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A05.06](../requirements/authority-functional-requirements.md#a0506--preventive-maintenance-planning), [A06.08](../requirements/authority-functional-requirements.md#a0608--historical-asset-condition-records), [A06.12](../requirements/authority-functional-requirements.md#a0612--monitor-asset-deterioration), [A08.12](../requirements/authority-functional-requirements.md#a0812--recurring-infrastructure-defect-analysis), [A08.26](../requirements/authority-functional-requirements.md#a0826--predictive-deterioration-analysis), [A08.27](../requirements/authority-functional-requirements.md#a0827--maintenance-demand-and-workload-forecasting), [A08.28](../requirements/authority-functional-requirements.md#a0828--prescriptive-maintenance-and-resource-scenarios).
- **Permission and extension references** — Permissions above; [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV20](../requirements/governance-requirements.md#gv20--institutional-oversight-and-fair-performance-comparisons).
- **Required information and inputs** — Asset history/condition, recurrence, coverage, simulated forecast and intervention rationale.

**Main successful interaction flow**

1. Review history and evidence quality.
2. Identify preventive opportunity.
3. Compare permitted simulated scenarios.
4. Document recommendation and uncertainty.
5. Create eligible preventive plan/work order.

- **Alternative paths** — No citizen report or incident is required; insufficient data yields further inspection rather than asserted forecast.
- **Error, cancellation and recovery** — Unavailable forecast does not block evidence-based planning; conflict or rejected work preserves draft; cancel changes no active schedule. Common recovery conditions apply.
- **Entity relationships and state changes** — Preventive work links to assets and optional incidents; forecast alone creates no operational mandate.
- **Expected user feedback** — Preventive rationale and simulated versus observed inputs separated.
- **Contextual analytics and operational indicators** — Preventive/corrective mix, deterioration, recurrence and simulated demand/resource scenarios.
- **Audit and decision history** — Evidence provenance, scenario assumptions and authorized plan decision. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible charts/tables and responsive scenario summaries; no layout commitment; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Preventive plan accepted or inspection need recorded.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Intervention policy, condition formulas, recurrence semantics and model validation pending.

## AJ13 — Emergency maintenance coordination and urgent intervention

- **Primary and supporting actors** — Authorized R05/R07 planner with responsible R03 and assigned responders.
- **Operational objective** — Coordinate urgent infrastructure maintenance within authority.
- **Entry points and triggers** — Critical hazard, urgent inspection finding or major failure.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`work_orders.create`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`incidents.escalate`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`work_orders.assign`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A05.08](../requirements/authority-functional-requirements.md#a0508--emergency-maintenance-planning), [A03.18](../requirements/authority-functional-requirements.md#a0318--manage-incident-escalations), [A03.11](../requirements/authority-functional-requirements.md#a0311--assess-incident-severity), [A05.12](../requirements/authority-functional-requirements.md#a0512--assign-maintenance-teams), [A05.13](../requirements/authority-functional-requirements.md#a0513--assign-contractors).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV12](../requirements/governance-requirements.md#gv12--severity-and-priority-policy-governance), [GV16](../requirements/governance-requirements.md#gv16--independent-maintenance-completion-verification), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Urgent finding, safety implications, responsible scope, available team/resources and known evidence.

**Main successful interaction flow**

1. Recognize urgency and communicate safety limits.
2. Confirm current authority.
3. Escalate to eligible personnel.
4. Create/assign urgent maintenance within grants.
5. Record service-confirmed coordination.

- **Alternative paths** — Unavailable AI must not alone delay critical handling; scarce resources produce explicit escalation/resource wait.
- **Error, cancellation and recovery** — Unreachable service shows unconfirmed coordination and approved fallback guidance; no invented emergency privilege bypass; preserve actionable input safely. Common recovery conditions apply.
- **Entity relationships and state changes** — Urgent work and escalation remain distinct records; no automatic repair approval or closure.
- **Expected user feedback** — Urgency, responsible contact path and accepted/pending coordination.
- **Contextual analytics and operational indicators** — Critical backlog, availability and urgent-work progress; no invented response deadline.
- **Audit and decision history** — Reason, evidence gaps, actor, approvals and handoff outcome preserved. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Fast readable forms, accessible urgency cues and mobile summaries; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Urgent coordination/work accepted or unresolved escalation visible.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Emergency responsibility/fallback, contact details and policy remain unapproved; Roadwatch is not emergency dispatch.

## AJ14 — Maintenance scheduling, dependencies and resource allocation

- **Primary and supporting actors** — R05 planner; conditionally granted R07 with delegated resource personnel.
- **Operational objective** — Produce a feasible schedule and allocation.
- **Entry points and triggers** — Accepted work plan, dependency change or resource review.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`maintenance_schedules.edit`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`work_orders.edit`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`work_orders.assign`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`resource_allocations.edit`](../requirements/permissions-matrix.md#resources-and-expenditure). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A05.09](../requirements/authority-functional-requirements.md#a0509--maintenance-schedule-and-calendar), [A05.12](../requirements/authority-functional-requirements.md#a0512--assign-maintenance-teams), [A05.13](../requirements/authority-functional-requirements.md#a0513--assign-contractors), [A05.14](../requirements/authority-functional-requirements.md#a0514--allocate-equipment-and-materials), [A05.15](../requirements/authority-functional-requirements.md#a0515--work-order-priority-and-dependencies), [A05.17](../requirements/authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling), [A07.07](../requirements/authority-functional-requirements.md#a0707--equipment-availability-and-allocation), [A07.09](../requirements/authority-functional-requirements.md#a0709--material-allocation-and-consumption).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Work orders, dependencies, teams/contractors, availability, equipment/materials and allocation basis.

**Main successful interaction flow**

1. Review dependencies and current commitments.
2. Choose eligible teams/contractors.
3. Allocate available equipment/materials.
4. Propose schedule.
5. Resolve conflicts.
6. Confirm accepted allocation/schedule.

- **Alternative paths** — Insufficient resources results in explicit unresolved allocation or approved hold/reschedule; alternative eligible team may be chosen.
- **Error, cancellation and recovery** — Concurrent reservation blocks double allocation; retry refreshes capacity; cancel leaves accepted allocation intact. Common recovery conditions apply.
- **Entity relationships and state changes** — Schedules and allocations relate to work orders without silently changing incident state; allocated/estimated cost distinct from actual.
- **Expected user feedback** — Conflicts, shortages and accepted versus proposed schedule.
- **Contextual analytics and operational indicators** — Team workload, capacity, resource utilization and maintenance delays.
- **Audit and decision history** — Previous/new schedule/allocation, dependencies, reason and outcome. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible calendar/table alternatives, keyboard allocation and responsive summaries; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Accepted feasible schedule/allocation or recorded resource exception.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Conflict/stock reconciliation, dependency rules and approval chains pending.

## AJ15 — Assigned work execution, progress updates and operational exceptions

- **Primary and supporting actors** — Assigned R05/R06; explicitly granted R07; planner for holds/rescheduling.
- **Operational objective** — Record progress and handle execution problems.
- **Entry points and triggers** — Assigned work order or progress request.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`work_orders.view`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`work_progress.record`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`work_orders.hold`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`maintenance_schedules.edit`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`material_consumption.record`](../requirements/permissions-matrix.md#resources-and-expenditure). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Contractors receive assigned work and necessary related evidence only; review needs a separate independent grant.
- **Baseline requirement references** — [A05.05](../requirements/authority-functional-requirements.md#a0505--work-order-details-and-history), [A05.16](../requirements/authority-functional-requirements.md#a0516--track-maintenance-progress), [A05.17](../requirements/authority-functional-requirements.md#a0517--record-delays-holds-and-rescheduling), [A05.20](../requirements/authority-functional-requirements.md#a0520--before-and-after-repair-evidence), [A07.09](../requirements/authority-functional-requirements.md#a0709--material-allocation-and-consumption).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC11](../requirements/access-control-requirements.md#ac11--session-expiry-and-access-state-changes), [AC20](../requirements/access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Assigned scope, progress, safe evidence, delays, consumption and constraints.

**Main successful interaction flow**

1. Review assigned work and necessary fields.
2. Perform permitted work.
3. Record progress/evidence.
4. Report delay/resource issue.
5. Authorized planner applies hold/reschedule.
6. Confirm accepted updates.

- **Alternative paths** — Contractor can report exceptions through permitted progress but cannot assume hold/schedule permission; unexpected defect prompts responsible review.
- **Error, cancellation and recovery** — Failed sync or expired access preserves permitted input and pauses retry; conflicting update refreshes accepted state; cancel changes no progress. Common recovery conditions apply.
- **Entity relationships and state changes** — Work progress/consumption history changes; no incident closure; contractor sees only assigned work.
- **Expected user feedback** — Pending versus accepted progress, delays and unresolved issues.
- **Contextual analytics and operational indicators** — Completion progress, delay causes, assigned workload and consumption versus allocation.
- **Audit and decision history** — Actor, evidence, material use, delay reason and state/version history. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Mobile/tablet entry, accessible progress labels and low-bandwidth evidence handling; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Progress/exception recorded or recoverable pending state.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Work-order transitions, exception escalation and contractor field scope pending.

## AJ16 — Repair completion, evidence submission and independent verification

- **Primary and supporting actors** — Assigned R05/R06 submitter; explicitly granted independent R04/R07 reviewer.
- **Operational objective** — Verify repair completion independently.
- **Entry points and triggers** — Work ready for completion review.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`work_completion.submit`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`repair_completion.approve`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`repair_completion.return`](../requirements/permissions-matrix.md#maintenance-work-and-scheduling), [`evidence_redacted.view`](../requirements/permissions-matrix.md#moderation-evidence-and-appeals). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Contractors receive assigned work and necessary related evidence only; review needs a separate independent grant.
- **Baseline requirement references** — [A05.20](../requirements/authority-functional-requirements.md#a0520--before-and-after-repair-evidence), [A05.21](../requirements/authority-functional-requirements.md#a0521--submit-work-completion), [A05.22](../requirements/authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [A12.09](../requirements/authority-functional-requirements.md#a1209--separation-of-duties-review).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV16](../requirements/governance-requirements.md#gv16--independent-maintenance-completion-verification), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Work order, before/after evidence, findings, submitter identity and review decision.

**Main successful interaction flow**

1. Submit completion evidence.
2. Retain pending review.
3. Assign an independently authorized reviewer through approved process.
4. Review evidence/repair.
5. Approve or return with reason.
6. Record service result.

- **Alternative paths** — Incomplete evidence requests follow-up; failed verification requires rework; disputed outcomes remain traceable.
- **Error, cancellation and recovery** — Same person completing work cannot approve even under another role; R06 cannot approve; R04 inspection role alone is insufficient; rejected/stale review preserves prior state. Common recovery conditions apply.
- **Entity relationships and state changes** — Completion submission, independent repair approval and any rework are separate from incident resolution verification/closure.
- **Expected user feedback** — Pending, approved or returned review with safe next step; no automatic closure.
- **Contextual analytics and operational indicators** — Completion/review backlog, returned work and verification delays without invented targets.
- **Audit and decision history** — Submitter/reviewer independence, evidence references, reason, approval and correction history. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible comparison evidence, non-color review states and responsive forms; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Independent authorized review accepted or rework/further evidence required.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Reviewer eligibility/assignment, evidence minima, dispute policy and rework transitions pending.

## AJ17 — Incident resolution, closure, escalation and reassessment

- **Primary and supporting actors** — Explicitly granted R04/R07 verifier; R03/R07 closure officer; eligible escalation personnel.
- **Operational objective** — Decide incident outcome after reviewing all relevant work and defects.
- **Entry points and triggers** — Independent repair result, unresolved defect, feedback or reassessment request.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`incident_resolution.verify`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incidents.close`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incidents.escalate`](../requirements/permissions-matrix.md#authority-workspace-and-incidents), [`incident_status.change`](../requirements/permissions-matrix.md#authority-workspace-and-incidents). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A03.17](../requirements/authority-functional-requirements.md#a0317--manage-incident-status-transitions), [A03.18](../requirements/authority-functional-requirements.md#a0318--manage-incident-escalations), [A03.19](../requirements/authority-functional-requirements.md#a0319--manage-holds-and-resource-waits), [A03.21](../requirements/authority-functional-requirements.md#a0321--manage-temporary-hazard-expiry-and-reconfirmation), [A03.22](../requirements/authority-functional-requirements.md#a0322--view-linked-maintenance-work-orders), [A03.23](../requirements/authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents).
- **Permission and extension references** — Permissions above; [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV16](../requirements/governance-requirements.md#gv16--independent-maintenance-completion-verification), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Incident, linked work orders, outstanding defects, evidence, citizen feedback and current state.

**Main successful interaction flow**

1. Review all related work/defects.
2. Independently verify resolution within grant.
3. If resolved submit eligible closure.
4. If unresolved retain eligible operational state and escalate/reassess.
5. Record accepted decision.

- **Alternative paths** — One completed work order cannot close an incident with unresolved related defects; citizen feedback may trigger reassessment but never automatic reopening; temporary hazards use approved expiry policy only.
- **Error, cancellation and recovery** — Incomplete evidence or conflicting state blocks closure; failed verification preserves history; retry reauthorizes; cancel leaves accepted incident state. Common recovery conditions apply.
- **Entity relationships and state changes** — Closure, reassessment and authorized reopening are distinct from work completion and citizen feedback; permanent defects cannot expire from inactivity.
- **Expected user feedback** — Verified/closed, unresolved or pending review clearly distinguished.
- **Contextual analytics and operational indicators** — Resolution performance, unresolved backlog, escalations and reopened incident trends.
- **Audit and decision history** — Verifier, links/evidence, reason, previous/resulting status and any reopen/override authority. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible timeline, action explanations and responsive related-work list; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Authorized resolution/closure or explicit unresolved reassessment/escalation outcome.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Exact transition permissions, reopening grant/state mapping and citizen communication pending Batch 04E.

## AJ18 — Infrastructure asset registration, condition history and lifecycle management

- **Primary and supporting actors** — Conditionally granted R03/R04/R05 asset editor; delegated responsibility administrators.
- **Operational objective** — Maintain traceable asset identity and condition history.
- **Entry points and triggers** — New asset identification, inspection or lifecycle update.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`assets.view`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`assets.create`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`assets.edit`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`assessments.record`](../requirements/permissions-matrix.md#geospatial-inspections-and-assets), [`jurisdictions.configure`](../requirements/permissions-matrix.md#institutional-and-access-administration). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A06.01](../requirements/authority-functional-requirements.md#a0601--scoped-infrastructure-asset-register), [A06.02](../requirements/authority-functional-requirements.md#a0602--create-and-update-asset-records), [A06.03](../requirements/authority-functional-requirements.md#a0603--asset-identification-and-classification), [A06.04](../requirements/authority-functional-requirements.md#a0604--asset-location-and-road-section), [A06.05](../requirements/authority-functional-requirements.md#a0605--asset-ownership-and-jurisdiction), [A06.06](../requirements/authority-functional-requirements.md#a0606--asset-details-and-supporting-documents), [A06.07](../requirements/authority-functional-requirements.md#a0607--asset-condition-assessment), [A06.08](../requirements/authority-functional-requirements.md#a0608--historical-asset-condition-records), [A06.09](../requirements/authority-functional-requirements.md#a0609--asset-incidents-and-recurring-defects), [A06.10](../requirements/authority-functional-requirements.md#a0610--asset-inspection-history), [A06.11](../requirements/authority-functional-requirements.md#a0611--asset-maintenance-and-repair-history), [A06.12](../requirements/authority-functional-requirements.md#a0612--monitor-asset-deterioration), [A06.13](../requirements/authority-functional-requirements.md#a0613--asset-lifecycle-status).
- **Permission and extension references** — Permissions above; [AC08](../requirements/access-control-requirements.md#ac08--jurisdiction-and-asset-responsibility-scope), [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV04](../requirements/governance-requirements.md#gv04--asset-ownership-and-institutional-responsibility-governance), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Stable asset ID/classification, location/road section, source, ownership uncertainty and history.

**Main successful interaction flow**

1. Search for existing asset.
2. Create eligible record if needed.
3. Link permitted location/records.
4. Add authorized condition/history update.
5. Route ownership changes to delegated governance.
6. Confirm accepted version.

- **Alternative paths** — Suspected duplicate or missing ownership stays unresolved; asset may exist without any citizen report.
- **Error, cancellation and recovery** — Invalid/stale field update leaves original record intact; preserve allowed draft; cancel does not change accepted lifecycle. Common recovery conditions apply.
- **Entity relationships and state changes** — Asset links incidents, inspections and maintenance; historical assessments persist; generic editing cannot expand ownership/access.
- **Expected user feedback** — Identity/version, condition provenance and unresolved ownership visible.
- **Contextual analytics and operational indicators** — Asset condition, deterioration, recurring incidents and maintenance/inspection history.
- **Audit and decision history** — Creator/editor, source, old/new permitted fields, reasons and responsibility approvals. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible asset register, chronological history and map/list alternatives; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Asset or authorized update accepted with history.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real operational decision, record relationship, authorization and audit services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Asset schema/identity matching, ownership sources, editable fields and lifecycle transitions pending.

## AJ19 — Personnel, teams, contractors, equipment, materials and expenditure management

- **Primary and supporting actors** — R05/R07 resource personnel; delegated R08 team administrator; assigned contractor for permitted consumption.
- **Operational objective** — Coordinate available resources and record accountable costs.
- **Entry points and triggers** — Resource register, planning allocation or work expenditure update.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`resources.view`](../requirements/permissions-matrix.md#resources-and-expenditure), [`teams.edit`](../requirements/permissions-matrix.md#resources-and-expenditure), [`resource_allocations.edit`](../requirements/permissions-matrix.md#resources-and-expenditure), [`material_consumption.record`](../requirements/permissions-matrix.md#resources-and-expenditure), [`resource_costs.view`](../requirements/permissions-matrix.md#resources-and-expenditure), [`cost_estimates.edit`](../requirements/permissions-matrix.md#resources-and-expenditure), [`expenditure.record`](../requirements/permissions-matrix.md#resources-and-expenditure), [`resources.export`](../requirements/permissions-matrix.md#resources-and-expenditure). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Related records and fields require their own eligible grants; linked entities do not expand access.
- **Baseline requirement references** — [A07.01](../requirements/authority-functional-requirements.md#a0701--resource-management-overview), [A07.02](../requirements/authority-functional-requirements.md#a0702--personnel-register), [A07.03](../requirements/authority-functional-requirements.md#a0703--manage-maintenance-teams), [A07.04](../requirements/authority-functional-requirements.md#a0704--contractor-register), [A07.05](../requirements/authority-functional-requirements.md#a0705--contractor-assignments-and-performance), [A07.06](../requirements/authority-functional-requirements.md#a0706--equipment-inventory), [A07.07](../requirements/authority-functional-requirements.md#a0707--equipment-availability-and-allocation), [A07.08](../requirements/authority-functional-requirements.md#a0708--material-inventory), [A07.09](../requirements/authority-functional-requirements.md#a0709--material-allocation-and-consumption), [A07.10](../requirements/authority-functional-requirements.md#a0710--resource-capacity-and-availability), [A07.11](../requirements/authority-functional-requirements.md#a0711--team-workload-distribution), [A07.12](../requirements/authority-functional-requirements.md#a0712--resource-utilization-analytics), [A07.13](../requirements/authority-functional-requirements.md#a0713--resource-costs-and-expenditure-analysis), [A07.14](../requirements/authority-functional-requirements.md#a0714--resource-history-and-scoped-reporting), [A05.18](../requirements/authority-functional-requirements.md#a0518--estimate-maintenance-costs), [A05.19](../requirements/authority-functional-requirements.md#a0519--record-actual-maintenance-expenditure).
- **Permission and extension references** — Permissions above; [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV05](../requirements/governance-requirements.md#gv05--delegated-administrative-authority), [GV18](../requirements/governance-requirements.md#gv18--sensitive-action-reasons-and-decision-history).
- **Required information and inputs** — Personnel/team/contractor scope, availability, inventory, allocations/consumption, estimates and actual GHS costs.

**Main successful interaction flow**

1. Review eligible resources and workload.
2. Update team composition within delegation.
3. Allocate equipment/materials.
4. Record accepted consumption.
5. Compare estimates/allocations with actual expenditure.
6. Export only if explicitly authorized.

- **Alternative paths** — Shortage or conflicting assignments require revised authorized allocation; incomplete cost record remains incomplete, not zero; contractor sees assigned necessary fields only.
- **Error, cancellation and recovery** — Concurrent stock/cost change rejects stale update; retry preserves recoverable input; cancel retains prior accepted figures. Common recovery conditions apply.
- **Entity relationships and state changes** — Resources/allocations/consumption/cost entries relate to work; estimates, allocated and actual costs stay distinct.
- **Expected user feedback** — Available versus reserved resources, deficits and cost completeness.
- **Contextual analytics and operational indicators** — Workload, availability, utilization, consumption and GHS expenditure with coverage/basis.
- **Audit and decision history** — Actor, work linkage, quantities/cost provenance, reason, scope and accepted corrections/export history. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible tables and numerical forms, readable GHS formatting and mobile summaries; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Authorized resource/cost update or scoped report accepted.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real inventory, allocation, expenditure and scoped reporting services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Register-edit coverage, stock correction, unit conversion and financial-field policy pending; no payroll/banking/procurement/full accounting/surveillance.

## AJ20 — Operational analytics, infrastructure intelligence and scoped reporting

- **Primary and supporting actors** — Catalogue-eligible operational analyst; R13 or scoped R11/R12 reviewer with explicit detail/export grants.
- **Operational objective** — Interpret operations and produce an authorized report.
- **Entry points and triggers** — Workspace metric, operational review or analysis request.
- **Authentication and permission prerequisites** — Common identity, grant and action conditions apply; [`analytics.view`](../requirements/permissions-matrix.md#analytics-and-reporting), [`analytics.drilldown`](../requirements/permissions-matrix.md#analytics-and-reporting), [`analytics.scenario`](../requirements/permissions-matrix.md#analytics-and-reporting), [`analytics.export`](../requirements/permissions-matrix.md#analytics-and-reporting). Each permission applies only to its named action and catalogue-eligible actor.
- **Organization, jurisdiction, assignment and record scope** — Work only in the active authorized organization and relevant responsibility/assignment scope. Analytical scope does not imply underlying detail or institutional approval powers.
- **Baseline requirement references** — [A08.01](../requirements/authority-functional-requirements.md#a0801--infrastructure-intelligence-centre), [A08.04](../requirements/authority-functional-requirements.md#a0804--metric-definitions-and-data-provenance), [A08.05](../requirements/authority-functional-requirements.md#a0805--citizen-report-volume-analysis), [A08.06](../requirements/authority-functional-requirements.md#a0806--unique-incident-volume-analysis), [A08.08](../requirements/authority-functional-requirements.md#a0808--incident-status-and-backlog-analysis), [A08.09](../requirements/authority-functional-requirements.md#a0809--backlog-ageing-analysis), [A08.13](../requirements/authority-functional-requirements.md#a0813--response-and-acknowledgement-performance), [A08.14](../requirements/authority-functional-requirements.md#a0814--resolution-time-analysis), [A08.15](../requirements/authority-functional-requirements.md#a0815--maintenance-completion-and-overdue-work-analysis), [A08.16](../requirements/authority-functional-requirements.md#a0816--preventive-versus-corrective-maintenance-analysis), [A08.17](../requirements/authority-functional-requirements.md#a0817--inspection-coverage-and-findings-analysis), [A08.18](../requirements/authority-functional-requirements.md#a0818--maintenance-expenditure-and-cost-analysis), [A08.19](../requirements/authority-functional-requirements.md#a0819--resource-capacity-and-utilization-analysis), [A08.20](../requirements/authority-functional-requirements.md#a0820--authority-and-jurisdiction-comparisons), [A08.22](../requirements/authority-functional-requirements.md#a0822--repair-feedback-and-reopening-analysis), [A08.25](../requirements/authority-functional-requirements.md#a0825--diagnostic-investigation-and-drilldown), [A08.26](../requirements/authority-functional-requirements.md#a0826--predictive-deterioration-analysis), [A08.27](../requirements/authority-functional-requirements.md#a0827--maintenance-demand-and-workload-forecasting), [A08.28](../requirements/authority-functional-requirements.md#a0828--prescriptive-maintenance-and-resource-scenarios), [A08.29](../requirements/authority-functional-requirements.md#a0829--analytical-reporting-and-scoped-export), [A08.30](../requirements/authority-functional-requirements.md#a0830--data-quality-and-analytical-limitations).
- **Permission and extension references** — Permissions above; [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV20](../requirements/governance-requirements.md#gv20--institutional-oversight-and-fair-performance-comparisons), [GV25](../requirements/governance-requirements.md#gv25--governance-reporting-compliance-assessment-and-policy-review).
- **Required information and inputs** — Authorized dataset, scope/period, definitions, units, denominators, freshness and uncertainty.

**Main successful interaction flow**

1. Choose permitted scope/period.
2. Inspect descriptive indicators.
3. Diagnose patterns through authorized detail.
4. Explore labeled simulated predictive/prescriptive outputs.
5. Record limitations.
6. Request separately authorized export and recheck retrieval.

- **Alternative paths** — Partial/stale data shows limits; absent values are unknown, not zero; incompatible scope/period prevents unsupported comparison.
- **Error, cancellation and recovery** — Unauthorized drilldown/export denied; failed export retries without stale privilege; context change clears protected results. Common recovery conditions apply.
- **Entity relationships and state changes** — Analytical selection/scenario changes no operational priority, assignment or maintenance decision.
- **Expected user feedback** — Observed/estimated/simulated/predicted distinctions and clear provenance; no forecast accuracy claim.
- **Contextual analytics and operational indicators** — Volumes, backlog/ageing, response/resolution, inspections, maintenance delays/mix, condition/recurrence, resources/costs, reopenings and quality exceptions.
- **Audit and decision history** — Export purpose, scope/field manifest, source/version, requester and result; no restricted payload in logs. Apply the common audit envelope and permitted field scope.
- **Accessibility and responsive considerations** — Accessible charts with tables/text, keyboard filters, responsive summaries and reduced motion; common keyboard, touch and reduced-motion requirements apply.
- **Privacy and security considerations** — Protected records, indicators, evidence, notifications, previews and exports disclose only permitted fields. No secrets or reporter identity is implied by operational access; unredacted evidence requires a distinct purpose-specific grant. Field activity and evidence capture must be safe.
- **Successful completion conditions** — Interpretable scoped analysis/report or clear data/access limitation.
- **Frontend, mock-service and backend integration boundaries** — Frontend controls and mock accepted/failed/conflict outcomes model this journey. Real analytical data, validated model and export services remain integration dependencies; the UI must wait for service acceptance before showing a mutation as complete.
- **Outstanding decisions** — Batch 06 metrics/visualization definitions, model validation, comparison and export policy pending.

## Reconciliation and outstanding decisions

Preserve all seven [Batch 03C items](../requirements/governance-requirements.md#reconciliation-register) and seven [Batch 04A topics](citizen-user-journeys.md#reconciliation-for-later-batches). The existing citizen document's “authority journeys have not begun” statement records its Batch 04A delivery boundary; this later batch establishes the authority draft without editing that preserved document.

| Topic | Affected journeys and baseline | Proposed later reconciliation |
| --- | --- | --- |
| Inspection assignment coverage | AJ09–AJ10; A05.10–A05.12; inspections.schedule, incidents.assign, work_orders.assign | No dedicated inspection-assignment permission is defined. Decide whether inspection scheduling includes a bounded assignment contract or requires a proposed permission. Do not silently use incident/work-order assignment for inspections. |
| Work-order state and rework model | AJ11–AJ17; A05.03–A05.22 | Approve explicit work-order states, return/rework, holds, cancellation, review and concurrency rules in Batch 04E. Candidate workflow concepts here do not redefine incident states. |
| Many-to-many work relationships | AJ11–AJ12, AJ17; A05.04, A03.22–A03.23 | Define partial completion, coverage of each defect, concurrent work and closure criteria. One completed linked job does not prove incident resolution. Reserve data integrity extensions DI01–DI18 for Batch 04E. |
| Reassessment and reopening | AJ17; A03.17, A03.23, AC19, GV16 | Clarify which eligible transition/grant covers reassessment and reopening and how feedback reaches authorized review. Do not infer automatic reopening or final citizen mappings. |
| Resource register editing | AJ19; A07.02–A07.09 | Existing resources.view, teams.edit, allocation and consumption permissions do not establish generic personnel, contractor or inventory CRUD. Confirm required operations and propose narrowly scoped corrections only if approved. |
| Inspector versus repair reviewer | AJ10, AJ16; A05.11, A05.22, AC19 | R04 inspection work does not itself grant independent repair approval. Confirm qualification, assignment and evidence requirements for the conditional review grant. |
| Routing, data and urgent coordination | AJ07–AJ08, AJ13; A03.15, A04, A05.08 | Confirm mandates, ownership sources, datasets, map/tiles/geocoding and emergency coordination/fallback; no fixed Ghanaian hierarchy or confirmed partnership is assumed. |
| Operational measures and estimates | AJ05, AJ08, AJ12, AJ19–AJ20; A08, S25 | Batch 06 must reconcile metrics, uncertainty, forecasts and fair comparison. No weights, engineering formulas, service targets or model accuracy claims are supplied. |

Detailed policy approval remains pending for evidence, inspections, delegated actions, transfers, costs, scheduling, independence, disclosure and historical access. No procurement, contractual, payroll, banking, full accounting or employee-surveillance capability is introduced. Roadwatch does not replace emergency response; contact details require verification before release, and critical hazards must not wait solely for AI availability.

The approved public experience remains informational only. Preserve the root PLAN.md guest-map discrepancy and the [known ESLint compatibility limitation](../implementation/progress.md#eslint-peer-warnings). No requirements, roles, permissions, extensions or citizen journeys are altered here.

## Maintenance and validation record

Maintain AJ01–AJ20 with decision references and affected baseline/permission/extension IDs. Batch 04B is drafted pending detailed product-owner approval and reconciliation. Documentation validation checks exact IDs/titles, all journey fields, references and relative links, plus unchanged baseline, access documents and citizen journeys. No operational, accessibility or backend authorization tests were executed. Moderation and governance journeys, detailed Batch 04E transitions and DI01–DI18 remain future work.
