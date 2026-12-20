# Roadwatch Ghana citizen user journeys

**Status — Batch 04A proposed detailed journey formulations; product-owner approval and reconciliation pending.** Neuvora · Roadwatch Ghana · 15 December 2026.

These 15 journeys use the supplied Batch 04A allocation. No established CJ identifiers were found in the existing frontend documentation. They derive from the [product definition](../../PRODUCT.md), [citizen](../requirements/citizen-functional-requirements.md) and [shared requirements](../requirements/shared-functional-requirements.md), [reporting taxonomy](../requirements/reporting-taxonomy.md), [incident lifecycle](incident-lifecycle.md), [roles](../requirements/roles-and-access-control.md), [permissions](../requirements/permissions-matrix.md), and [access control](../requirements/access-control-requirements.md) and [governance extensions](../requirements/governance-requirements.md). These are planned journeys, not implemented flows. Batch 05 will reconcile screens and interface inventory.

Across all journeys, show relevant loading, empty, error, stale and offline states. Recheck session, ownership, permission, record and field scope before protected actions. Preserve recoverable input, avoid duplicate submissions and label simulated, observed, estimated and predicted information. Support keyboard and touch operation, visible focus, reduced motion, responsive web layouts and low-bandwidth alternatives. Default formatting uses en-GH and Africa/Accra; translations are pending. Native apps, background driving alerts, dashcam, USSD and WhatsApp reporting remain deferred.

A report is one citizen submission; an incident is one distinct issue that may have several reports; a work order is a separate maintenance record. Citizen observations never replace authorized verification. The [13 primary and eight alternative stages](incident-lifecycle.md) remain the operational source. Citizen-facing phrases below are proposed concepts, not a final mapping; Batch 04E must reconcile exact status messages.

## CJ01 — Public website discovery and platform introduction

