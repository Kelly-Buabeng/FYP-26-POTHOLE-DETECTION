# Shared functional requirements

**Batch 02D status** — Drafted, pending detailed product-owner approval and final reconciliation. These 30 proposed formulations expand the approved [shared scope and ID allocation](functional-requirements.md#shared-requirements) in the Blueprint v1.0 baseline and the Batch 02D brief.

The shared requirements apply where relevant to the public website, authenticated citizen application and authenticated authority application. The [product access rules](../../PRODUCT.md#experiences-and-access), [reporting taxonomy](reporting-taxonomy.md), [incident lifecycle](../workflows/incident-lifecycle.md) and [approved architecture](../architecture/overview.md#approved-direction) govern these proposals. The [citizen](citizen-functional-requirements.md) and [authority](authority-functional-requirements.md) drafts provide experience-specific behaviors. The [guest-map alignment issue](README.md#open-product-alignment) remains open.

All requirements describe planned behavior. Local interface capabilities, clearly labelled simulated service outcomes and real backend enforcement require different verification evidence. Frontend-only checks do not establish accessibility conformance, legal compliance or production security.

## Shared requirements

### S01 — Responsive application layouts

- **Behavior** — Adapt the public website, citizen application and authority application to their available viewport and input methods.
- **Acceptance** — Representative public, citizen and authority routes keep primary actions reachable at narrow and wide viewport sizes and when text is enlarged. Page-level overflow does not hide content. Wide data views offer contained scrolling or a usable alternative.
- **Boundary** — Responsive layout is frontend behavior. Representative viewport and device coverage will be defined during implementation.

### S02 — Consistent design system and reusable interface components

- **Behavior** — Use shared Neuvora-aligned components and tokens for recurring actions, controls and feedback while supporting different workflow layouts.
- **Acceptance** — A shared control used in two experiences provides the same meaning, state and keyboard behavior. Audience-specific arrangements preserve their own task sequence and content hierarchy.
- **Boundary** — Use the approved component architecture. The visual system and component variants require design and implementation review.

### S03 — Semantic accessibility and WCAG 2.2 AA target

- **Behavior** — Use semantic structure, accessible names and understandable feedback across shared components and journeys, targeting WCAG 2.2 AA.
- **Acceptance** — A representative page exposes meaningful headings, landmarks and control names. A form error and status update can be identified by assistive technology. Combine automated results with manual evaluation before recording any conformance finding.
- **Boundary** — WCAG 2.2 AA is a target. Conformance depends on appropriate evaluation of the implemented product.

### S04 — Keyboard navigation and focus management

- **Behavior** — Support keyboard operation, predictable focus order and visible focus throughout supported journeys.
- **Acceptance** — A keyboard user can reach and operate the main controls and complete a representative task. Opening a modal moves focus into it, and closing it restores focus to a useful control. Navigation and errors leave focus at an understandable position.
- **Boundary** — Focus handling and keyboard interaction are frontend behavior and need browser and assistive technology checks.

### S05 — Accessible charts, tables, maps and alternative data representations

- **Behavior** — Provide accessible ways to interpret and act on authorized data shown in charts, tables and maps.
- **Acceptance** — A keyboard or screen-reader user can retrieve relevant values, filters, units and record links without depending on a chart or map alone. The accessible alternative and visualization match for a known scoped fixture.
- **Boundary** — Presentation and interaction are frontend behavior. The shared data contracts enforce scope, and detailed visualization standards are subject to Batch 06.

### S06 — Appearance, text size and reduced-motion preferences

- **Behavior** — Apply supported appearance, text sizing and reduced-motion preferences consistently across the frontend.
- **Acceptance** — Changing a supported preference updates the relevant views and keeps key actions usable. System theme follows system changes when selected. A user or system reduced-motion preference suppresses nonessential movement while preserving clear state feedback.
- **Boundary** — Browser preferences and supported local settings can work without a service. Account synchronization and exact preference options remain open.

### S07 — Loading and progressive loading states

- **Behavior** — Communicate pending work and progressively render usable content as its dependencies become available.
- **Acceptance** — A delayed fixture communicates loading accessibly, and ready portions of the view remain usable. Actions that depend on pending data stay unavailable until ready. Pending submission is distinguishable from success.
- **Boundary** — Loading presentation is frontend behavior. Real timings and partial availability come from services.

### S08 — Empty and no-results states

- **Behavior** — Distinguish genuinely empty collections from filtered searches with no results and offer relevant next actions.
- **Acceptance** — An empty register suggests a permitted way to get started. An unmatched query shows the active filters and a way to change or clear them. Neither case implies that a failed or incomplete response succeeded.
- **Boundary** — Use service outcomes and local filter state to determine the appropriate frontend message.

### S09 — Error handling, recovery and retry

- **Behavior** — Show actionable recovery for failures while preserving recoverable input and task context.
- **Acceptance** — A recoverable request or upload failure identifies the affected task and retains entered values. Retry preserves context and shows success only after the intended operation is accepted. A permission denial provides a safe next step without disclosing protected details.
- **Boundary** — Frontend recovery uses typed error outcomes. Authoritative outcomes, error mapping and retry safety depend on service contracts.

### S10 — Stale, partial and unavailable data states

- **Behavior** — Expose data currency and completeness so users can interpret results correctly.
- **Acceptance** — Stale, partial and unavailable fixtures produce distinct visible states. The view shows the last known update when supplied, identifies omitted coverage and offers refresh or recovery where applicable. Missing values remain distinguishable from zero.
- **Boundary** — Freshness signals, coverage and invalidation criteria require approved contracts and metric definitions.

### S11 — Form validation and actionable feedback

- **Behavior** — Validate input at the appropriate boundary and provide specific feedback tied to affected fields.
- **Acceptance** — A form with invalid input identifies the relevant fields, explains how to correct them and retains other values. A service rejection can map to field or form feedback. Passing local checks alone does not mark the action accepted.
- **Boundary** — Use the approved form architecture for local validation. Backend rules remain authoritative, including category-specific evidence rules.

### S12 — Consistent confirmations and destructive-action safeguards

- **Behavior** — Confirm destructive or consequential actions with enough context for users to make an informed choice.
- **Acceptance** — The confirmation identifies the affected record and approved consequences. Cancelling sends no change request. An accepted action updates the view only after authoritative acceptance and records the required reason where policy applies.
- **Boundary** — Confirmation controls are frontend behavior. Authorization, retention and reversal depend on approved policy and services.

### S13 — Offline drafts and local persistence

- **Behavior** — Save eligible drafts locally during interruption and restore them to the appropriate user context.
- **Acceptance** — An offline reload restores a saved draft and its recoverable content for the same user. Missing evidence or unavailable storage is explained, and other accounts cannot read the draft through the app. The draft remains visibly separate from a queued or accepted submission.
- **Boundary** — Local persistence follows the approved architecture. Sensitive location and evidence storage, isolation and retention require privacy review before production.

### S14 — Offline submission queues and synchronization states

- **Behavior** — Make local queue and synchronization outcomes explicit until the service confirms submission.
- **Acceptance** — An offline fixture can queue eligible work and show pending, failed synchronization or unresolved conflict states as applicable. Reconnecting can resume delivery. Only a service acceptance produces a submitted state and any returned reference.
- **Boundary** — The frontend manages eligible local queue state. Acknowledgement, synchronization and duplicate-safe retries require service support.

### S15 — Data-saving and low-bandwidth behavior

- **Behavior** — Keep essential tasks usable on constrained connections and respect supported data-saving preferences.
- **Acceptance** — With data saving enabled or constrained connectivity simulated, a user can reach core forms and authorized lists while nonessential map or media assets are deferred. Requesting deferred content preserves input and active filters.
- **Boundary** — Deferred loading is frontend behavior. Payload design and realistic network targets depend on integration and later validation.

### S16 — Application performance and efficient rendering

- **Behavior** — Keep expensive features off unrelated rendering paths and measure representative interactions with realistic fixtures.
- **Acceptance** — A basic route can load without fetching unrelated map or chart modules. A representative interactive journey can be profiled for loading and rendering under agreed test conditions, with observed results recorded.
- **Boundary** — Use the approved rendering architecture and justified client boundaries. Performance budgets and capacity guarantees require later agreement and evidence.

### S17 — Large datasets, pagination and virtualization where appropriate

- **Behavior** — Keep large record collections navigable with scoped pagination and virtualize rendering where justified.
- **Acceptance** — With a representative large fixture, paging preserves filters and ordering without missing or duplicating records. If virtualization is used, keyboard navigation and accessible table or list behavior remain usable. Empty and failed page responses are distinguishable.
- **Boundary** — Paging and sorting contracts depend on the service. Virtualization requires demonstrated rendering benefit and accessibility checks.

### S18 — Localization and internationalization readiness

- **Behavior** — Keep interface messages and formatting localizable with en-GH as the default locale and support for future Ghanaian languages.
- **Acceptance** — A test locale can replace representative interface strings without changing business logic. Unsupported or missing translations use the agreed fallback. Layout remains usable with expanded text.
- **Boundary** — Locale selection and formatting are frontend behavior. Supported language choices, fallback policy and translated content require review.

### S19 — Consistent date, time, currency and measurement formatting

- **Behavior** — Format dates and times for Africa/Accra by default, use en-GH and GHS defaults where applicable, and display context-appropriate units.
- **Acceptance** — The same known timestamp, monetary amount and measure display consistently across equivalent views and reports. An explicit source currency or applicable unit remains visible, and missing values are not formatted as zero.
- **Boundary** — Use shared formatters with typed values. Source units, conversions and timestamp semantics depend on approved contracts.

### S20 — Authentication and session-state consistency

- **Behavior** — Keep public, citizen and authority navigation consistent with their session state and intended access flow.
- **Acceptance** — Sign-out or expiry ends the protected interface state and removes restricted data from view. After sign-in the application resumes only a still-authorized intended destination, without replaying a protected change automatically.
- **Boundary** — Frontend sessions can be simulated. Production authentication, expiry and revocation require a trusted identity service.

### S21 — Permission-aware navigation, routes, components and actions

- **Behavior** — Reflect effective permissions in navigation, routes, components and actions using role, organization, jurisdiction and record scope as applicable.
- **Acceptance** — A fixture denied access to a protected record sees no sensitive content in navigation, pages, direct requests or exports. Changing the active scope refreshes authorized actions and records. A guest receives only permitted public information.
- **Boundary** — Frontend checks are presentation safeguards and can simulate access states. Trusted backend services must enforce scope on protected data and actions. Detailed access rules remain subject to Batch 03.

### S22 — Privacy-safe data and evidence presentation

- **Behavior** — Apply disclosure restrictions to maps, evidence, analytics, exports, local storage and error reporting.
- **Acceptance** — A viewer without unredacted access receives only permitted processed evidence after privacy processing. Restricted reporter identity, sensitive coordinates, credentials and secrets are absent from unauthorized responses, exports and diagnostics. Local storage follows the approved data scope.
- **Boundary** — Mock fixtures can demonstrate privacy states. Real redaction, access enforcement, retention and formal compliance assessment require approval and integration.

### S23 — Data integrity, stable identifiers and entity relationships

- **Behavior** — Keep stable identifiers and explicit relationships for reports, incidents, assets and work orders while preserving historical context.
- **Acceptance** — A fixture with several reports and work orders linked to an incident keeps each entity’s reference and state distinct. Relationship updates preserve original records and audit history. Taxonomy changes preserve identifiers and historical classifications.
- **Boundary** — Backend contracts enforce relationships, identity and transactional history. Follow Batch 01 rules for duplicates and lifecycle transitions.

### S24 — Concurrent updates, duplicate submissions and conflict recovery

- **Behavior** — Prevent accidental repeated actions and handle competing updates without silently losing accepted work.
- **Acceptance** — Repeated submission attempts for one intended action yield a single accepted result in a service fixture exercising idempotency. A conflicting update preserves the user’s recoverable input and shows the current accepted state and resolution choices.
- **Boundary** — Frontend pending controls reduce repeats. Service contracts must define idempotency, concurrent-update detection and conflict outcomes.

### S25 — Consistent analytical definitions, provenance and freshness

- **Behavior** — Use consistent scoped definitions and show how analytical values were obtained and how current they are.
- **Acceptance** — A known fixture reconciles values across a summary, accessible alternative and authorized drilldown. Units, denominator, period, filters, freshness, uncertainty and applicable observed, estimated, simulated or predicted labels remain consistent. Unknown values stay distinct from zero, and density is identified by its measure without implying road condition.
- **Boundary** — Keep calculations verifiable against known inputs. Detailed metric rules and visualization standards remain subject to Batch 06.

### S26 — Typed service interfaces and API contracts

- **Behavior** — Use typed, replaceable service interfaces for frontend workflows and validate data at service boundaries.
- **Acceptance** — The same consumer handles accepted, empty, denied and failed responses from either a fixture or compatible service adapter. Invalid payloads result in a controlled error state. Presentation code uses the declared contract for both implementations.
- **Boundary** — Use the approved API client architecture. Final endpoints, wire schemas and backend behavior require agreement.

### S27 — Realistic, reproducible and replaceable mock services

- **Behavior** — Provide labelled, synthetic service scenarios that are realistic, internally consistent and repeatable.
- **Acceptance** — Resetting and rerunning a fixture produces the same records, relationships and outcomes, including state changes, latency and recoverable errors where configured. Switching adapters preserves the consumer contract. Simulated authentication, AI, monitoring and institutional workflows are identifiable as simulations.
- **Boundary** — Use the approved mock-service approach when implementation begins. Mock scenarios represent expected interactions. Operational services require integration.

### S28 — Application error reporting and observability interfaces

- **Behavior** — Expose actionable user error states and pass permitted diagnostic context through a replaceable reporting interface.
- **Acceptance** — A test failure displays useful feedback and produces a sanitized diagnostic event through the fixture adapter, with an approved correlation reference where available. Evidence, secrets, credentials and private reporter data are absent.
- **Boundary** — Event collection, redaction enforcement, retention, monitoring and incident response require approved backend services.

### S29 — Automated testing and regression prevention

- **Behavior** — Maintain repeatable checks covering core behavior and regressions across shared flows.
- **Acceptance** — The implementation test plan includes unit checks for calculations and validation, integration checks for service and recovery states, automated and manual accessibility checks, browser checks across representative viewports, and end-to-end checks for critical permitted journeys. Fixture-based runs are reproducible.
- **Boundary** — Use the approved quality tools when implementation begins. Executed checks and results are recorded separately from this requirements draft.

### S30 — Integration readiness and environment configuration

- **Behavior** — Keep environment configuration and service adapters explicit so the frontend can move from fixtures to approved integrations.
- **Acceptance** — A fixture configuration selects mock adapters with visible simulation status. Missing required configuration produces a clear failure without leaking secret values. A compatible integration configuration uses the same frontend service interface.
- **Boundary** — Use the approved technical architecture. Deployment settings, provider approvals, secret storage and production readiness require later integration and verification.

## Decisions pending reconciliation

- Approve proposed wording and acceptance criteria, and reconcile the complete 380-requirement draft against the approved baseline.
- Resolve access and scope rules in Batch 03. Confirm privacy, retention, local storage and disclosure policies through the appropriate review.
- Confirm integration contracts, including idempotency, conflicts, event and error schemas, environment configuration and authoritative enforcement.
- Confirm localization coverage, supported measurement conventions, performance baselines and browser and accessibility evaluation coverage.
- Reconcile metric definitions, calculation rules and visualization standards in Batch 06.
