# Citizen functional requirements

**Batch 02B status** — Complete citizen requirements draft, pending detailed product-owner approval. The Blueprint v1.0 baseline supplies the approved [module scopes and ID allocations](functional-requirements.md#citizen-modules). Batch 02B.1 drafted C01–C04 and its ID and title allocations are provisionally accepted. Batch 02B.2 adds proposed C05–C08 formulations. Detailed wording and acceptance criteria for all 127 entries remain pending approval.

| Module | Stable ID range | Drafted |
| --- | --- | ---: |
| Public website | `C01.01`–`C01.12` | 12 |
| Citizen authentication | `C02.01`–`C02.12` | 12 |
| Citizen workspace | `C03.01`–`C03.10` | 10 |
| Infrastructure reporting | `C04.01`–`C04.30` | 30 |
| Infrastructure exploration | `C05.01`–`C05.18` | 18 |
| Report management | `C06.01`–`C06.18` | 18 |
| Citizen engagement | `C07.01`–`C07.12` | 12 |
| Citizen settings and support | `C08.01`–`C08.15` | 15 |
| **Total** | | **127** |

The [product access rules](../../PRODUCT.md#experiences-and-access), [reporting taxonomy](reporting-taxonomy.md) and [incident lifecycle](../workflows/incident-lifecycle.md) govern these proposals. The informational public website sits alongside the two authenticated web experiences for citizens and authorities. Native mobile, phone OTP, passive dashcam and paid services are outside this batch.

All requirements describe planned behavior. Browser capabilities and eligible local operations can work locally during future implementation. Real identity, account operations, authorization, routing, evidence processing, duplicate detection, AI inference and submission depend on integrated services. Frontend development uses synthetic data and clearly identified stateful simulations for those service outcomes.

Both parts follow the [architecture’s accessibility and performance direction](../architecture/overview.md#approved-direction), including the WCAG 2.2 AA target, responsive controls and usable low-bandwidth alternatives. Place personal reporting activity, contribution history, report outcomes and relevant infrastructure trends where they support citizen decisions. Use concise summaries in settings and transactional forms. Published citizen views and their data responses exclude confidential authority analytics and other reporters’ personal information. Background driving alerts remain deferred.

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

## C05 — Infrastructure exploration

### C05.01 — Authenticated infrastructure map

- **Behavior** — Let authenticated citizens pan and zoom an interactive map of infrastructure incidents they are permitted to view.
- **Acceptance** — A signed-in citizen can change the visible area and see permitted incidents in that area. A guest opening the map is sent to sign-in, and the page and data responses disclose no protected incident data.
- **Boundary** — Map interaction is frontend behavior. Use scoped mock data during development. Production access and map data require integration. Tile provider selection remains open.

### C05.02 — Accessible incident list

- **Behavior** — Offer an accessible list for the same authorized exploration results shown on the map.
- **Acceptance** — With the same search, area and filters, the list displays the corresponding permitted incidents. A keyboard and screen-reader user can identify a result and open it without using the map.
- **Boundary** — Use the same scoped incident data and query contract as the map.

### C05.03 — Place and road-name search

- **Behavior** — Let citizens search the exploration view by geographic place or road name.
- **Acceptance** — Selecting a result for a known place or road updates the explored area and its incident results. A query with no match shows an empty state, and the citizen can revise or clear it.
- **Boundary** — Geographic search and road-name data require an approved provider or dataset. Fixtures can exercise queries in development.

### C05.04 — Discover nearby incidents

- **Behavior** — Show authorized incidents near a position the citizen selects or shares.
- **Acceptance** — A chosen position displays permitted nearby results or a clear empty state. If browser permission is denied or unavailable, manual location selection remains usable.
- **Boundary** — Browser location is local. Nearby search and its geographic scope depend on the exploration contract and location privacy rules.

### C05.05 — Filter by infrastructure category

- **Behavior** — Filter exploration results using categories from the approved reporting taxonomy.
- **Acceptance** — Selecting a category shows only matching incidents in the map and list. Clearing the selection restores the applicable results under the other active filters.
- **Boundary** — Use the registered category IDs. Production filtering uses the authorized exploration service.

### C05.06 — Filter by severity and status

- **Behavior** — Offer filters for permitted severity levels and citizen-visible operational statuses.
- **Acceptance** — A fixture with multiple severity levels and statuses returns only results matching the selected filters. The map and list agree. The filter choices and results omit restricted operational labels.
- **Boundary** — Use Batch 01 severity definitions. Citizen-visible status mappings and filtering permissions require approval.

### C05.07 — Marker clustering and zoom

- **Behavior** — Group nearby markers at suitable zoom levels and let citizens inspect the grouped incidents.
- **Acceptance** — Zooming towards a cluster separates or narrows its visible incidents. A cluster with coincident markers still lets the citizen reach its permitted incidents. Counts exclude incidents outside the active filters or access scope.
- **Boundary** — Clustering can be implemented in the frontend or provided by a service. Rendering and data scale requirements remain open.

### C05.08 — Incident map previews

- **Behavior** — Show a brief citizen-visible incident summary when a marker is selected.
- **Acceptance** — Selecting a permitted marker opens the matching incident preview and offers a way to open its detail. Closing the preview returns focus to a usable map control. The preview contains only authorized fields.
- **Boundary** — Preview content uses the access-scoped incident contract.

### C05.09 — Incident details

- **Behavior** — Show the authorized description, location, category and current progress of an incident.
- **Acceptance** — An authorized citizen can open an incident and see the relevant fields approved for citizens. An inaccessible incident reveals no restricted detail or whether it exists. The view identifies the incident as distinct from an individual submission or work order.
- **Boundary** — Field visibility and final status mappings depend on permissions and the incident service.

### C05.10 — Privacy-safe incident evidence

- **Behavior** — Show only evidence versions the citizen is authorized to view after the required privacy processing.
- **Acceptance** — A citizen without unredacted access receives only the permitted processed version. Pending or unavailable processing shows an appropriate evidence state without exposing originals, reporter identity or restricted metadata in the page or data response.
- **Boundary** — Mocks can demonstrate access states. Production privacy processing and file access must be enforced by the backend.

### C05.11 — Infrastructure hotspot visualization

- **Behavior** — Show hotspots using a named measure of authorized reports or incidents, with context for interpretation.
- **Acceptance** — The hotspot view identifies the measure, area, period and active filters and offers an accessible summary. A dense reporting area is described using the displayed measure, with no road-quality rating inferred from density.
- **Boundary** — Calculation and data quality depend on the analytics contract. Label simulated results and check fixture totals against known inputs.

### C05.12 — Map layer controls

- **Behavior** — Let citizens show or hide permitted exploration layers and understand what each displays.
- **Acceptance** — Toggling a layer updates the visible map and its legend. Keyboard controls can change the same setting. Layers outside the citizen’s permissions are absent from controls and data responses.
- **Boundary** — Display controls are frontend behavior. Layer data and permission checks depend on services.

### C05.13 — Explore road conditions

- **Behavior** — Let authenticated citizens inspect available condition information for an authorized road or area.
- **Acceptance** — The view labels observed, estimated and simulated condition data according to source and shows when relevant data is unavailable. Reporting density is not used as a direct road-quality measure. A guest receives no condition data.
- **Boundary** — Condition sources, methods, freshness and coverage depend on approved data contracts.

### C05.14 — Explore maintenance activity

- **Behavior** — Show citizen-visible maintenance activity for a selected authorized location.
- **Acceptance** — An authenticated citizen can see permitted activity and progress for the selected location. Guests and unauthorized requests receive no detailed maintenance data. The view omits internal work-order fields and authority notes.
- **Boundary** — Publication scope and operational status mappings depend on the maintenance service and approved permissions.

### C05.15 — Compare areas and time periods

- **Behavior** — Let citizens compare relevant infrastructure trends across permitted areas or periods using a common measure.
- **Acceptance** — A comparison identifies areas, periods, units, denominators where applicable and missing data. The result separates observed and simulated values and offers an accessible textual or tabular equivalent. Incompatible data is clearly identified and cannot yield a misleading comparison.
- **Boundary** — Metric definitions, eligibility and data provenance depend on the analytics service. Validate calculations against known fixtures.

### C05.16 — Share an authenticated incident link

- **Behavior** — Provide a stable incident link that preserves the authenticated access boundary.
- **Acceptance** — Following a shared link while signed out leads to sign-in and returns to the intended incident only if authorized. A signed-in user without access gets no protected incident data. The link and its guest preview disclose no confidential details.
- **Boundary** — Reuse C02.12 for return-to-action. The incident service must enforce access after sign-in.

### C05.17 — Low-bandwidth exploration

- **Behavior** — Let citizens search, filter and open permitted incidents without requiring map assets or evidence media to load first.
- **Acceptance** — With slow connectivity or data saving enabled, the accessible list and core controls remain usable. Map assets and media can be requested when needed, and switching views retains active search and filters.
- **Boundary** — Frontend loading and user preferences can be tested locally. Performance depends on agreed data limits and service behavior.

### C05.18 — Map states and recovery

- **Behavior** — Show clear loading, empty, error and recovery states during map exploration.
- **Acceptance** — Loading is announced accessibly. An empty result gives a way to change filters or area. A failed load offers retry or list access and preserves the last selected area and filters. Retry can recover when the fixture service responds.
- **Boundary** — Simulate request loading, empty results and recoverable map or data failures through fixtures.

## C06 — Report management

### C06.01 — Personal report register

- **Behavior** — Show an authorized citizen’s own reports and a concise summary of personal reporting activity and outcomes.
- **Acceptance** — The register displays the signed-in citizen’s reports and summary values that match the fixture records for the stated period. An empty account has a clear starting state. Other reporters’ records and confidential authority analytics are absent.
- **Boundary** — Report ownership, outcome definitions and source data depend on the reporting contract.

### C06.02 — Search personal reports

- **Behavior** — Let citizens search their own report register by report reference or supported report text.
- **Acceptance** — Searching for a known reference or supported text finds the matching owned report. A query with no match provides a clear reset option. Searching for another citizen’s reference yields no protected data.
- **Boundary** — Searchable fields depend on the reporting service and access policy.

### C06.03 — Filter the report register

- **Behavior** — Let citizens narrow their own reports by category, date range and citizen-visible status.
- **Acceptance** — Combined filters return only owned reports satisfying each selected condition. The date basis is shown. Clearing filters restores the available register.
- **Boundary** — The service supplies authorized results. Approved status mappings and supported date fields determine available choices.

### C06.04 — View report details

- **Behavior** — Let a citizen open their own submission and inspect its reference, observations, evidence and citizen-facing state.
- **Acceptance** — Opening an owned report shows the original submitted observations and available evidence with applicable access controls. An unowned report reveals no protected data. Associated incidents and work orders are distinct records.
- **Boundary** — Ownership and evidence access require service enforcement. Draft and queue entries retain their distinct local states.

### C06.05 — Citizen-facing status timeline

- **Behavior** — Show the chronological citizen-visible events for a report.
- **Acceptance** — A fixture with multiple events displays them in time order with readable labels. A request for information is visible when permitted. Confidential notes and restricted authority states are absent.
- **Boundary** — Exact event visibility and status mappings require approval. Use scoped fixtures until the timeline service is integrated.

### C06.06 — Associated incident information

- **Behavior** — Let citizens open permitted incident information from an associated report.
- **Acceptance** — When the service supplies an authorized association the report links to the matching incident. An unassociated report remains usable, and a restricted association reveals no protected incident or work-order details.
- **Boundary** — Association and permissions come from the backend. Preserve the original report independently of the incident.

### C06.07 — Submit additional evidence

- **Behavior** — Let citizens add evidence to a submitted report where the policy permits it.
- **Acceptance** — An eligible citizen can review and send new evidence. Accepted evidence appears alongside the existing submission history. A failed upload preserves the report and offers a retry, and ineligible actions are unavailable.
- **Boundary** — Eligibility, evidence rules, privacy processing and uploads depend on approved policies and integrated services.

### C06.08 — Request report withdrawal

- **Behavior** — Let citizens request withdrawal of their own report under the applicable policy.
- **Acceptance** — The interface identifies the report, asks for confirmation and shows the service-reported request state. Cancelling sends no request. A withdrawal does not automatically delete an incident supported by other reporters.
- **Boundary** — Approval, retention and audit rules remain open. The backend enforces withdrawal and incident integrity.

### C06.09 — Manage report drafts

- **Behavior** — Let citizens find, resume or discard their own saved drafts using the draft capabilities in C04.
- **Acceptance** — A saved draft opens for editing. Cancelling a discard leaves it in place, and confirming removes only the selected draft. Submitted reports and offline queue entries are unaffected.
- **Boundary** — Reuse C04.25 and C04.26. Local storage and any synchronization follow approved privacy and retention rules.

### C06.10 — Manage the offline queue

- **Behavior** — Let citizens inspect queued submissions, see delivery status and manage items awaiting transmission.
- **Acceptance** — While offline, the queue identifies pending items and never labels them submitted. The citizen can remove an unsent item after confirmation. A transmitted item follows the service outcome flow instead of being discarded as if unsent.
- **Boundary** — Reuse C04.27. Local queue controls are frontend behavior. Timing, delivery and conflict handling depend on queue and service contracts.

### C06.11 — Retry or recover a failed submission

- **Behavior** — Make the C04.30 recovery flow reachable from report management.
- **Acceptance** — A failed or uncertain attempt in the register or queue opens recovery with the preserved details. After a fixture accepts the retry, only one submission and reference are shown. If the outcome remains uncertain, the interface shows that state.
- **Boundary** — Reuse C04.30. Safe retries and authoritative outcome lookup require the reporting service.

### C06.12 — Confirm an issue is still present

- **Behavior** — Let an eligible citizen report that a known issue remains present and provide permitted supporting evidence.
- **Acceptance** — An accepted observation is linked to the incident. Repeated confirmations by the same eligible reporter count once in unique confirmation metrics. Citizen input alone does not change the incident to an open or closed state.
- **Boundary** — Eligibility, counting and audit history require an integrated service. Severity and priority follow Batch 01 rules.

### C06.13 — Report an issue that appears resolved

- **Behavior** — Let a citizen tell authorities that an issue appears resolved.
- **Acceptance** — A successful service response records the observation separately from the verified status. The incident stays in its current state unless an authorized decision changes it.
- **Boundary** — Independent authorized verification remains necessary for closure. The service handles review and the audit trail.

### C06.14 — Provide repair quality feedback

- **Behavior** — Let eligible citizens give feedback about the apparent quality of a repair.
- **Acceptance** — Feedback is associated with the intended incident and marked received only after acceptance. It can be available for review without exposing confidential notes or immediately reopening or closing the incident.
- **Boundary** — Eligibility and review routing depend on approved policy. Verification and disposition remain with authorized personnel.

### C06.15 — Request reassessment

- **Behavior** — Let eligible citizens request reassessment of an incident and explain why.
- **Acceptance** — A valid request shows its service-reported acknowledgement or failure and can be distinguished from an incident status change. Submitting a request does not automatically reopen or close the incident.
- **Boundary** — Reassessment eligibility, workflow and disposition are dependencies. Preserve independent authorized review.

### C06.16 — Appeal a moderation decision

- **Behavior** — Let a citizen submit an appeal for a moderation decision the service identifies as appealable.
- **Acceptance** — An eligible decision offers an appeal entry and displays the subsequent service response. An ineligible decision shows the approved explanation when available. An appeal does not itself reverse the original decision.
- **Boundary** — Appeal eligibility, deadlines, evidence rules, retention and status mappings require approval.

### C06.17 — Follow an existing incident

- **Behavior** — Let an authorized citizen follow a permitted incident from its detail view.
- **Acceptance** — Following an accessible incident adds it to the same tracking view used by C03.10. Repeating the action does not create duplicate entries. A restricted incident cannot be followed.
- **Boundary** — Reuse the existing follow capability. Persistence and authorization depend on the service.

### C06.18 — Manage followed incidents

- **Behavior** — Let citizens view their own followed incidents and stop following selected items.
- **Acceptance** — The list contains only the citizen’s accessible followed incidents. Unfollowing removes the chosen item without altering the incident or other follows. Loss of access removes restricted detail from view.
- **Boundary** — Persistence, permission changes and future update eligibility depend on the subscription service.

## C07 — Citizen engagement

### C07.01 — Notification centre

- **Behavior** — Give citizens an inbox for their own authorized notifications.
- **Acceptance** — The centre shows received notifications in order, communicates empty or unavailable states, and opens only authorized destinations. Notifications for another citizen are absent from the feed and data responses.
- **Boundary** — Use scoped fixtures until an authenticated notification service is available.

### C07.02 — Unread notification indicators

- **Behavior** — Show citizens when unread notifications are available.
- **Acceptance** — With unread items in a fixture, the notification entry point exposes the correct unread count visually and to assistive technology. A zero count clears the indicator.
- **Boundary** — The count must use authorized notification state. Persistent read state comes from the service.

### C07.03 — Report status notifications

- **Behavior** — Notify a citizen of eligible status changes to their own reports.
- **Acceptance** — An eligible fixture event shows the correct citizen-visible status and opens the associated report. Internal notes and restricted states remain absent. Ineligible events create no notification.
- **Boundary** — Reuse approved status mappings and notification eligibility rules when available.

### C07.04 — Requests for additional information

- **Behavior** — Surface authorized requests for more information and route the citizen to the response action.
- **Acceptance** — A permitted request identifies the relevant report and opens the correct action. A request that is unavailable or whose access has changed presents a useful state without disclosing restricted information.
- **Boundary** — Request eligibility, lifecycle and response delivery depend on backend contracts.

### C07.05 — Maintenance progress notifications

- **Behavior** — Notify citizens of eligible maintenance progress on incidents they are permitted to track.
- **Acceptance** — An approved maintenance event displays citizen-visible progress and links to the permitted activity. Restricted notes, resources and internal work-order details are absent.
- **Boundary** — Event eligibility and public-facing milestone mappings depend on maintenance and notification services.

### C07.06 — Followed incident updates

- **Behavior** — Deliver eligible updates for followed incidents while the citizen has access.
- **Acceptance** — A fixture update for a followed, permitted incident appears in the inbox. A new update for an unfollowed or restricted incident is excluded.
- **Boundary** — Subscription evaluation, current access and delivery require integrated services.

### C07.07 — Saved-location infrastructure alerts

- **Behavior** — Surface relevant alerts for the citizen’s enabled saved locations.
- **Acceptance** — An eligible fixture incident near an enabled location generates a permitted alert. A disabled or removed location produces no new alert. The alert reveals no private location data belonging to another citizen.
- **Boundary** — Matching rules and notification delivery require services. Background driving alerts remain deferred.

### C07.08 — Notification preferences

- **Behavior** — Let a citizen view and change supported notification categories and delivery channels.
- **Acceptance** — Saving a supported preference shows the accepted setting. A failed save preserves the last confirmed setting and offers recovery. Unavailable channels are identified as such.
- **Boundary** — Real push and external messaging delivery remain integration dependencies. Category rules and consent requirements need approval.

### C07.09 — Manage notification read state

- **Behavior** — Let a citizen mark a notification read or unread in the inbox.
- **Acceptance** — Changing one item updates its state and the unread indicator consistently. If persistence fails, the interface reconciles to the confirmed state and offers retry.
- **Boundary** — The UI can simulate this flow with stateful mocks. Service persistence is required for cross-device read state.

### C07.10 — Share an incident through supported channels

- **Behavior** — Let a citizen use a supported browser share action or copy an authenticated incident link.
- **Acceptance** — If sharing is available, the citizen can send the same protected link used in C05.16. If browser sharing is unavailable, copying the link remains available. The shared content contains no restricted preview, evidence or reporter identity.
- **Boundary** — Native browser share and clipboard capabilities can work locally. Authentication and access remain server-enforced, and direct external messaging delivery requires separate integration.

### C07.11 — Responsible contribution recognition

- **Behavior** — Recognize useful participation using authorized personal contribution information.
- **Acceptance** — A fixture with approved contributions displays recognition tied to useful actions, such as an eligible confirmation or accepted evidence. Repeated equivalent submissions alone do not increase recognition. Recognition grants no special moderation handling.
- **Boundary** — Recognition criteria remain open. No scoring formula, trust threshold or moderation bypass is approved here.

### C07.12 — Platform announcements

- **Behavior** — Show published announcements to the intended citizen audience.
- **Acceptance** — An active announcement for the citizen’s audience appears with its published content. An unpublished, expired or differently scoped fixture is excluded.
- **Boundary** — Publication lifecycle, audience selection and delivery require an approved content workflow and service.

## C08 — Citizen settings and support

### C08.01 — View profile information in settings

- **Behavior** — Show the current citizen profile in the settings area using the account capability from C02.08.
- **Acceptance** — The profile section displays the signed-in citizen’s approved fields. A loading or unavailable state does not show another user’s data or misleading values.
- **Boundary** — Reuse the account contract and its access restrictions.

### C08.02 — Open profile editing from settings

- **Behavior** — Let citizens access and return from the profile editor through settings.
- **Acceptance** — Choosing Edit opens the editor used by C02.08. An accepted update is reflected on return, and cancelling leaves the saved profile unchanged.
- **Boundary** — Reuse existing validation, persistence and profile field policy.

### C08.03 — Access account security settings

- **Behavior** — Surface the supported citizen security controls in settings.
- **Acceptance** — The account section displays the service-reported security state and links to supported actions such as the optional MFA flow in C02.09. An unavailable action is clearly identified.
- **Boundary** — Reuse the account security flows. Real enforcement remains with the identity service, and supported factors require approval.

### C08.04 — View and manage sessions in settings

- **Behavior** — Show authorized session information and provide access to supported session actions.
- **Acceptance** — Settings identifies the current session and lists other sessions when the service returns them. Selecting an available session action invokes the session capability and refreshes the display after the accepted response.
- **Boundary** — Reuse C02.07. Session metadata, revocation permissions and backend enforcement depend on the identity contract.

### C08.05 — Privacy preferences

- **Behavior** — Let citizens view and manage approved privacy choices.
- **Acceptance** — Available controls explain their scope and display the confirmed state after saving. A failed save shows the last confirmed state and offers recovery. Restricted choices are never presented as available.
- **Boundary** — Permitted controls, defaults, consent and enforcement depend on approved privacy policy and account services.

### C08.06 — Location permission preferences

- **Behavior** — Let citizens manage the site’s location-use preference and understand the browser’s permission state.
- **Acceptance** — Turning site location use off stops app-initiated location requests. If the browser denies permission, enabling the site preference still leaves GPS unavailable and manual location usable. Settings explains how to review browser permissions.
- **Boundary** — The browser controls permission. Site preferences govern app behavior only.

### C08.07 — Language preferences

- **Behavior** — Let citizens view and select supported interface languages using a localization-ready preference.
- **Acceptance** — A supported language changes available interface strings and applicable formatting. An unavailable language uses the agreed fallback and is clearly labelled if shown as planned. Future Ghanaian languages can use the same locale mechanism.
- **Boundary** — Approved language list, translations and fallback policy remain dependencies. Translation coverage is not implied.

### C08.08 — Light, dark and system appearance

- **Behavior** — Let citizens choose light mode, dark mode or the current system preference.
- **Acceptance** — The selected theme is applied and persists locally. In system mode, changing the device theme updates the interface. Controls remain readable and operable in each mode.
- **Boundary** — Theme selection and system preference detection are local frontend behavior.

### C08.09 — Text size and accessibility preferences

- **Behavior** — Let citizens adjust supported text presentation and accessibility options in settings.
- **Acceptance** — The selected text size or supported setting is reflected across the interface. At the largest supported setting, core actions and controls remain reachable by keyboard and usable on a narrow viewport.
- **Boundary** — Apply supported changes locally. Exact options remain subject to accessibility design review.

### C08.10 — Reduced-motion preferences

- **Behavior** — Respect reduced-motion needs and let citizens request less motion in the interface.
- **Acceptance** — When the system requests reduced motion or the citizen enables the site’s reduced-motion option, nonessential movement is suppressed and controls still communicate status and allow the same actions.
- **Boundary** — Local browser settings and app preferences control presentation.

### C08.11 — Data-saving preferences

- **Behavior** — Let citizens reduce automatic media and map loading while keeping core journeys usable.
- **Acceptance** — When data saving is on, the site defers nonessential media and map assets while core forms, lists and their status information remain available. A citizen can request deferred content intentionally.
- **Boundary** — Local settings control frontend loading. Payload sizing and performance goals depend on service contracts.

### C08.12 — Offline storage and queue preferences

- **Behavior** — Let citizens view and manage available local storage and offline queue preferences.
- **Acceptance** — Settings shows whether offline storage is available and links to C06.10 for individual pending items. Changing a supported preference explains its effect and preserves pending submissions unless the citizen explicitly confirms a permitted removal.
- **Boundary** — Storage controls can work locally. Approved retention, storage limits and queue conflict behavior are dependencies.

### C08.13 — Help and support access

- **Behavior** — Give citizens a settings entry point for help and approved support channels.
- **Acceptance** — From settings, the citizen can open relevant help without losing the current session. If a support channel is unavailable, the interface displays the available help or guidance. Support links disclose no private report data by default.
- **Boundary** — Support content and contact routes require approval. Message delivery, if offered, requires integration.

### C08.14 — Access personal data export

- **Behavior** — Give citizens a settings entry point for the account export capability in C02.11.
- **Acceptance** — Selecting export opens the existing request flow and shows its authorized service state. The settings interface reports completion only when the real service confirms availability, or shows a labelled simulated state during development.
- **Boundary** — Reuse the account export workflow. Real export requires a backend service and approved identity and data policies.

### C08.15 — Access account deletion

- **Behavior** — Give citizens a settings entry point for the account deletion capability in C02.10.
- **Acceptance** — Selecting deletion opens the existing request flow with the approved consequences and confirmation options. Closing or cancelling it leaves the account unchanged. Any displayed completion reflects the service outcome or an explicitly labelled simulation.
- **Boundary** — Reuse the account deletion workflow. Real deletion and retention enforcement require backend integration and approved policy.

## Decisions pending reconciliation

- Approve the proposed wording and acceptance criteria for all 127 identifiers.
- Reconcile the draft guest-map proposal with the approved informational-only public boundary. Approve public content and aggregate measures, privacy and legal text, and public contact channels.
- Confirm identity providers, security and recovery policies, optional citizen MFA factors, editable profile fields, export and deletion policy, and detailed citizen permissions.
- Confirm subtype identifiers, category field and evidence rules, approved geographic data, media constraints, evidence handling, and draft and queue storage and retention rules.
- Confirm citizen-facing status mappings, duplicate matching and eligibility policy, AI assessment policy, routing and submission contracts, and evidence and privacy integrations. Batch 01 leaves engineering thresholds, priority scoring and operational transition rules open.
- Verify emergency guidance and any emergency contact numbers before release.
- Confirm map data and tile providers, layer and geographic search coverage, incident and maintenance field visibility, condition provenance, and citizen analytics measures, periods and denominators. Provider selection and paid services remain outside this batch.
- Confirm withdrawal, reassessment and appeal policy including applicability, deadlines, audit and retention. Confirm notification channels, consent, alert relevance, recognition criteria, supported settings, localization and support delivery.