- **Primary actor and supporting actors** — Public visitor; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Understand Roadwatch Ghana and find the right entry point.
- **Entry points and triggers** — Public home, informational link or search result.
- **Authentication and permission prerequisites** — Public information requires no session; protected destinations require an active citizen session. [`public_information.view`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C01.01](../requirements/citizen-functional-requirements.md#c0101--public-homepage), [C01.02](../requirements/citizen-functional-requirements.md#c0102--road-maintenance-mission), [C01.03](../requirements/citizen-functional-requirements.md#c0103--about-roadwatch-ghana-and-neuvora), [C01.04](../requirements/citizen-functional-requirements.md#c0104--how-roadwatch-ghana-works), [C01.05](../requirements/citizen-functional-requirements.md#c0105--approved-aggregate-impact-statistics), [C01.07](../requirements/citizen-functional-requirements.md#c0107--contact-and-enquiries), [C01.08](../requirements/citizen-functional-requirements.md#c0108--help-and-frequently-asked-questions), [C01.12](../requirements/citizen-functional-requirements.md#c0112--citizen-and-authority-entry-points).
- **Access and governance extensions** — [AC04](../requirements/access-control-requirements.md#ac04--permission-aware-navigation), [AC05](../requirements/access-control-requirements.md#ac05--protected-route-access), [GV23](../requirements/governance-requirements.md#gv23--aggregate-statistics-publication-and-disclosure-approval).
- **Required information and inputs** — Published content, approved aggregate version.
- **Main successful interaction flow** —
  1. Open public information.
  2. Read mission/how it works.
  3. Inspect approved aggregate context.
  4. Choose citizen sign-in or authority entry.
- **Alternative paths** — Unavailable aggregate stays unavailable; contact/help remain informational.
- **Error, cancellation and recovery** — Broken link or failed content load offers retry and safe navigation; leaving creates no draft.
- **Entities and state changes** — No report or incident is created; public state only.
- **Expected user feedback** — Plain explanation and explicit sign-in requirement for protected features.
- **Accessibility and responsive considerations** — Semantic headings, readable statistics and keyboard/touch entry points across screen sizes.
- **Privacy and safety considerations** — No map, individual incident, road-condition exploration, maintenance detail or restricted aggregate breakdown.
- **Successful completion** — Visitor reaches an informational answer or chooses an authorized entry.
- **Frontend, mock-service and backend boundaries** — Public content fixtures; publication approval and safe aggregates require trusted service.
- **Outstanding decisions** — Guest-map conflict remains a team decision; approved informational access governs.

## CJ02 — Citizen registration, email verification and onboarding

- **Primary actor and supporting actors** — Prospective citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Create an eligible account and reach citizen entry.
- **Entry points and triggers** — Registration from public entry or protected destination.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_account.manage`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C02.01](../requirements/citizen-functional-requirements.md#c0201--email-registration), [C02.02](../requirements/citizen-functional-requirements.md#c0202--email-verification), [C02.04](../requirements/citizen-functional-requirements.md#c0204--google-sign-in), [C02.12](../requirements/citizen-functional-requirements.md#c0212--return-to-the-intended-action).
- **Access and governance extensions** — [AC01](../requirements/access-control-requirements.md#ac01--centralized-authentication-and-session-context), [AC13](../requirements/access-control-requirements.md#ac13--reproducible-mock-identities-and-access-scenarios), [GV21](../requirements/governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance).
- **Required information and inputs** — Email, password or proposed Google identity result, verification token.
- **Main successful interaction flow** —
  1. Enter email credentials.
  2. Submit registration.
  3. Complete email verification.
  4. Receive active citizen session.
  5. Recheck intended destination.
- **Alternative paths** — Existing account uses sign-in; Google sign-in is proposed integration; incomplete verification remains pending.
- **Error, cancellation and recovery** — Validation and delivery failures preserve recoverable input; expired verification uses approved recovery.
- **Entities and state changes** — Account moves pending to verified only after service confirmation; no report created.
- **Expected user feedback** — Show verification pending, accepted or failed clearly.
- **Accessibility and responsive considerations** — Labeled forms, focus on errors, mobile keyboard support and low-bandwidth recovery.
- **Privacy and safety considerations** — Do not disclose whether another person owns an email beyond approved policy; no real credentials in mocks.
- **Successful completion** — Verified citizen can enter authorized application.
- **Frontend, mock-service and backend boundaries** — Mock onboarding only; real email, identity provider and Google integration deferred.
- **Outstanding decisions** — Verification validity, duplicate-account messaging and provider choice open; phone auth deferred.

## CJ03 — Citizen sign-in, account recovery and authenticated destination recovery

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Regain authorized access or reach a shared destination.
- **Entry points and triggers** — Sign-in entry, expired session, password reset or protected link.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_account.manage`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_infrastructure.view`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C02.03](../requirements/citizen-functional-requirements.md#c0203--email-and-password-sign-in), [C02.05](../requirements/citizen-functional-requirements.md#c0205--password-recovery-request), [C02.06](../requirements/citizen-functional-requirements.md#c0206--password-reset), [C02.07](../requirements/citizen-functional-requirements.md#c0207--citizen-session-management), [C02.12](../requirements/citizen-functional-requirements.md#c0212--return-to-the-intended-action), [C05.16](../requirements/citizen-functional-requirements.md#c0516--share-an-authenticated-incident-link).
- **Access and governance extensions** — [AC01](../requirements/access-control-requirements.md#ac01--centralized-authentication-and-session-context), [AC05](../requirements/access-control-requirements.md#ac05--protected-route-access), [AC10](../requirements/access-control-requirements.md#ac10--access-denied-and-authorized-destination-recovery), [AC11](../requirements/access-control-requirements.md#ac11--session-expiry-and-access-state-changes).
- **Required information and inputs** — Email/password, reset token or intended destination.
- **Main successful interaction flow** —
  1. Sign in or complete email recovery.
  2. Establish active session.
  3. Reauthorize intended link.
  4. Display it only if still citizen-visible.
- **Alternative paths** — Unauthorized link leads to safe destination; expired reset follows recovery; public information stays available.
- **Error, cancellation and recovery** — Failed sign-in or network error preserves safe input and retry; cancel returns public entry.
- **Entities and state changes** — Session becomes active only on acceptance; no protected action replays.
- **Expected user feedback** — Explain current session and permitted recovery without revealing record existence.
- **Accessibility and responsive considerations** — Accessible form errors, focus return and usable link flow on mobile.
- **Privacy and safety considerations** — No private link preview or other reporter data before authorization.
- **Successful completion** — Citizen reaches an authorized destination or safe recovery state.
- **Frontend, mock-service and backend boundaries** — Mock session behavior; real identity, reset and authorization services deferred.
- **Outstanding decisions** — Session duration and recovery rules open.

## CJ04 — Citizen workspace and personalized overview

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — See own activity and relevant infrastructure updates.
- **Entry points and triggers** — Successful sign-in or workspace link.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_reports.view`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_notifications.manage`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_infrastructure.view`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C03.01](../requirements/citizen-functional-requirements.md#c0301--personalized-citizen-overview), [C03.03](../requirements/citizen-functional-requirements.md#c0303--nearby-infrastructure-updates), [C03.04](../requirements/citizen-functional-requirements.md#c0304--recent-report-activity), [C03.05](../requirements/citizen-functional-requirements.md#c0305--report-status-summaries), [C03.06](../requirements/citizen-functional-requirements.md#c0306--contribution-history), [C03.07](../requirements/citizen-functional-requirements.md#c0307--saved-locations), [C03.08](../requirements/citizen-functional-requirements.md#c0308--draft-access), [C03.09](../requirements/citizen-functional-requirements.md#c0309--relevant-workspace-notifications), [C03.10](../requirements/citizen-functional-requirements.md#c0310--follow-and-track-infrastructure-issues).
- **Access and governance extensions** — [AC04](../requirements/access-control-requirements.md#ac04--permission-aware-navigation), [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports).
- **Required information and inputs** — Own report summaries, saved locations, permitted updates.
- **Main successful interaction flow** —
  1. Open workspace.
  2. Review own report statuses, drafts, followed incidents and notifications.
  3. Select a permitted next task.
- **Alternative paths** — First visit shows empty guidance; stale updates show freshness; offline shows locally available permitted data.
- **Error, cancellation and recovery** — Failed summary load offers retry; expiry removes protected content and rechecks after sign-in.
- **Entities and state changes** — Read state may change on explicit action; overview alone changes no incident.
- **Expected user feedback** — Clearly separate own reports from associated incidents and queued drafts.
- **Accessibility and responsive considerations** — Meaningful headings, linear reading order, responsive cards/lists and reduced motion.
- **Privacy and safety considerations** — No other reporter identity or confidential authority notes in summaries.
- **Successful completion** — User understands current own activity and chooses an authorized next step.
- **Frontend, mock-service and backend boundaries** — Stateful mock summaries; backend ownership, notification and freshness contracts deferred.
- **Outstanding decisions** — Final overview composition and status mapping remain for later batches.

## CJ05 — Report a road infrastructure issue

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Submit a safe, classifiable observation across RW01–RW22.
- **Entry points and triggers** — New report entry from workspace or permitted exploration.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_reports.create`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C04.01](../requirements/citizen-functional-requirements.md#c0401--approved-infrastructure-categories), [C04.02](../requirements/citizen-functional-requirements.md#c0402--search-the-reporting-taxonomy), [C04.03](../requirements/citizen-functional-requirements.md#c0403--subtype-selection), [C04.04](../requirements/citizen-functional-requirements.md#c0404--category-specific-report-forms), [C04.08](../requirements/citizen-functional-requirements.md#c0408--road-name-and-landmark), [C04.10](../requirements/citizen-functional-requirements.md#c0410--observed-date-and-time), [C04.16](../requirements/citizen-functional-requirements.md#c0416--category-dependent-description), [C04.17](../requirements/citizen-functional-requirements.md#c0417--recurrence-information), [C04.18](../requirements/citizen-functional-requirements.md#c0418--traffic-impact-and-obstruction), [C04.19](../requirements/citizen-functional-requirements.md#c0419--emergency-and-safe-reporting-guidance), [C04.28](../requirements/citizen-functional-requirements.md#c0428--review-before-submission), [C04.29](../requirements/citizen-functional-requirements.md#c0429--confirm-submission-and-show-reference), [C04.30](../requirements/citizen-functional-requirements.md#c0430--recover-and-retry-a-submission).
- **Access and governance extensions** — [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [GV08](../requirements/governance-requirements.md#gv08--reporting-taxonomy-version-governance), [GV09](../requirements/governance-requirements.md#gv09--category-specific-reporting-form-governance).
- **Required information and inputs** — Category/subtype, observed time, adjustable location, road name, optional landmark, category-dependent description/evidence, recurrence and conditional traffic impact.
- **Main successful interaction flow** —
  1. Search plain-language taxonomy.
  2. Choose category and subtype.
  3. Supply location/time and applicable fields.
  4. Review safety and submission summary.
  5. Submit.
  6. Wait for service acceptance and reference.
- **Alternative paths** — RW22 requires description and later moderation; uncertain engineering assessment remains citizen observation; use manual location or optional evidence where permitted.
- **Error, cancellation and recovery** — Cancel saves eligible draft only on request; validation/upload/submission error preserves input and offers retry without duplicate creation.
- **Entities and state changes** — Accepted report gets reference and reporter association; incident association/verification remains separate.
- **Expected user feedback** — Show accepted reference only after service acceptance and explain pending verification.
- **Accessibility and responsive considerations** — Progressive disclosure, accessible field errors, touch targets and narrow-screen review.
- **Privacy and safety considerations** — Never ask user to report while driving, enter danger or take unsafe photos; emergency guidance where appropriate; no unverified contact numbers.
- **Successful completion** — One accepted individual report or clearly recoverable pending state.
- **Frontend, mock-service and backend boundaries** — Local validation/compression may be frontend; mock service stateful; real evidence, routing, privacy and storage deferred.
- **Outstanding decisions** — Exact category evidence rules, subtypes and emergency contacts pending.

## CJ06 — Location selection, evidence capture and AI-assisted feedback

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Provide useful location and safe evidence without relying on AI.
- **Entry points and triggers** — Location/evidence step of CJ05 or draft edit.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_reports.create`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C04.05](../requirements/citizen-functional-requirements.md#c0405--gps-location-capture), [C04.06](../requirements/citizen-functional-requirements.md#c0406--manual-location-selection), [C04.07](../requirements/citizen-functional-requirements.md#c0407--adjust-the-report-pin), [C04.09](../requirements/citizen-functional-requirements.md#c0409--geographic-validation), [C04.11](../requirements/citizen-functional-requirements.md#c0411--photographic-evidence), [C04.12](../requirements/citizen-functional-requirements.md#c0412--additional-photographs), [C04.13](../requirements/citizen-functional-requirements.md#c0413--local-photo-compression), [C04.14](../requirements/citizen-functional-requirements.md#c0414--protect-report-evidence-and-identity), [C04.15](../requirements/citizen-functional-requirements.md#c0415--optional-voice-evidence), [C04.20](../requirements/citizen-functional-requirements.md#c0420--simulated-pothole-ai-assessment), [C04.21](../requirements/citizen-functional-requirements.md#c0421--assessment-feedback-and-evidence-retake).
- **Access and governance extensions** — [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV21](../requirements/governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance).
- **Required information and inputs** — GPS fix or manual location, adjusted pin, photos and optional voice evidence.
- **Main successful interaction flow** —
  1. Request GPS with explanation.
  2. Adjust pin or enter location manually.
  3. Attach category-appropriate photos if safe.
  4. Compress locally.
  5. Review quality and simulated pothole AI feedback where applicable.
- **Alternative paths** — Denied/inaccurate GPS uses manual correction; other 21 categories remain reportable with human verification; low AI confidence invites retake or continuation.
- **Error, cancellation and recovery** — Upload failure preserves draft and allows retry or removal; cancel retains only approved local data.
- **Entities and state changes** — Evidence attaches to draft/accepted report; simulated AI assessment is separate from verified severity.
- **Expected user feedback** — Show location confidence, upload state and AI limitations plainly.
- **Accessibility and responsive considerations** — Keyboard-operable map alternative and text location entry; low-bandwidth image handling.
- **Privacy and safety considerations** — Privacy processing precedes wider evidence disclosure; no unsafe capture or identity leak.
- **Successful completion** — Report can proceed with permitted location/evidence or actionable recovery.
- **Frontend, mock-service and backend boundaries** — GPS/compression and mock AI may run locally/simulated; real inference, upload, anonymization and verification deferred.
- **Outstanding decisions** — Exact evidence minima, GPS precision and privacy disclosure policy open.

## CJ07 — Duplicate detection, existing incident confirmation and evidence contribution

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Relate an observation to the same physical issue when appropriate.
- **Entry points and triggers** — Possible-match step in reporting or existing incident detail.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_confirmations.create`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_evidence.submit`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_reports.create`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C04.22](../requirements/citizen-functional-requirements.md#c0422--possible-duplicate-suggestions), [C04.23](../requirements/citizen-functional-requirements.md#c0423--confirm-an-existing-incident), [C04.24](../requirements/citizen-functional-requirements.md#c0424--different-or-uncertain-incident-match), [C06.12](../requirements/citizen-functional-requirements.md#c0612--confirm-an-issue-is-still-present), [C06.07](../requirements/citizen-functional-requirements.md#c0607--submit-additional-evidence).
- **Access and governance extensions** — [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals).
- **Required information and inputs** — Candidate incident, category/subtype, location, evidence, citizen match choice.
- **Main successful interaction flow** —
  1. Review privacy-safe potential matches.
  2. Select same issue, different issue or uncertain.
  3. Confirm same issue or submit distinct report.
  4. Optionally add supporting evidence.
- **Alternative paths** — Uncertain choice continues reporting without forced merge; distinct nearby potholes stay separate; already-confirmed incident shows existing contribution.
- **Error, cancellation and recovery** — Unavailable matching does not block urgent reporting; failed confirmation retries without double counting.
- **Entities and state changes** — Original report/evidence remains; authorized service associates report/incident and counts each eligible reporter once for unique confirmation.
- **Expected user feedback** — Explain association as pending/accepted and that confirmations may affect priority without replacing severity.
- **Accessibility and responsive considerations** — Accessible list alternative to map and clear comparison text.
- **Privacy and safety considerations** — Show only citizen-visible candidate information; no reporter identities or private evidence.
- **Successful completion** — A distinct report or one eligible confirmation is accepted with traceability.
- **Frontend, mock-service and backend boundaries** — Mock suggestions may be simulated; real duplicate detection, matching, counts and associations require backend.
- **Outstanding decisions** — Match thresholds, correction and reclassification policies pending.

## CJ08 — Save drafts, report offline and synchronize queued submissions

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Keep a report through connectivity loss and submit it once.
- **Entry points and triggers** — Draft save, offline reporting or failed submission.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_reports.create`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C04.25](../requirements/citizen-functional-requirements.md#c0425--save-a-report-draft), [C04.26](../requirements/citizen-functional-requirements.md#c0426--recover-a-saved-draft), [C04.27](../requirements/citizen-functional-requirements.md#c0427--offline-submission-queue), [C04.29](../requirements/citizen-functional-requirements.md#c0429--confirm-submission-and-show-reference), [C04.30](../requirements/citizen-functional-requirements.md#c0430--recover-and-retry-a-submission), [C06.09](../requirements/citizen-functional-requirements.md#c0609--manage-report-drafts), [C06.10](../requirements/citizen-functional-requirements.md#c0610--manage-the-offline-queue), [C06.11](../requirements/citizen-functional-requirements.md#c0611--retry-or-recover-a-failed-submission).
- **Access and governance extensions** — [AC11](../requirements/access-control-requirements.md#ac11--session-expiry-and-access-state-changes), [AC20](../requirements/access-control-requirements.md#ac20--permission-revocation-and-trusted-backend-authorization-contracts).
- **Required information and inputs** — Draft fields, local evidence, queue item, session/context.
- **Main successful interaction flow** —
  1. Save locally.
  2. Review draft.
  3. Queue only an explicit submission intention.
  4. When connected and authorized synchronize.
  5. Show reference only after acceptance.
- **Alternative paths** — Offline or declined sync leaves draft/queue distinct; server conflict offers comparison and correction; expired session pauses sync.
- **Error, cancellation and recovery** — Retry failed sync with duplicate prevention; cancel removes or retains item under explicit choice and approved local policy; preserve recoverable input.
- **Entities and state changes** — Local draft → queued → syncing → accepted, failed or conflict; no incident/status update until accepted.
- **Expected user feedback** — Persistent labels for each state and safe retry/cancel controls.
- **Accessibility and responsive considerations** — Announce sync status; usable queue on phone and keyboard; respect data-saving preference.
- **Privacy and safety considerations** — Protect sensitive local evidence; revoked access blocks replay; no queued success claim.
- **Successful completion** — Accepted reference or explicit recoverable queued/failed/conflict state.
- **Frontend, mock-service and backend boundaries** — IndexedDB/local persistence may be frontend; realistic mock queue; real sync, idempotency and authorization deferred.
- **Outstanding decisions** — Offline retention/encryption, conflict rules and sync contract open.

## CJ09 — Explore nearby infrastructure issues through authenticated maps and lists

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Find permitted nearby issues in an accessible way.
- **Entry points and triggers** — Authenticated map/list entry or saved location.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_infrastructure.view`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C05.01](../requirements/citizen-functional-requirements.md#c0501--authenticated-infrastructure-map), [C05.02](../requirements/citizen-functional-requirements.md#c0502--accessible-incident-list), [C05.03](../requirements/citizen-functional-requirements.md#c0503--place-and-road-name-search), [C05.04](../requirements/citizen-functional-requirements.md#c0504--discover-nearby-incidents), [C05.05](../requirements/citizen-functional-requirements.md#c0505--filter-by-infrastructure-category), [C05.06](../requirements/citizen-functional-requirements.md#c0506--filter-by-severity-and-status), [C05.07](../requirements/citizen-functional-requirements.md#c0507--marker-clustering-and-zoom), [C05.08](../requirements/citizen-functional-requirements.md#c0508--incident-map-previews), [C05.09](../requirements/citizen-functional-requirements.md#c0509--incident-details), [C05.10](../requirements/citizen-functional-requirements.md#c0510--privacy-safe-incident-evidence), [C05.17](../requirements/citizen-functional-requirements.md#c0517--low-bandwidth-exploration), [C05.18](../requirements/citizen-functional-requirements.md#c0518--map-states-and-recovery).
- **Access and governance extensions** — [AC05](../requirements/access-control-requirements.md#ac05--protected-route-access), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV21](../requirements/governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance).
- **Required information and inputs** — Search place/road, location permission, filters and citizen-visible records.
- **Main successful interaction flow** —
  1. Open authenticated map or list.
  2. Search area.
  3. Apply category/severity/status filters.
  4. Inspect privacy-safe preview.
  5. Open authorized detail.
- **Alternative paths** — GPS denied uses text search; map unavailable uses list; no results distinguishes from loading and stale data.
- **Error, cancellation and recovery** — Failed tiles/data allow retry and list fallback; expired session clears restricted results.
- **Entities and state changes** — Filters/selection change view only; following/reporting requires separate action.
- **Expected user feedback** — Show scope, freshness and uncertainty; density is reports, not validated road condition.
- **Accessibility and responsive considerations** — Keyboard-accessible list, map alternatives, touch zoom and low-bandwidth mode.
- **Privacy and safety considerations** — No public access or unauthorized markers, fields, evidence and precise sensitive locations.
- **Successful completion** — Citizen identifies a permitted issue or clear no-results state.
- **Frontend, mock-service and backend boundaries** — Mock geo data; real scoped map/search services and privacy controls deferred.
- **Outstanding decisions** — Citizen-visible fields, precision and final interface inventory open.

## CJ10 — Explore road conditions, maintenance activity and saved locations

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Understand permitted infrastructure context and revisit relevant places.
- **Entry points and triggers** — Authenticated exploration or saved-location entry.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_infrastructure.view`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_account.manage`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C05.11](../requirements/citizen-functional-requirements.md#c0511--infrastructure-hotspot-visualization), [C05.12](../requirements/citizen-functional-requirements.md#c0512--map-layer-controls), [C05.13](../requirements/citizen-functional-requirements.md#c0513--explore-road-conditions), [C05.14](../requirements/citizen-functional-requirements.md#c0514--explore-maintenance-activity), [C05.15](../requirements/citizen-functional-requirements.md#c0515--compare-areas-and-time-periods), [C03.07](../requirements/citizen-functional-requirements.md#c0307--saved-locations), [C07.07](../requirements/citizen-functional-requirements.md#c0707--saved-location-infrastructure-alerts).
- **Access and governance extensions** — [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV20](../requirements/governance-requirements.md#gv20--institutional-oversight-and-fair-performance-comparisons).
- **Required information and inputs** — Permitted condition indicators, maintenance summaries, selected area/time and own saved locations.
- **Main successful interaction flow** —
  1. Choose location and layers.
  2. Inspect provenance, scope and freshness.
  3. Compare allowed periods.
  4. Save or revisit own location.
- **Alternative paths** — Missing coverage shown unknown, not zero; predictive/simulated indicators labeled; unavailable layer has alternative summary.
- **Error, cancellation and recovery** — Network failure keeps last permitted data marked stale; cancel comparison leaves saved locations intact.
- **Entities and state changes** — Own saved-location preferences may change; exploration does not alter incidents or work orders.
- **Expected user feedback** — Clarify observed versus estimated/simulated values and incomplete coverage.
- **Accessibility and responsive considerations** — Accessible non-map data and filters across mobile/tablet/desktop; reduced motion.
- **Privacy and safety considerations** — No private operational detail, reporter identity or unauthorized drilldown.
- **Successful completion** — Citizen receives an interpretable permitted view or data-limit explanation.
- **Frontend, mock-service and backend boundaries** — Synthetic analytics/map service; real condition measures, maintenance feeds and scoped queries deferred.
- **Outstanding decisions** — Metric definitions and citizen disclosure/precision policy pending Batch 06.

## CJ11 — Track submitted reports and incident progress

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Understand each accepted report and its related issue's progress.
- **Entry points and triggers** — Own report register, reference or notification.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_reports.view`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_infrastructure.view`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C06.01](../requirements/citizen-functional-requirements.md#c0601--personal-report-register), [C06.02](../requirements/citizen-functional-requirements.md#c0602--search-personal-reports), [C06.03](../requirements/citizen-functional-requirements.md#c0603--filter-the-report-register), [C06.04](../requirements/citizen-functional-requirements.md#c0604--view-report-details), [C06.05](../requirements/citizen-functional-requirements.md#c0605--citizen-facing-status-timeline), [C06.06](../requirements/citizen-functional-requirements.md#c0606--associated-incident-information), [C07.03](../requirements/citizen-functional-requirements.md#c0703--report-status-notifications), [C07.05](../requirements/citizen-functional-requirements.md#c0705--maintenance-progress-notifications).
- **Access and governance extensions** — [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports), [GV16](../requirements/governance-requirements.md#gv16--independent-maintenance-completion-verification).
- **Required information and inputs** — Own reference, report history, citizen-visible incident timeline.
- **Main successful interaction flow** —
  1. Open own reports.
  2. Search/filter.
  3. Inspect one report and any associated incident.
  4. Read simplified progress and next expected action.
- **Alternative paths** — Multiple reports may share incident; rejected/duplicate report outcome differs from incident state; temporary hazard may expire under approved policy.
- **Error, cancellation and recovery** — Missing/stale status shows freshness and retry; expired session reauthenticates before detail.
- **Entities and state changes** — Viewing changes no state; service history preserves report and incident separately.
- **Expected user feedback** — Show successful submission, pending verification, acknowledgment, planned action, work underway, resolution verification and closure where applicable.
- **Accessibility and responsive considerations** — Semantic ordered timeline/list and readable dates; no color-only status.
- **Privacy and safety considerations** — Exclude confidential notes, other reporter identity and private evidence.
- **Successful completion** — Citizen understands current accepted state and whether action is needed.
- **Frontend, mock-service and backend boundaries** — Mock timeline; backend lifecycle/status mapping and updates deferred.
- **Outstanding decisions** — Exact citizen status mapping and transition permissions pending Batch 04E.

## CJ12 — Respond to evidence requests, correct or withdraw eligible reports, and appeal decisions

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Resolve a report request or challenge an eligible decision.
- **Entry points and triggers** — Own report detail or privacy-safe notification.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_evidence.submit`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_reports.withdraw`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_review.request`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C06.07](../requirements/citizen-functional-requirements.md#c0607--submit-additional-evidence), [C06.08](../requirements/citizen-functional-requirements.md#c0608--request-report-withdrawal), [C06.15](../requirements/citizen-functional-requirements.md#c0615--request-reassessment), [C06.16](../requirements/citizen-functional-requirements.md#c0616--appeal-a-moderation-decision), [C07.04](../requirements/citizen-functional-requirements.md#c0704--requests-for-additional-information).
- **Access and governance extensions** — [AC06](../requirements/access-control-requirements.md#ac06--permission-aware-components-and-operational-actions), [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals).
- **Required information and inputs** — Own report, requested evidence, correction/withdrawal reason or appeal statement.
- **Main successful interaction flow** —
  1. Open request.
  2. Review safe instructions and eligibility.
  3. Submit additional evidence or eligible withdrawal/reassessment/appeal.
  4. Await accepted case/reference.
- **Alternative paths** — If correction means reclassification, citizen supplies information while authorized moderator decides; appeal goes to eligible independent reviewer where possible.
- **Error, cancellation and recovery** — Expired eligibility or upload failure preserves draft and explains next step; cancel leaves accepted report unchanged.
- **Entities and state changes** — New evidence/request attaches to original report; moderation/incident decisions change only by authorized service.
- **Expected user feedback** — Show pending, accepted or denied request without automatic report reclassification.
- **Accessibility and responsive considerations** — Accessible evidence form, focus on errors and low-bandwidth retry.
- **Privacy and safety considerations** — No unsafe evidence request or exposure of confidential moderation notes.
- **Successful completion** — A request/evidence item is accepted or safe refusal/recovery shown.
- **Frontend, mock-service and backend boundaries** — Mock case states; real moderation, appeals and audit services deferred.
- **Outstanding decisions** — Correction eligibility, appeal deadlines, withdrawal and independent-review exceptions open.

## CJ13 — Follow incidents, receive notifications and manage alerts

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Stay informed about permitted issues without disclosure leaks.
- **Entry points and triggers** — Incident detail, workspace, notification centre or saved location.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_incidents.follow`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_notifications.manage`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_links.share`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C06.17](../requirements/citizen-functional-requirements.md#c0617--follow-an-existing-incident), [C06.18](../requirements/citizen-functional-requirements.md#c0618--manage-followed-incidents), [C07.01](../requirements/citizen-functional-requirements.md#c0701--notification-centre), [C07.02](../requirements/citizen-functional-requirements.md#c0702--unread-notification-indicators), [C07.03](../requirements/citizen-functional-requirements.md#c0703--report-status-notifications), [C07.04](../requirements/citizen-functional-requirements.md#c0704--requests-for-additional-information), [C07.05](../requirements/citizen-functional-requirements.md#c0705--maintenance-progress-notifications), [C07.06](../requirements/citizen-functional-requirements.md#c0706--followed-incident-updates), [C07.07](../requirements/citizen-functional-requirements.md#c0707--saved-location-infrastructure-alerts), [C07.08](../requirements/citizen-functional-requirements.md#c0708--notification-preferences), [C07.09](../requirements/citizen-functional-requirements.md#c0709--manage-notification-read-state), [C07.10](../requirements/citizen-functional-requirements.md#c0710--share-an-incident-through-supported-channels), [C07.12](../requirements/citizen-functional-requirements.md#c0712--platform-announcements).
- **Access and governance extensions** — [AC04](../requirements/access-control-requirements.md#ac04--permission-aware-navigation), [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC18](../requirements/access-control-requirements.md#ac18--permission-scoped-analytics-search-and-exports).
- **Required information and inputs** — Permitted incident, own follow state, notification/read and alert preferences.
- **Main successful interaction flow** —
  1. Follow eligible incident.
  2. Choose notification preferences.
  3. Review updates.
  4. Mark read.
  5. Open authorized destination.
  6. Unfollow when desired.
- **Alternative paths** — Notification about a record no longer available yields safe denial; public announcement stays informational.
- **Error, cancellation and recovery** — Delivery failure retains preferences and provides retry; session expiry removes protected previews.
- **Entities and state changes** — Follow and preference/read state changes belong to citizen; incident operational state stays unchanged.
- **Expected user feedback** — Show subscription and delivery/read status with freshness.
- **Accessibility and responsive considerations** — Accessible announcement/list and quiet reduced-motion feedback; mobile and desktop.
- **Privacy and safety considerations** — No private reporter details or protected link previews; saved locations need privacy controls.
- **Successful completion** — Citizen can manage alerts and open only currently authorized updates.
- **Frontend, mock-service and backend boundaries** — Mock notifications; real event delivery, consent and scoped links deferred.
- **Outstanding decisions** — Channel choices, delivery policy and saved-location precision open.

## CJ14 — Confirm repair outcomes, provide feedback and request reassessment

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Contribute observable repair feedback without making an operational decision.
- **Entry points and triggers** — Citizen-visible incident after reported repair or notification.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_confirmations.create`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_review.request`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C06.13](../requirements/citizen-functional-requirements.md#c0613--report-an-issue-that-appears-resolved), [C06.14](../requirements/citizen-functional-requirements.md#c0614--provide-repair-quality-feedback), [C06.15](../requirements/citizen-functional-requirements.md#c0615--request-reassessment), [A03.23](../requirements/authority-functional-requirements.md#a0323--verify-resolution-and-close-incidents), [A05.22](../requirements/authority-functional-requirements.md#a0522--independent-repair-verification-and-approval).
- **Access and governance extensions** — [AC19](../requirements/access-control-requirements.md#ac19--separation-of-duties-enforcement-requirements), [GV16](../requirements/governance-requirements.md#gv16--independent-maintenance-completion-verification), [GV17](../requirements/governance-requirements.md#gv17--moderation-accountability-and-independent-appeals).
- **Required information and inputs** — Visible outcome, optional safe evidence and feedback/reassessment reason.
- **Main successful interaction flow** —
  1. Review citizen-visible completion.
  2. Indicate repaired or unresolved.
  3. Submit feedback.
  4. If eligible request reassessment.
  5. Await authorized review.
- **Alternative paths** — Uncertain observation remains feedback; multiple citizens can independently confirm; temporary hazard policy may differ.
- **Error, cancellation and recovery** — Failed feedback preserves input and retries without duplicate; closed incident remains closed unless authorized reopening occurs.
- **Entities and state changes** — Feedback attaches to report/incident; independent repair approval, resolution verification and reopening remain separate authority states.
- **Expected user feedback** — Show feedback receipt and review pending; no automatic reopening or repair approval claim.
- **Accessibility and responsive considerations** — Clear choices, accessible form and responsive evidence entry.
- **Privacy and safety considerations** — No unsafe site visit or photograph request; protect identities.
- **Successful completion** — Feedback/reassessment request accepted with traceability, or recoverable failure.
- **Frontend, mock-service and backend boundaries** — Mock feedback states; real repair verification/reopening service deferred.
- **Outstanding decisions** — Eligibility, reopening rules, independent reviewers and citizen status mapping open.

## CJ15 — Manage account, privacy, accessibility, language and support preferences

- **Primary actor and supporting actors** — Registered citizen; applicable identity, moderation, maintenance and authority personnel or trusted services support only the steps described here.
- **User goal** — Control own account settings and find help.
- **Entry points and triggers** — Citizen settings or support entry.
- **Authentication and permission prerequisites** — Active R02 account and current ownership, record, field and action conditions. [`citizen_account.manage`](../requirements/permissions-matrix.md#public-and-citizen-access), [`personal_data.export`](../requirements/permissions-matrix.md#public-and-citizen-access), [`citizen_account.delete`](../requirements/permissions-matrix.md#public-and-citizen-access).
- **Functional requirements** — [C08.01](../requirements/citizen-functional-requirements.md#c0801--view-profile-information-in-settings), [C08.02](../requirements/citizen-functional-requirements.md#c0802--open-profile-editing-from-settings), [C08.03](../requirements/citizen-functional-requirements.md#c0803--access-account-security-settings), [C08.04](../requirements/citizen-functional-requirements.md#c0804--view-and-manage-sessions-in-settings), [C08.05](../requirements/citizen-functional-requirements.md#c0805--privacy-preferences), [C08.06](../requirements/citizen-functional-requirements.md#c0806--location-permission-preferences), [C08.07](../requirements/citizen-functional-requirements.md#c0807--language-preferences), [C08.08](../requirements/citizen-functional-requirements.md#c0808--light-dark-and-system-appearance), [C08.09](../requirements/citizen-functional-requirements.md#c0809--text-size-and-accessibility-preferences), [C08.10](../requirements/citizen-functional-requirements.md#c0810--reduced-motion-preferences), [C08.11](../requirements/citizen-functional-requirements.md#c0811--data-saving-preferences), [C08.12](../requirements/citizen-functional-requirements.md#c0812--offline-storage-and-queue-preferences), [C08.13](../requirements/citizen-functional-requirements.md#c0813--help-and-support-access), [C08.14](../requirements/citizen-functional-requirements.md#c0814--access-personal-data-export), [C08.15](../requirements/citizen-functional-requirements.md#c0815--access-account-deletion).
- **Access and governance extensions** — [AC09](../requirements/access-control-requirements.md#ac09--record-ownership-assignment-and-field-level-access), [AC11](../requirements/access-control-requirements.md#ac11--session-expiry-and-access-state-changes), [GV21](../requirements/governance-requirements.md#gv21--privacy-evidence-disclosure-and-personal-data-governance), [GV22](../requirements/governance-requirements.md#gv22--retention-deletion-and-data-subject-request-governance).
- **Required information and inputs** — Own profile, security sessions, privacy/location, en-GH language preference, appearance, text size, reduced motion, data saving, export/deletion request.
- **Main successful interaction flow** —
  1. Open own settings.
  2. Adjust allowed preferences.
  3. Review sessions/privacy.
  4. Request personal export or deletion through separate eligible flow.
  5. Access help.
- **Alternative paths** — Offline local appearance preference may persist; language support is readiness, not completed translations; deletion/export remain pending until service acceptance.
- **Error, cancellation and recovery** — Failed save preserves current accepted value and recoverable edit; expired session requires sign-in; cancel sensitive request leaves account intact.
- **Entities and state changes** — Own preferences/session/request state changes only on accepted operation; no other reporter data affected.
- **Expected user feedback** — Show saved/pending/error state per preference and request.
- **Accessibility and responsive considerations** — Keyboard-operable settings, responsive layout, readable text-size changes and reduced motion.
- **Privacy and safety considerations** — No secrets in frontend storage; protect personal export and local drafts.
- **Successful completion** — Preferences saved or clearly pending/failed; help and own-data request accessible.
- **Frontend, mock-service and backend boundaries** — Local preferences may be frontend; real security, data export/deletion and support integrations deferred.
- **Outstanding decisions** — Language rollout, retention, deletion and identity verification rules open.

## Reconciliation for later batches

The seven [Batch 03C reconciliation items](../requirements/governance-requirements.md#reconciliation-register) remain open: exceptional-access validity, sensitive-access review, audit references, privacy-case fields, approval versus execution, configuration-family scope and responsibility/asset-field interpretation. No journey changes their allocations or the baseline.

| Journey issue | Affected IDs | Proposed decision |
| --- | --- | --- |
| Citizen-facing status translation | CJ04, CJ11, CJ14; C06.05, A03.23 | Reconcile report outcomes, incident stages and work-order states in Batch 04E. |
| Correction versus reclassification | CJ12; C06.07, A09.11; `reports.reclassify` | Define citizen-editable fields and authorized moderation reclassification. Citizen request does not grant reclassification. |
| Confirmation and match handling | CJ07; C04.22–C04.24, C06.12 | Approve matching/correction and unique eligible reporter counting. Nearby distinct defects are not automatically merged. |
| Offline and local evidence policy | CJ06, CJ08; C04.14, C04.25–C04.30, S13, S14 | Approve local evidence protection, retention, logout/revocation, idempotency and conflicts. |
| Repair feedback and reopening | CJ14; C06.13–C06.15, A03.23, A05.22 | Define eligibility, authorized reopening and communication after independent verification. |
| Citizen-visible geography and publication | CJ01, CJ09, CJ10; C01.05, C05.01, C05.13 | Resolve guest-map discrepancy with root PLAN.md; approve fields, precision and aggregate disclosure. |
| Account and communication policy | CJ02, CJ03, CJ13, CJ15; C02, C07, C08 | Confirm verification/recovery, proposed Google integration, notification channels, language rollout, personal export/deletion and emergency details. |

Exact category evidence rules, subtype IDs, mandatory photos, priority weights, engineering thresholds, appeal deadlines, temporary-hazard expiry, SLA durations and final status mappings remain unresolved. Reporting must be safe. Low AI confidence cannot reject a report automatically; critical hazards cannot wait solely for AI. Roadwatch is not emergency dispatch; contact numbers require verification before release.

Frontend forms, local preferences and mock services may later simulate these journeys. Real identity, authorization, routing, duplicate detection, AI, anonymization, maintenance, notification delivery, synchronization and audit require trusted integration. The guest-map issue and [ESLint peer warning](../implementation/progress.md#eslint-peer-warnings) remain documented. No application journeys or accessibility tests were executed. Batch 04A is drafted pending detailed approval and reconciliation; authority journeys have not begun.
