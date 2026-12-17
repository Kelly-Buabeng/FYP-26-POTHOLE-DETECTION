# Roadwatch Ghana access control requirement extensions

**Status — Proposed detailed formulations, pending product-owner approval and final reconciliation.** Neuvora · Roadwatch Ghana · 15 December 2026.

Source: the supplied Batch 03C brief and the existing planning baseline. Batch 03B at commit `8ac9e1f` provides the accepted drafting foundation of 115 proposed permissions, 15 role allocations and 32 documentation-level validation scenarios; detailed policy approval remains pending. The approved planning source is the Frontend Master Specification & Implementation Blueprint v1.0, dated 14 December 2026, as represented by the supplied briefs and repository documentation; the full blueprint is not locally available.

Read with the [product definition](../../PRODUCT.md), [requirements register](README.md), [functional baseline](functional-requirements.md), [roles and access architecture](roles-and-access-control.md), [permission catalogue and matrix](permissions-matrix.md), [incident lifecycle](../workflows/incident-lifecycle.md), [reporting taxonomy](reporting-taxonomy.md) and [architecture](../architecture/overview.md).

These extensions are **planned behavior**, not implemented capabilities or approved institutional mandates. Keep the **380 baseline atomic requirements** separate from these **45 extensions** (20 AC + 25 GV); do not relabel the baseline as 425 requirements. R01–R15, the 115 permission identifiers/allocations and PV01–PV32 remain unchanged. There is no authorization engine, provider, application code or operational integration in this documentation batch.

Permission links identify relevant existing actions, not a one-to-one mapping or an additional grant. Cross-cutting requirements apply to every relevant protected action, even when the entry lists representative permissions. Condition links use the existing Batch 03B glossary; stricter proposals here are recorded for reconciliation, not silently inserted into that glossary. Missing scope, fields, required approval or other context means default deny. No role, including R15, receives an unconditional bypass.

## Access control extension register

The following **20 extensions, AC01–AC20**, formalize identity, scope, presentation and trusted enforcement requirements. Every entry below has the proposed status stated above.

### AC01 — Centralized authentication and session context

