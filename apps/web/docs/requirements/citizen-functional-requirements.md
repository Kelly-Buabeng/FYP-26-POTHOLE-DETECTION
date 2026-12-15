# Citizen functional requirements, Part 1

**Batch 02B.1 status** — Drafted, pending product-owner review. The 64 entries are proposed detailed formulations derived from the approved [module scopes and ID allocations](functional-requirements.md#citizen-modules) and the Batch 02B.1 brief. The Blueprint v1.0 baseline supplies the module scope. This document proposes the individual wording and acceptance criteria.

| Module | Stable ID range | Drafted |
| --- | --- | ---: |
| Public website | `C01.01`–`C01.12` | 12 |
| Citizen authentication | `C02.01`–`C02.12` | 12 |
| Citizen workspace | `C03.01`–`C03.10` | 10 |
| Infrastructure reporting | `C04.01`–`C04.30` | 30 |
| **Total** | | **64** |

The [product access rules](../../PRODUCT.md#experiences-and-access), [reporting taxonomy](reporting-taxonomy.md) and [incident lifecycle](../workflows/incident-lifecycle.md) govern these proposals. The informational public website sits alongside the two authenticated web experiences for citizens and authorities. Native mobile, phone OTP, passive dashcam and paid services are outside this batch.

All requirements describe planned behavior. Browser capabilities and eligible local operations can work locally during future implementation. Real identity, account operations, authorization, routing, evidence processing, duplicate detection, AI inference and submission depend on integrated services. Frontend development uses synthetic data and clearly identified stateful simulations for those service outcomes.

## C01 — Public website

### C01.01 — Public homepage

- **Behavior** — The public homepage presents Roadwatch Ghana’s role in national road maintenance, monitoring and infrastructure intelligence.
- **Acceptance** — Opening the homepage as a guest shows the product name and purpose. Page content and data requests expose only public information and approved aggregates. Direct guest access to maps, incident records, road conditions or detailed maintenance activity leads to the authentication boundary without disclosing restricted data.
- **Boundary** — Frontend routing may simulate the access boundary. Production authorization must also be enforced on the returned data.

### C01.02 — Road maintenance mission

- **Behavior** — Explain how citizen observations and coordinated maintenance help protect Ghana’s road infrastructure.
- **Acceptance** — A guest can find a mission statement that connects citizen reporting, verification and maintenance coordination to preserving road infrastructure.

### C01.03 — About Roadwatch Ghana and Neuvora

- **Behavior** — Provide public information about Roadwatch Ghana and Neuvora’s role in the product.
- **Acceptance** — A guest can open the About content and identify Roadwatch Ghana as a Neuvora product.

### C01.04 — How Roadwatch Ghana works

- **Behavior** — Explain the general path from a citizen report through verification and authority action to resolution tracking.
- **Acceptance** — The explanation identifies the roles of citizens and authorities and describes the general flow using public information and illustrative examples.

### C01.05 — Approved aggregate impact statistics

- **Behavior** — Present approved public impact statistics at the authorized level of aggregation.
- **Acceptance** — Approved fixture data renders with the relevant measure and reporting period. With no approved data, the page omits the figures or shows an unavailable state. The display and its data responses contain no unapproved measures or incident-level records.
- **Boundary** — Publication approval, approved measures and the data feed are dependencies. Development uses clearly identified synthetic data.

### C01.06 — Partnership information

- **Behavior** — Publish approved information about partnerships and how to enquire about collaboration.
- **Acceptance** — Guests can find the partnership information and its designated enquiry route. An organization absent from the approved content is never presented as a partner.
- **Boundary** — Partner information and any published contact route require approval.

### C01.07 — Contact and enquiries

- **Behavior** — Give guests an approved way to contact Roadwatch Ghana for general enquiries.
- **Acceptance** — A guest can open Contact and reach the designated channel. The page identifies the channel as general contact and directs infrastructure reporting to the citizen entry point.
- **Boundary** — The approved contact channel and any delivery service remain dependencies.

### C01.08 — Help and frequently asked questions

- **Behavior** — Provide public guidance for common questions about access, reporting and tracking.
- **Acceptance** — A guest can open Help and find answers covering how to start reporting, where citizens track reports and what information guests can view.

### C01.09 — Privacy information

- **Behavior** — Make the applicable public privacy information available before registration.
- **Acceptance** — A guest can reach the privacy information from the public website and registration entry. Published content includes the approved explanation of personal, location and evidence data handling.
- **Boundary** — Publication depends on approved privacy content.

### C01.10 — Terms of use

- **Behavior** — Make the applicable terms available on the public website and during registration.
- **Acceptance** — A guest can open the current approved terms from both locations without signing in.
- **Boundary** — Publication depends on approved terms.

### C01.11 — Accessibility information

- **Behavior** — Publish accessibility information and a way to raise an accessibility issue.
- **Acceptance** — A guest can locate and read the approved accessibility information using a keyboard and reach the designated feedback channel.
- **Boundary** — Disclosure content and the feedback channel require approval. The WCAG 2.2 AA target is a design target.

### C01.12 — Citizen and authority entry points

- **Behavior** — Provide a citizen registration entry and a separate authority access entry.
- **Acceptance** — Each entry reaches the correct flow. Selecting authority access as a guest reveals no restricted workspace or operational data.
- **Boundary** — Real identity verification and role enforcement depend on integrated services.

## C02 — Citizen authentication

### C02.01 — Email registration

- **Behavior** — Let a prospective citizen initiate registration using an email address and password.
- **Acceptance** — Invalid fields show actionable feedback. A service response accepting the request moves the user to email verification. A failed response leaves registration incomplete and offers recovery.
- **Boundary** — Use mock service outcomes during frontend development. Account creation and credential processing require an identity service.

### C02.02 — Email verification

- **Behavior** — Let a citizen complete verification of a registered email address.
- **Acceptance** — An accepted verification response changes the displayed verification state. Expired or invalid verification displays a recovery path and leaves the email unverified.
- **Boundary** — Verification delivery, validity and account state depend on the identity service and its policy.

### C02.03 — Email and password sign-in

- **Behavior** — Let a citizen sign in using email and password.
- **Acceptance** — An accepted sign-in response opens the citizen experience or the permitted destination from C02.12. Failed sign-in retains the unauthenticated state and offers retry or recovery.
- **Boundary** — Authentication and real session issuance require an identity service.

### C02.04 — Google sign-in

- **Behavior** — Let a citizen initiate Google sign-in and process the provider outcome.
- **Acceptance** — An accepted service response opens the authenticated citizen experience. Cancellation or a failed response returns to a usable sign-in state without granting access.
- **Boundary** — Google integration and account-linking policy are pending.

### C02.05 — Password recovery request

- **Behavior** — Let a citizen request password recovery using an email address.
- **Acceptance** — A syntactically valid request displays the same acknowledgement for known and unknown addresses in the test service. Invalid input can be corrected. The acknowledgement makes no claim that a message was delivered.
- **Boundary** — Recovery delivery and production account enumeration protections depend on the identity service.

### C02.06 — Password reset

- **Behavior** — Let a citizen set a new password using an accepted recovery request.
- **Acceptance** — A valid recovery response and compliant password permit completion. Rejected or expired recovery and invalid password states show a next step and leave the password unchanged.
- **Boundary** — Token enforcement and approved password policy depend on the identity service.

### C02.07 — Citizen session management

- **Behavior** — Reflect session validity and support sign-out.
- **Acceptance** — A valid session can open the citizen workspace. Expiry or sign-out returns the user to an unauthenticated state and hides restricted content. Opening a protected route again requires authentication.
- **Boundary** — Use simulated session states during frontend development. Production session lifecycle and revocation require backend enforcement.

### C02.08 — Citizen profile management

- **Behavior** — Let an authenticated citizen view and edit their permitted profile information.
- **Acceptance** — Opening the profile displays values for the signed-in citizen. Accepted changes appear on return to the profile. A failed save identifies the error and preserves edited values for correction.
- **Boundary** — Editable fields, persistence and access enforcement depend on the account contract.

### C02.09 — Optional citizen MFA and security settings

- **Behavior** — Let citizens view security settings and manage optional MFA through the supported flow.
- **Acceptance** — The settings reflect the service-reported MFA state. A completed enrollment or removal changes that state only after service acceptance. Cancellation or rejection leaves the previous state in place.
- **Boundary** — Supported factors, recovery and verification policy are open. Phone OTP remains deferred.

### C02.10 — Account deletion request

- **Behavior** — Let an authenticated citizen intentionally request deletion of their account.
- **Acceptance** — The user sees the approved consequences and can confirm or cancel. Cancellation sends no request. The interface displays the service-reported outcome only after a response.
- **Boundary** — Identity checks, retention, deletion scope and execution depend on approved policy and backend services.

### C02.11 — Personal data export request

- **Behavior** — Let an authenticated citizen request an export of their own personal data.
- **Acceptance** — The request view shows service-reported progress or failure. When an authorized export is available, the requesting citizen can retrieve it. Another citizen’s export remains inaccessible.
- **Boundary** — Export scope, format, delivery and authorization depend on policy and backend services.

### C02.12 — Return to the intended action

- **Behavior** — Resume a permitted citizen destination or action after authentication.
- **Acceptance** — When a guest signs in after opening a protected citizen destination, the session returns to that destination if access is granted. A missing, unsafe or unauthorized destination falls back to the citizen workspace. Resuming an action preserves any required user confirmation.
- **Boundary** — Frontend navigation can preserve intent. The backend remains responsible for destination and action authorization.

## C03 — Citizen workspace

### C03.01 — Personalized citizen overview

- **Behavior** — Give signed-in citizens a concise overview of their reporting activity and next actions.
- **Acceptance** — The overview uses the signed-in citizen’s permitted data and provides a useful starting state for a first-time citizen with no activity.
- **Boundary** — Use scoped mock data until workspace services are integrated.

### C03.02 — Start a new report

- **Behavior** — Give citizens a prominent entry point for starting an infrastructure report.
- **Acceptance** — From the workspace, selecting the report action opens a new report form with the approved taxonomy. An existing draft remains available from draft access.

### C03.03 — Nearby infrastructure updates

- **Behavior** — Show relevant infrastructure updates around a location the citizen has chosen or shared.
- **Acceptance** — A permitted location produces authorized nearby updates or an empty state. Denied or unavailable device location still permits a manual location choice.
- **Boundary** — Location permission is a browser capability. Nearby data, geographic rules and access controls depend on services.

### C03.04 — Recent report activity

- **Behavior** — Show recent events for the citizen’s reports.
- **Acceptance** — With an activity fixture containing several events, the latest appears first. Each visible event opens the associated report when the citizen has access.
- **Boundary** — The activity feed and report-level access depend on backend integration.

### C03.05 — Report status summaries

- **Behavior** — Summarize the current citizen-facing status of the citizen’s reports.
- **Acceptance** — Report summaries display the service-provided citizen-facing status. A locally queued report displays as queued. Confidential notes and restricted operational data are absent.
- **Boundary** — Exact lifecycle-to-status mapping and data access rules remain open.

### C03.06 — Contribution history

- **Behavior** — Let a citizen review their own reporting and confirmation history.
- **Acceptance** — The history shows reports and confirmations as distinct contribution types. Repeated confirmations of the same incident by one eligible reporter do not inflate unique confirmation totals.
- **Boundary** — History and confirmation eligibility depend on backend services and permissions.

### C03.07 — Saved locations

- **Behavior** — Let a citizen save and reuse locations for workspace views.
- **Acceptance** — A saved location can be selected for nearby updates. Removing it removes it from that citizen’s list, and other accounts cannot access it.
- **Boundary** — Persistence and access depend on the account contract. Local caching requires location privacy review.

### C03.08 — Draft access

- **Behavior** — Let a citizen locate and open unfinished reports from the workspace.
- **Acceptance** — When a draft exists for the active citizen, draft access opens that draft for editing. With no drafts, the workspace shows an empty state with a route to start a report.
- **Boundary** — Draft persistence and recovery are covered in C04.25 and C04.26.

### C03.09 — Relevant workspace notifications

- **Behavior** — Show relevant notifications in the workspace using citizen-facing content.
- **Acceptance** — An authorized report update appears with a link to the related item when access permits. An empty feed has an understandable empty state, and restricted content stays hidden.
- **Boundary** — Notification selection, delivery and access depend on the notifications service and approved policies.

### C03.10 — Follow and track infrastructure issues

- **Behavior** — Let citizens follow permitted issues and revisit them from the workspace.
- **Acceptance** — A successful follow adds the issue to the citizen’s tracking view. Unfollowing removes it from that view. If access is later revoked, the workspace stops showing restricted details.
- **Boundary** — Following and live updates require an authorized service.

## C04 — Infrastructure reporting

### C04.01 — Approved infrastructure categories

- **Behavior** — Let citizens start a report under any of the 22 approved infrastructure categories using the registered taxonomy.
- **Acceptance** — The category chooser offers all entries from RW01 through RW22 with their stable IDs. RW22 is reserved for genuinely unlisted issues. A report submitted under RW22 enters the moderation review path for possible reclassification.
- **Boundary** — Use a versioned taxonomy fixture in development. Production configuration and reclassification require authorized services and preservation of historical assignments.

### C04.02 — Search the reporting taxonomy

- **Behavior** — Let citizens find categories using category names and documented plain-language examples.
- **Acceptance** — Searching for ‘blocked gutters’ returns RW04. Clearing the query restores the category list. A query with no match explains how to return to browsing.

### C04.03 — Subtype selection

- **Behavior** — Show available subtype options for the selected category and record the citizen’s choice as an observation.
- **Acceptance** — Changing categories removes an obsolete subtype from the active selection. A valid subtype is retained in review. An observation such as suspected structural instability carries no verified engineering or legal finding.
- **Boundary** — Approved subtype identifiers and any subtype-specific rules remain open.

### C04.04 — Category-specific report forms

- **Behavior** — Adapt the reporting form to the selected category using progressive disclosure and configured field rules.
- **Acceptance** — Selecting two categories with different fixture rules changes the visible applicable fields. Review and submission use the active category rules, and hidden inapplicable fields are excluded from the submission.
- **Boundary** — Frontend validation can use versioned fixtures. Approved field and evidence rules are required for production.

### C04.05 — GPS location capture

- **Behavior** — Use browser geolocation with permission to obtain an initial report location and reflect reported accuracy.
- **Acceptance** — With permission and available coordinates, the form displays the captured position and available accuracy. Denial, timeout or unreliable readings leave manual selection and correction available.
- **Boundary** — Browser geolocation is a local capability. Accuracy handling and warnings need agreed rules or reviewed fixture cases.

### C04.06 — Manual location selection

- **Behavior** — Let citizens set a geographic location without granting GPS permission.
- **Acceptance** — With GPS unavailable or denied, a citizen can pick a location manually and see the selected point in review. The flow does not require a successful sensor reading.
- **Boundary** — The map or location picker can use fixture data. Production map providers and coverage are separate dependencies.

### C04.07 — Adjust the report pin

- **Behavior** — Let citizens correct a captured or manually selected position with an adjustable pin.
- **Acceptance** — Moving the pin updates the chosen position used in review and submission. A keyboard-accessible control can make the same adjustment without dragging.
- **Boundary** — The coordinate update is a frontend interaction. Geographic context can come from a mock service.

### C04.08 — Road name and landmark

- **Behavior** — Capture the road name and an optional landmark for the reported location.
- **Acceptance** — The citizen can review and correct the road name and optionally add a landmark. The report review shows the provided text and permits an empty landmark.
- **Boundary** — Any road name suggestions depend on approved location data. Exact requiredness beyond the documented optional landmark remains subject to field rules.

### C04.09 — Geographic validation

- **Behavior** — Validate the chosen location and show region and district where reliably derived.
- **Acceptance** — A location rejected by validation gets a correction path. A reliably resolved point shows its region and district. If lookup is unavailable or inconclusive, uncertain administrative labels are not presented as verified.
- **Boundary** — The frontend can perform local coordinate validation. Coverage and administrative boundaries depend on approved geospatial data and policy.

### C04.10 — Observed date and time

- **Behavior** — Let citizens record when they observed an issue separately from when the service receives the report.
- **Acceptance** — A valid observation time is retained in review. Invalid input can be corrected. An accepted report can display a different system-managed submission time without overwriting the observation.
- **Boundary** — Local parsing is frontend behavior. The authoritative submission timestamp comes from the reporting service.

### C04.11 — Photographic evidence

- **Behavior** — Let citizens attach and preview a photograph where the selected category supports it.
- **Acceptance** — An accepted image is visible in review and can be removed or replaced. An invalid file or failed upload identifies the affected attachment and offers recovery. The form requires a photo only when the applicable approved rule requires it.
- **Boundary** — Preview and local file validation are frontend behavior. Uploads and exact mandatory evidence rules depend on integration and policy.

### C04.12 — Additional photographs

- **Behavior** — Let citizens add and manage optional additional photos for the same report.
- **Acceptance** — Adding two supported images shows both in the draft. Removing one preserves the other and leaves it available in review.
- **Boundary** — File limits and upload constraints depend on the approved evidence policy and media contract.

### C04.13 — Local photo compression

- **Behavior** — Compress report photos on the device before upload when applicable.
- **Acceptance** — For a test photo that can be reduced under the configured settings, the prepared upload is smaller and previewable. If preparation fails, the affected photo displays an error and can be retried or replaced without losing other input.
- **Boundary** — Compression is local frontend behavior. Target sizes and quality settings depend on the approved evidence and media policy.

### C04.14 — Protect report evidence and identity

- **Behavior** — Apply evidence access rules and protect reporter identity throughout the reporting flow.
- **Acceptance** — A viewer without unredacted access receives no unprocessed evidence in the interface or service response. Once authorized privacy processing succeeds, that viewer can receive only the permitted version. Other citizens cannot see the reporter’s identity.
- **Boundary** — Mocks can demonstrate access states. Real anonymization and authorization require backend enforcement, including on data responses.

### C04.15 — Optional voice evidence

- **Behavior** — Let citizens optionally attach voice evidence to a report.
- **Acceptance** — With supported capture or attachment available, an added clip can be reviewed and removed. Denied permission or unavailable capture leaves regular reporting available.
- **Boundary** — Browser recording is local where supported. Audio constraints, privacy processing and upload behavior depend on approved policy and integration.

### C04.16 — Category-dependent description

- **Behavior** — Capture a report description according to the selected category’s rules.
- **Acceptance** — The review shows the entered description. A blank RW22 description blocks submission with field-level guidance. Other categories use approved rules without inheriting the RW22 rule.
- **Boundary** — Requiredness beyond RW22 remains open and must come from approved category rules.

### C04.17 — Recurrence information

- **Behavior** — Let citizens record whether the issue has been observed before wherever the form asks about recurrence.
- **Acceptance** — A supplied recurrence observation appears in review and is sent as reported. Where the response is unknown, the form does not infer recurrence from missing information.
- **Boundary** — Exact field options and category applicability remain subject to approved form rules.

### C04.18 — Traffic impact and obstruction

- **Behavior** — Ask about traffic impact and obstruction when relevant to the selected category.
- **Acceptance** — A configuration that enables traffic-impact fields shows the applicable questions and includes supplied answers in review. Switching to an inapplicable configuration excludes them from the submission.
- **Boundary** — Applicability and allowed values depend on approved category rules. Citizen answers are observations.

### C04.19 — Emergency and safe-reporting guidance

- **Behavior** — Provide appropriate safety guidance for urgent hazards and safe evidence collection.
- **Acceptance** — An urgent-hazard fixture shows that Roadwatch Ghana does not dispatch emergency assistance. The reporting flow advises stopping safely before reporting and avoids directing citizens into dangerous roads or unsafe photography. Any displayed emergency contact is verified before release.
- **Boundary** — Emergency guidance and any publishable contact details require verification and approval. This flow has no dispatch integration.

### C04.20 — Simulated pothole AI assessment

- **Behavior** — Show the simulated AI assessment in the pothole workflow while keeping other issues reportable for human review.
- **Acceptance** — A pothole assessment fixture is labelled simulated. An unavailable assessment leaves critical-hazard reporting available. Low confidence alone does not reject a report. AI confidence is distinct from physical severity and operational priority.
- **Boundary** — Production inference and any assessment thresholds remain open. Authorized personnel are responsible for verified assessments.

### C04.21 — Assessment feedback and evidence retake

- **Behavior** — Give citizens actionable AI feedback and a way to replace a pothole photo.
- **Acceptance** — When a fixture returns an evidence-quality concern, the citizen can replace that photo without losing other input. If retaking is unsafe or unavailable, the flow preserves the existing report path under applicable evidence rules.
- **Boundary** — Feedback uses mock responses during frontend development. Real feedback, thresholds and evidence policy are dependencies.

### C04.22 — Possible duplicate suggestions

- **Behavior** — Show authorized possible matches so the citizen can decide whether the physical issue is the same.
- **Acceptance** — An authorized candidate fixture shows enough permitted detail to compare the issue. A no-match or unavailable result allows reporting to continue. A nearby but distinct pothole remains separate, and suggestions never merge reports automatically.
- **Boundary** — The matching service should consider proximity, category, subtype, asset, evidence, active status and physical identity. Exact thresholds and real matching remain open.

### C04.23 — Confirm an existing incident

- **Behavior** — Let an eligible citizen confirm that an existing incident describes the same physical issue and contribute evidence.
- **Acceptance** — An accepted confirmation associates the submission with the selected incident and retains the original observations and evidence. Two confirmations by the same eligible reporter count once in unique confirmation metrics.
- **Boundary** — Eligibility, association and counting require services. Independent confirmations can inform priority under Batch 01 rules, which give critical safety precedence over volume.

### C04.24 — Different or uncertain incident match

- **Behavior** — Let citizens continue when a suggested issue is different or the match is uncertain.
- **Acceptance** — Choosing ‘different issue’ continues a separate report. Indicating uncertainty retains that response for review and lets the citizen proceed without recording a confirmation or merging issues.
- **Boundary** — The review and any later authorized association depend on backend workflows and must preserve report history.

### C04.25 — Save a report draft

- **Behavior** — Let citizens save an unfinished report for later editing.
- **Acceptance** — Saving a partially completed form and leaving the flow retains the fields and any locally supported evidence for that citizen. The saved item appears as a draft and carries no submission success or service reference.
- **Boundary** — Draft persistence can be local. Evidence retention and any cross-device persistence depend on the privacy and storage design.

### C04.26 — Recover a saved draft

- **Behavior** — Restore a saved report after an interruption or reload.
- **Acceptance** — Reopening a draft restores saved fields and recoverable evidence. If an attachment cannot be restored, the form identifies what is missing while keeping the rest editable.
- **Boundary** — Recovery can use local storage. Storage limits and retention policy remain open.

### C04.27 — Offline submission queue

- **Behavior** — Let citizens queue a prepared report locally when connectivity prevents submission.
- **Acceptance** — While offline, queueing retains the report and shows it as queued. On reconnect the item can be sent and is marked submitted only after service acceptance. A failed send remains recoverable.
- **Boundary** — The queue and its UI can work locally. Delivery, acknowledgement and duplicate-safe retry depend on the reporting service and agreed contract.

### C04.28 — Review before submission

- **Behavior** — Give citizens a review step for the active report data before they submit it.
- **Acceptance** — The review reflects applicable category, location, observation and evidence fields. The citizen can correct a field and return to the updated review. An applicable validation failure identifies the field before submission.
- **Boundary** — Local validation can be tested against approved rules or labeled fixtures. The backend performs authoritative validation.

### C04.29 — Confirm submission and show reference

- **Behavior** — Show submission success and the report reference when the reporting service accepts the report.
- **Acceptance** — An accepted response displays the returned reference and the successful submission state. Queued, failed and unconfirmed attempts display the corresponding state without claiming success.
- **Boundary** — Use a stateful mock service for development. The accepted submission, timestamp and reference come from the reporting service.

### C04.30 — Recover and retry a submission

- **Behavior** — Let citizens recover from a failed upload or a failed or uncertain report submission.
- **Acceptance** — A failure shows an actionable next step and retains entered data and recoverable evidence. Retry reuses the intended submission. An uncertain response stays unresolved until the service confirms an outcome, and retry must not create a second accepted report for the same attempt.
- **Boundary** — Local state recovery is frontend behavior. Safe retry and resolution of uncertain outcomes depend on the upload and reporting contracts.

## Decisions pending reconciliation

- Approve the proposed wording and acceptance criteria for all 64 identifiers.
- Reconcile the draft guest-map proposal with the approved informational-only public boundary. Approve public content and aggregate measures, privacy and legal text, and public contact channels.
- Confirm identity providers, security and recovery policies, optional citizen MFA factors, editable profile fields, export and deletion policy, and detailed citizen permissions.
- Confirm subtype identifiers, category field and evidence rules, approved geographic data, media constraints, evidence handling, and draft and queue storage and retention rules.
- Confirm citizen-facing status mappings, duplicate matching and eligibility policy, AI assessment policy, routing and submission contracts, and evidence and privacy integrations. Batch 01 leaves engineering thresholds, priority scoring and operational transition rules open.
- Verify emergency guidance and any emergency contact numbers before release.