- **Behavior** — Use one consistent service-derived identity, account and session context across the public, citizen and authority experiences, with the active institutional context explicit where applicable.
- **Acceptance criteria** — (1) A fixture changing from signed out to an active citizen session updates permitted destinations consistently without exposing authority content. (2) Pending, invalid or unresolved identity renders no protected record; public informational content remains available. (3) Signing out removes protected views across relevant surfaces without automatically replaying a pending mutation.
- **Baseline references** — [C02.07](citizen-functional-requirements.md#c0207--citizen-session-management), [A01.07](authority-functional-requirements.md#a0107--organization-association-and-selection), [A01.10](authority-functional-requirements.md#a0110--manage-authority-sessions-and-expiry), [S20](shared-functional-requirements.md#s20--authentication-and-session-state-consistency).
- **Permission references** — [`public_information.view`](permissions-matrix.md#public-and-citizen-access), [`citizen_account.manage`](permissions-matrix.md#public-and-citizen-access), [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Frontend context and service responses are simulated during frontend development. Trusted identity/session services establish production identity; no provider or implementation is selected.
- **Outstanding policy dependencies** — Identity provider, session propagation, verification/recovery policy and session lifetimes remain open.
- **Relationship to baseline** — Elaborates existing session consistency; no new permission.

### AC02 — Role assignment and role-template resolution

- **Behavior** — Resolve actual role assignments separately from the 15 role templates, including attached organization, scope, effective state and applicable delegation. A role label alone never grants unrestricted access.
- **Acceptance criteria** — (1) An R03 fixture assigned only in organization A cannot obtain the same grant in B by retaining the role label. (2) An expired or suspended assignment contributes no effective access. (3) A multi-role fixture cannot combine an action grant in A with record scope in B; unresolved grant conflicts remain denied.
- **Baseline references** — [A01.08](authority-functional-requirements.md#a0108--resolve-roles-and-permissions), [A10.11](authority-functional-requirements.md#a1011--manage-authority-roles), [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions).
- **Permission references** — [`roles.configure`](permissions-matrix.md#institutional-and-access-administration), [`access_grants.assign`](permissions-matrix.md#institutional-and-access-administration), [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [DELEG](permissions-matrix.md#reusable-context-conditions), [GRANT](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Typed role-resolution contracts and trusted access services are deferred; the frontend presents returned assignments rather than deciding institutional mandates.
- **Outstanding policy dependencies** — Role-template approval, grant conflict rules and delegation ceilings require detailed approval.
- **Relationship to baseline** — Elaborates role and scope resolution; preserves R01–R15.

### AC03 — Granular permission resolution

- **Behavior** — Resolve effective action permissions from current service-confirmed grants and their attached conditions. Interpret A as conditional on scope, C as requiring an explicit grant/additional authorization and D as default deny.
- **Acceptance criteria** — (1) A fixture with A for incidents.view but no authorized record scope is denied. (2) A fixture with C for incident_priority.override remains denied until an applicable grant and required reason/state exist. (3) An unknown permission or unresolved decision does not enable an action; no R15 wildcard bypass is accepted.
- **Baseline references** — [A01.08](authority-functional-requirements.md#a0108--resolve-roles-and-permissions), [A01.09](authority-functional-requirements.md#a0109--resolve-jurisdiction-and-record-scope), [A10.12](authority-functional-requirements.md#a1012--manage-granular-permissions), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions).
- **Permission references** — [`incidents.view`](permissions-matrix.md#authority-workspace-and-incidents), [`incident_priority.override`](permissions-matrix.md#authority-workspace-and-incidents), [`access_grants.assign`](permissions-matrix.md#institutional-and-access-administration).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [FLOW](permissions-matrix.md#reusable-context-conditions), [GRANT](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Future typed authorization responses must preserve action and context together. This requirement does not define the final evaluation algorithm or implement an engine.
- **Outstanding policy dependencies** — Effective-grant format, denial precedence and approved role allocations remain pending.
- **Relationship to baseline** — Elaborates the 115-permission model; creates no additional permission identifiers.

### AC04 — Permission-aware navigation

- **Behavior** — Show only navigation and dashboard entry points available to the current experience and effective grants. Navigation visibility must not reveal confidential record existence or imply backend authorization.
- **Acceptance criteria** — (1) R01 receives public information entry points, with no map, road-condition exploration or detailed-maintenance navigation. (2) R06 sees only permitted assigned-work destinations, not unrelated administration. (3) A scope change refreshes navigation and removes obsolete counts, labels and previews derived from restricted data.
- **Baseline references** — [C01.12](citizen-functional-requirements.md#c0112--citizen-and-authority-entry-points), [A02.01](authority-functional-requirements.md#a0201--role-specific-executive-overview), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions).
- **Permission references** — [`public_information.view`](permissions-matrix.md#public-and-citizen-access), [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents), [`work_orders.view`](permissions-matrix.md#maintenance-work-and-scheduling).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Navigation is a frontend presentation safeguard; hiding an item cannot secure its route or API. Applicable permissions inherit the destination resource grant.
- **Outstanding policy dependencies** — Final route inventory and approved role-specific navigation await later interface planning.
- **Relationship to baseline** — Elaborates S21; no permission for a purely presentational state.

### AC05 — Protected route access

- **Behavior** — Check the current authorization context before displaying protected destinations reached by navigation, direct links, bookmarks or notifications; services must authorize underlying data requests independently.
- **Acceptance criteria** — (1) An R01 fixture opening an incident URL sees no record or preview and receives a safe sign-in path. (2) An authenticated fixture lacking the record grant sees an access-safe response without confidential existence details. (3) Returning after sign-in displays the destination only if it remains authorized; no protected mutation is replayed.
- **Baseline references** — [C02.12](citizen-functional-requirements.md#c0212--return-to-the-intended-action), [C05.16](citizen-functional-requirements.md#c0516--share-an-authenticated-incident-link), [A01.12](authority-functional-requirements.md#a0112--access-denial-and-destination-recovery), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions).
- **Permission references** — [`citizen_infrastructure.view`](permissions-matrix.md#public-and-citizen-access), [`incidents.view`](permissions-matrix.md#authority-workspace-and-incidents), [`work_orders.view`](permissions-matrix.md#maintenance-work-and-scheduling).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [OWN](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Frontend route guards remain simulated. Backend authorization covers direct API requests and preloaded/server-returned data as well as rendered routes.
- **Outstanding policy dependencies** — Route contracts and safe denial/record-existence disclosure rules require reconciliation.
- **Relationship to baseline** — Elaborates protected access and destination recovery.

### AC06 — Permission-aware components and operational actions

- **Behavior** — Render fields and operational controls using the current action grant, record state and purpose. Revalidate sensitive actions at submission and retain the service-confirmed state on denial or conflict.
- **Acceptance criteria** — (1) A user with incidents.view but no incidents.assign grant cannot perform assignment through an exposed control or a simulated direct request. (2) A review action with an invalid workflow state remains unavailable even when the role is eligible. (3) A rejected or stale approval changes no accepted record and gives a safe recovery path without leaking restricted fields.
- **Baseline references** — [A03.17](authority-functional-requirements.md#a0317--manage-incident-status-transitions), [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [S12](shared-functional-requirements.md#s12--consistent-confirmations-and-destructive-action-safeguards), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions), [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery).
- **Permission references** — [`incidents.view`](permissions-matrix.md#authority-workspace-and-incidents), [`incidents.assign`](permissions-matrix.md#authority-workspace-and-incidents), [`repair_completion.approve`](permissions-matrix.md#maintenance-work-and-scheduling).
- **Contextual conditions** — [RESP](permissions-matrix.md#reusable-context-conditions), [FLOW](permissions-matrix.md#reusable-context-conditions), [INDEP](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions), [LOG](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Components consume action/field decisions from replaceable services; production enforcement and concurrent-update checks reside in trusted services.
- **Outstanding policy dependencies** — Action eligibility, permitted workflow transitions and disclosure-safe messages remain pending.
- **Relationship to baseline** — Elaborates action-aware presentation and service integrity.

### AC07 — Organization membership and active organization scope

- **Behavior** — Require active organization membership or an expressly approved cross-organization mandate for authority access. Make the selected context visible and bind requests and grants to it.
- **Acceptance criteria** — (1) The organization selector offers only service-confirmed eligible contexts. (2) An officer assigned in A cannot query B by changing a client-supplied identifier. (3) Removed membership invalidates that context and offers only remaining authorized destinations; national coverage alone adds no membership.
- **Baseline references** — [A01.07](authority-functional-requirements.md#a0107--organization-association-and-selection), [A01.09](authority-functional-requirements.md#a0109--resolve-jurisdiction-and-record-scope), [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions).
- **Permission references** — [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents), [`incidents.view`](permissions-matrix.md#authority-workspace-and-incidents), [`oversight.view`](permissions-matrix.md#governance-audit-and-privacy).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Backend services must scope records and aggregates independently of client context parameters. Organization selection is simulated until integration.
- **Outstanding policy dependencies** — Membership sources, cross-organization mandates and organization relationships need institutional approval.
- **Relationship to baseline** — Elaborates active organization scope and mandate boundaries.

### AC08 — Jurisdiction and asset-responsibility scope

- **Behavior** — Apply authorized geographic scope together with institutional/asset responsibility and relevant record assignment. Preserve overlapping or contested responsibility as unresolved rather than treating geography as ownership.
- **Acceptance criteria** — (1) An in-boundary record without required responsibility is denied for an operational change. (2) A fixture with overlapping jurisdictions retains both associations and allows only expressly authorized review. (3) An oversight drilldown requires an explicit detail mandate; absent or ambiguous responsibility rules cannot be inferred from regional/national rank.
- **Baseline references** — [A01.09](authority-functional-requirements.md#a0109--resolve-jurisdiction-and-record-scope), [A06.05](authority-functional-requirements.md#a0605--asset-ownership-and-jurisdiction), [A10.05](authority-functional-requirements.md#a1005--manage-jurisdiction-boundaries), [A10.06](authority-functional-requirements.md#a1006--review-jurisdiction-overlaps-and-gaps), [A10.07](authority-functional-requirements.md#a1007--configure-road-and-asset-ownership).
- **Permission references** — [`incidents.assign`](permissions-matrix.md#authority-workspace-and-incidents), [`assets.view`](permissions-matrix.md#geospatial-inspections-and-assets), [`jurisdictions.configure`](permissions-matrix.md#institutional-and-access-administration), [`analytics.drilldown`](permissions-matrix.md#analytics-and-reporting).
- **Contextual conditions** — [ORG](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [ASSIGN](permissions-matrix.md#reusable-context-conditions), [DELEG](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Boundary geometry, asset ownership and mandate resolution depend on trusted institutional services. The frontend does not resolve contested mandates.
- **Outstanding policy dependencies** — Overlap precedence, ownership sources and interpretation of RESP for non-owning oversight reviewers remain open.
- **Relationship to baseline** — Elaborates scope intersections; see governance reconciliation GR07.

### AC09 — Record ownership, assignment and field-level access

- **Behavior** — Apply personal ownership, assigned-record restrictions and field-level disclosure independently. Access to a linked incident, report, work order or audit event does not automatically authorize every related entity or field.
- **Acceptance criteria** — (1) A citizen sees eligible own report fields but cannot retrieve another reporter's private data. (2) A contractor with a work-order grant sees only necessary assigned-work fields and permitted related evidence. (3) A redacted-evidence grant cannot retrieve originals or identity fields; responses, previews and local storage exclude prohibited payloads.
- **Baseline references** — [C04.14](citizen-functional-requirements.md#c0414--protect-report-evidence-and-identity), [C06.04](citizen-functional-requirements.md#c0604--view-report-details), [A03.06](authority-functional-requirements.md#a0306--privacy-safe-evidence-review), [A09.16](authority-functional-requirements.md#a0916--review-evidence-privacy-and-anonymization), [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation).
- **Permission references** — [`citizen_reports.view`](permissions-matrix.md#public-and-citizen-access), [`work_orders.view`](permissions-matrix.md#maintenance-work-and-scheduling), [`evidence_redacted.view`](permissions-matrix.md#moderation-evidence-and-appeals), [`evidence_unredacted.view`](permissions-matrix.md#moderation-evidence-and-appeals), [`reporter_identity.view`](permissions-matrix.md#moderation-evidence-and-appeals).
- **Contextual conditions** — [OWN](permissions-matrix.md#reusable-context-conditions), [ASSIGN](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [SENS](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Trusted services must enforce relationships and field allowlists, including evidence derivatives. Frontend masking cannot make an overbroad payload safe.
- **Outstanding policy dependencies** — Citizen-visible locations, necessary contractor fields, unredacted access and privacy-case field scope need approval.
- **Relationship to baseline** — Elaborates record and field restrictions; privacy-case ambiguity is tracked in GR04.

### AC10 — Access-denied and authorized destination recovery

- **Behavior** — Provide understandable, accessible denial and recovery states that disclose only approved information and offer a currently authorized next step.
- **Acceptance criteria** — (1) A denied incident destination provides a safe return or sign-in option without revealing restricted title, location or internal reason. (2) Recovery after authentication rechecks the destination and relevant grants. (3) Keyboard and assistive-technology users can identify the denial and activate the allowed next step in future interaction tests.
- **Baseline references** — [A01.12](authority-functional-requirements.md#a0112--access-denial-and-destination-recovery), [C02.12](citizen-functional-requirements.md#c0212--return-to-the-intended-action), [S03](shared-functional-requirements.md#s03--semantic-accessibility-and-wcag-22-aa-target), [S04](shared-functional-requirements.md#s04--keyboard-navigation-and-focus-management), [S09](shared-functional-requirements.md#s09--error-handling-recovery-and-retry), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions).
- **Permission references** — [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents), [`citizen_infrastructure.view`](permissions-matrix.md#public-and-citizen-access), [`incidents.view`](permissions-matrix.md#authority-workspace-and-incidents).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — UI recovery is planned frontend behavior. Detailed denial codes and safe messaging depend on backend contracts; future accessibility checks are required.
- **Outstanding policy dependencies** — Public versus confidential denial reasons and support/escalation routes remain to be approved.
- **Relationship to baseline** — Elaborates access recovery without creating a denial-state permission.

### AC11 — Session expiry and access-state changes

- **Behavior** — Invalidate affected access on expiry, account suspension or changed access state. Clear protected views and invalidate or isolate caches, pending responses and operations associated with the obsolete context.
- **Acceptance criteria** — (1) Session expiry removes protected content and prevents a late response from repopulating it. (2) A suspended account cannot continue through an open tab, cached grant or queued action. (3) Recoverable input is retained only where storage and ownership policy allow; after renewed access, retry requires reauthorization and does not automatically repeat a mutation.
- **Baseline references** — [A01.10](authority-functional-requirements.md#a0110--manage-authority-sessions-and-expiry), [A01.11](authority-functional-requirements.md#a0111--handle-restricted-authority-accounts), [S13](shared-functional-requirements.md#s13--offline-drafts-and-local-persistence), [S14](shared-functional-requirements.md#s14--offline-submission-queues-and-synchronization-states), [S20](shared-functional-requirements.md#s20--authentication-and-session-state-consistency), [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery).
- **Permission references** — [`authority_accounts.suspend`](permissions-matrix.md#institutional-and-access-administration), [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents), [`citizen_reports.create`](permissions-matrix.md#public-and-citizen-access).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [OWN](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Identity invalidation, request enforcement and reliable cross-session change signaling need trusted services. Frontend cancellation alone cannot undo an already accepted service action.
- **Outstanding policy dependencies** — Detection/propagation contract, permitted draft persistence and handling of already accepted operations require reconciliation.
- **Relationship to baseline** — Elaborates access invalidation and pending-operation safety.

### AC12 — Safe organization and role-context switching

- **Behavior** — Revalidate a selected organization or permitted role context before showing its data. Keep grants, drafts, queries, notifications and pending operations attached to their original authorized context.
- **Acceptance criteria** — (1) Switching A to B removes or isolates A's protected results and ignores late A responses in B's views. (2) A pending assignment from A is not replayed in B; any retry must explicitly return to and reauthorize A. (3) A production user can select only service-granted contexts; a client role label cannot create new privileges.
- **Baseline references** — [A01.07](authority-functional-requirements.md#a0107--organization-association-and-selection), [A01.08](authority-functional-requirements.md#a0108--resolve-roles-and-permissions), [S20](shared-functional-requirements.md#s20--authentication-and-session-state-consistency), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions), [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery).
- **Permission references** — [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents), [`incidents.assign`](permissions-matrix.md#authority-workspace-and-incidents), [`access_grants.assign`](permissions-matrix.md#institutional-and-access-administration).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Backend requests must bind actor, grant and context consistently. No new production role-switching feature or final grant-combination algorithm is introduced.
- **Outstanding policy dependencies** — Permitted context-selection UX, conflict behavior and draft isolation rules remain open.
- **Relationship to baseline** — Elaborates context switching; development identity switching is addressed by AC13.

### AC13 — Reproducible mock identities and access scenarios

- **Behavior** — Use synthetic, reproducible mock identities, grants, organizations and record relationships to exercise allow, conditional and deny behavior across the 15 roles and 115 permissions.
- **Acceptance criteria** — (1) Resetting a named fixture restores the same identity, scopes, records and expected decisions. (2) Fixtures model missing grants, cross-organization denial, expiry, revocation, field restrictions and independence failures. (3) Development-only identity or role-switching controls and their enabling paths are absent from production-facing builds; fixtures include no real reporter data or credentials.
- **Baseline references** — [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions), [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation), [S27](shared-functional-requirements.md#s27--realistic-reproducible-and-replaceable-mock-services), [S29](shared-functional-requirements.md#s29--automated-testing-and-regression-prevention), [S30](shared-functional-requirements.md#s30--integration-readiness-and-environment-configuration).
- **Permission references** — [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents), [`repair_completion.approve`](permissions-matrix.md#maintenance-work-and-scheduling), [`exceptional_access.use`](permissions-matrix.md#governance-audit-and-privacy).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions), [INDEP](permissions-matrix.md#reusable-context-conditions), [EXCEPTION](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Mock identities and audit history do not provide real authentication, authorization or institutional services. Build separation and fixture checks belong to future implementation.
- **Outstanding policy dependencies** — Approved fixture catalogue, build-environment boundaries and production verification approach remain pending.
- **Relationship to baseline** — Elaborates realistic mocks and the existing development-switcher restriction.

### AC14 — Authority MFA and verification prerequisites

- **Behavior** — Keep protected authority access unavailable until the service confirms required identity verification, active organization association and MFA prerequisites.
- **Acceptance criteria** — (1) A valid invitation with incomplete verification or MFA exposes only permitted onboarding/recovery steps. (2) An active-session fixture without required MFA cannot open authority data or execute a protected action. (3) A failed/revoked prerequisite leaves access unavailable and does not expose confidential verification details.
- **Baseline references** — [A01.04](authority-functional-requirements.md#a0104--email-and-identity-verification), [A01.05](authority-functional-requirements.md#a0105--required-multi-factor-authentication), [A01.11](authority-functional-requirements.md#a0111--handle-restricted-authority-accounts), [S20](shared-functional-requirements.md#s20--authentication-and-session-state-consistency).
- **Permission references** — [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents), [`authority_invitations.create`](permissions-matrix.md#institutional-and-access-administration).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — MFA, identity checks and recovery are simulated until a trusted provider and backend contracts are approved. Optional citizen MFA is not changed.
- **Outstanding policy dependencies** — Verification evidence, MFA methods, recovery and any step-up requirements need policy approval.
- **Relationship to baseline** — Elaborates approved authority onboarding prerequisites.

### AC15 — Invitation-based authority onboarding

- **Behavior** — Allow onboarding only through an eligible invitation issued within delegated authority, with verified identity and institutional association. The invitee cannot self-assign role or scope.
- **Acceptance criteria** — (1) An expired, revoked or unauthorized invitation does not activate authority access. (2) Accepting an eligible invitation preserves its approved organization and permitted assignment; client edits cannot broaden them. (3) Issuance/revocation preserves actor, target, scope, reason where required and outcome; an inviter cannot exceed delegation or evade independent privilege review.
- **Baseline references** — [A01.02](authority-functional-requirements.md#a0102--invitation-only-onboarding), [A01.03](authority-functional-requirements.md#a0103--accept-an-authority-invitation), [A01.04](authority-functional-requirements.md#a0104--email-and-identity-verification), [A10.09](authority-functional-requirements.md#a1009--manage-officer-invitations-and-onboarding).
- **Permission references** — [`authority_invitations.create`](permissions-matrix.md#institutional-and-access-administration), [`access_grants.assign`](permissions-matrix.md#institutional-and-access-administration), [`authority_workspace.view`](permissions-matrix.md#authority-workspace-and-incidents).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [DELEG](permissions-matrix.md#reusable-context-conditions), [GRANT](permissions-matrix.md#reusable-context-conditions), [FLOW](permissions-matrix.md#reusable-context-conditions), [LOG](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Invitation validation, expiry, identity binding and accepted membership require backend enforcement. The catalogue's invitation permission does not bypass any onboarding prerequisite.
- **Outstanding policy dependencies** — Invitation validity, renewal, approval and identity binding rules remain unresolved.
- **Relationship to baseline** — Elaborates invitation-only onboarding and delegated invitation administration.

### AC16 — Positive and negative access validation

- **Behavior** — Specify future tests against the preserved 32 Batch 03B scenarios and these extensions, including allowed actions and denial through direct destinations, mock requests and derived-data surfaces.
- **Acceptance criteria** — (1) Coverage includes every R01–R15 template and representative A, C and D decisions with context-dependent denial. (2) The same fixture checks an allowed independent repair review and denied self-approval, plus organization switching, revoked access and restricted exports. (3) Future test reports distinguish documented cases, executed mock/UI checks and real backend enforcement checks; no unexecuted case is reported as passed.
- **Baseline references** — [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions), [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation), [S27](shared-functional-requirements.md#s27--realistic-reproducible-and-replaceable-mock-services), [S29](shared-functional-requirements.md#s29--automated-testing-and-regression-prevention).
- **Permission references** — [`public_information.view`](permissions-matrix.md#public-and-citizen-access), [`repair_completion.approve`](permissions-matrix.md#maintenance-work-and-scheduling), [`analytics.export`](permissions-matrix.md#analytics-and-reporting), [`exceptional_access.use`](permissions-matrix.md#governance-audit-and-privacy).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [INDEP](permissions-matrix.md#reusable-context-conditions), [EXP](permissions-matrix.md#reusable-context-conditions), [EXCEPTION](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — This batch defines acceptance expectations only. Unit/integration, browser, accessibility and end-to-end checks follow the approved tools when implementation begins.
- **Outstanding policy dependencies** — Approved test fixtures and backend security-test coverage remain pending; the existing PV01–PV32 definitions are preserved.
- **Relationship to baseline** — Elaborates regression expectations; does not replace or renumber the 32 scenarios.

### AC17 — Sensitive access and authorization decision auditability

- **Behavior** — Make sensitive access decisions and attempted protected changes traceable through approved audit contracts, without exposing audit detail to an unauthorized actor.
- **Acceptance criteria** — (1) An allowed sensitive evidence request and a denied privilege expansion can be correlated with actor, context, action, target, time, authorization/approval reference and outcome under the approved audit policy. (2) A missing reason or required approval prevents the sensitive action from appearing accepted. (3) The UI shows only authorized history; audit payloads exclude secrets and unnecessary personal information.
- **Baseline references** — [A12.04](authority-functional-requirements.md#a1204--scoped-audit-log-exploration), [A12.05](authority-functional-requirements.md#a1205--sensitive-action-and-decision-history), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review), [S28](shared-functional-requirements.md#s28--application-error-reporting-and-observability-interfaces).
- **Permission references** — [`evidence_unredacted.view`](permissions-matrix.md#moderation-evidence-and-appeals), [`access_grants.assign`](permissions-matrix.md#institutional-and-access-administration), [`audit.view`](permissions-matrix.md#governance-audit-and-privacy).
- **Contextual conditions** — [SENS](permissions-matrix.md#reusable-context-conditions), [DELEG](permissions-matrix.md#reusable-context-conditions), [GRANT](permissions-matrix.md#reusable-context-conditions), [LOG](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Frontend simulated history cannot establish audit completeness or tamper resistance. Trusted decision/audit services must supply reliable references and enforce failure behavior.
- **Outstanding policy dependencies** — Event coverage, handling of unavailable audit services, privacy, retention and decision/correlation formats need approval.
- **Relationship to baseline** — Elaborates auditability and adds explicit approval/correlation references; see GV18–GV19 and GR03.

### AC18 — Permission-scoped analytics, search and exports

- **Behavior** — Apply current record/field scope to analytical datasets, counts, search suggestions, maps, notifications, previews and exports. Aggregate access does not imply source-record drilldown.
- **Acceptance criteria** — (1) An R13 fixture with analytics.view but no explicit drilldown/export grant cannot retrieve either. (2) Filtered results and counts do not include unauthorized records; combined filters cannot expose restricted detail. (3) Export generation and retrieval each validate scope and purpose; revoked access prevents retrieval, and R01 receives only approved aggregate versions.
- **Baseline references** — [A03.25](authority-functional-requirements.md#a0325--scoped-incident-export), [A08.25](authority-functional-requirements.md#a0825--diagnostic-investigation-and-drilldown), [A08.29](authority-functional-requirements.md#a0829--analytical-reporting-and-scoped-export), [A12.12](authority-functional-requirements.md#a1212--approve-aggregate-statistics-for-publication), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions), [S22](shared-functional-requirements.md#s22--privacy-safe-data-and-evidence-presentation), [S25](shared-functional-requirements.md#s25--consistent-analytical-definitions-provenance-and-freshness).
- **Permission references** — [`analytics.view`](permissions-matrix.md#analytics-and-reporting), [`analytics.drilldown`](permissions-matrix.md#analytics-and-reporting), [`analytics.export`](permissions-matrix.md#analytics-and-reporting), [`public_information.view`](permissions-matrix.md#public-and-citizen-access).
- **Contextual conditions** — [ORG](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [SENS](permissions-matrix.md#reusable-context-conditions), [EXP](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions), [PUB](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Backend query, aggregation and export contracts must apply authorization and disclosure rules. Frontend filtering is insufficient.
- **Outstanding policy dependencies** — Disclosure controls, permitted fields, export purpose/approval and metric definitions remain open; no suppression threshold is invented.
- **Relationship to baseline** — Elaborates derived-data restrictions; publication review is specified by GV23.

### AC19 — Separation-of-duties enforcement requirements

- **Behavior** — Require independent actors where policy demands separation of duties, preserving the hard prohibition on self-approval of repair completion and unilateral privilege expansion across all roles.
- **Acceptance criteria** — (1) A repair completer holding R07 or another review role cannot approve the same repair. (2) An R08/R15 fixture cannot broaden its own privileges through role, invitation or scope edits without the approved independent process. (3) An appeal by the original decision-maker stays pending absent a permitted recorded exception; R15 cannot bypass independent exceptional-access approval.
- **Baseline references** — [A05.22](authority-functional-requirements.md#a0522--independent-repair-verification-and-approval), [A09.19](authority-functional-requirements.md#a0919--appeals-and-independent-review), [A10.10](authority-functional-requirements.md#a1010--manage-user-accounts-and-access), [A12.09](authority-functional-requirements.md#a1209--separation-of-duties-review).
- **Permission references** — [`repair_completion.approve`](permissions-matrix.md#maintenance-work-and-scheduling), [`appeals.decide`](permissions-matrix.md#moderation-evidence-and-appeals), [`access_grants.assign`](permissions-matrix.md#institutional-and-access-administration), [`exceptional_access.approve`](permissions-matrix.md#governance-audit-and-privacy).
- **Contextual conditions** — [INDEP](permissions-matrix.md#reusable-context-conditions), [APPEAL](permissions-matrix.md#reusable-context-conditions), [GRANT](permissions-matrix.md#reusable-context-conditions), [DELEG](permissions-matrix.md#reusable-context-conditions), [EXCEPTION](permissions-matrix.md#reusable-context-conditions), [LOG](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Trusted services enforce actor independence and grant history; separate UI accounts or role labels are not proof of independent people. No final approval chain is selected.
- **Outstanding policy dependencies** — Eligible reviewers, conflict rules and permitted appeal exceptions require approval. Repair self-approval remains prohibited.
- **Relationship to baseline** — Elaborates separation of duties; GV06 proposes explicit independent review for sensitive access changes.

### AC20 — Permission revocation and trusted backend authorization contracts

- **Behavior** — Require trusted services to authorize every protected request using current identity, scope, fields, action conditions and revocation state. The frontend must reflect service decisions and fail closed for unresolved protected access.
- **Acceptance criteria** — (1) A request made directly to a service fixture is denied after revocation even when its UI still holds a stale grant. (2) A response from a withdrawn context cannot restore protected content; pending mutations are reauthorized before retry. (3) A conflict or rejection leaves the accepted service state intact and exposes only safe recovery information; no production-facing development bypass exists.
- **Baseline references** — [A01.11](authority-functional-requirements.md#a0111--handle-restricted-authority-accounts), [A10.12](authority-functional-requirements.md#a1012--manage-granular-permissions), [A10.13](authority-functional-requirements.md#a1013--assign-organization-jurisdiction-and-record-scope), [S20](shared-functional-requirements.md#s20--authentication-and-session-state-consistency), [S21](shared-functional-requirements.md#s21--permission-aware-navigation-routes-components-and-actions), [S24](shared-functional-requirements.md#s24--concurrent-updates-duplicate-submissions-and-conflict-recovery), [S26](shared-functional-requirements.md#s26--typed-service-interfaces-and-api-contracts), [S30](shared-functional-requirements.md#s30--integration-readiness-and-environment-configuration).
- **Permission references** — [`access_grants.assign`](permissions-matrix.md#institutional-and-access-administration), [`authority_accounts.suspend`](permissions-matrix.md#institutional-and-access-administration), [`incidents.assign`](permissions-matrix.md#authority-workspace-and-incidents).
- **Contextual conditions** — [AUTH](permissions-matrix.md#reusable-context-conditions), [ORG](permissions-matrix.md#reusable-context-conditions), [RESP](permissions-matrix.md#reusable-context-conditions), [REVOCATION](permissions-matrix.md#reusable-context-conditions), [FIELDS](permissions-matrix.md#reusable-context-conditions), [FLOW](permissions-matrix.md#reusable-context-conditions).
- **Implementation/integration boundary** — Frontend checks remain simulated presentation safeguards. Production identity, backend enforcement, concurrency/idempotency, revocation signaling and scoped response contracts are integration dependencies.
- **Outstanding policy dependencies** — Contract versioning, change propagation, offline handling and audit-on-denial policy require backend/product reconciliation.
- **Relationship to baseline** — Elaborates trusted enforcement and revocation; no engine or provider is implemented.

## Access change handling and integration boundary

An access change affects more than navigation. On expiry, suspension, revocation or context change, remove affected protected views and invalidate or isolate cached records, map layers, counts, previews, exports, notifications and in-flight responses. Pending operations keep their original actor/context and must not migrate to another organization. Reauthorize retries. A client cancellation cannot reverse an action already accepted by a service; retrieve only the authorized service-confirmed outcome and handle conflicts without claiming success prematurely.

Locally queued reports remain distinguishable from accepted submissions. Preserve eligible draft input only within approved ownership, privacy and storage limits. Missing connectivity or stale grants cannot authorize a protected service action. Detailed offline persistence and revocation propagation contracts remain pending.

Frontend access checks and mocked authorization responses are presentation safeguards. Trusted backend services must enforce production record, field, action, aggregate and export authorization, independent of UI visibility or client parameters. Development-only identity/role switching must be absent from production-facing builds. No real security assurance follows from a successful mock scenario.

## Reconciliation and future verification

The [governance reconciliation register](governance-requirements.md#reconciliation-register) cross-references overlaps, additional obligations and permission/condition gaps. In particular, AC08–AC09 depend on responsibility and privacy-case field clarification; AC17 adds explicit approval/correlation references; AC19 relies on the proposed sensitive-access independence policy. [Governance requirements](governance-requirements.md) record the corresponding 25 extensions and proposed sensitive-action responsibilities.

Preserve the existing [32 access scenarios](permissions-matrix.md#permission-validation-scenarios). The acceptance criteria here extend future test coverage; they are not executed application tests and do not replace PV01–PV32. Documentation validation checks 20 unique sequential AC IDs, required entry fields, reference/anchor resolution, and unchanged baseline/role/permission/scenario documents. Future mock, UI and backend tests must report their actual evidence separately.

Detailed role/permission approval, identity/MFA/session policy, institutional mandates, disclosure, delegation, independent review and backend contracts remain pending. The guest-map alignment issue and known ESLint compatibility limitation remain in [implementation progress](../implementation/progress.md). Batch 03 drafting is complete with this batch, pending detailed approval and final reconciliation; Batch 04 has not begun.
