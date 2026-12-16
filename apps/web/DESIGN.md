# Roadwatch Ghana — Design direction

**Proposed for product-owner review · 16 December 2026 · A Neuvora Product**

[Open the seven studies locally](docs/design/index.html) · [Proposed tokens](docs/design/tokens.css) · [Symbol study](docs/design/mark.svg)

Open the HTML file directly in a current browser with JavaScript enabled. Select a title for the full-size artboard, then **All studies** to return. Pan on small screens. The gallery is responsive. Its screens are fixed studies of composition, with static controls and synthetic content. None of these files belongs in an application route.

[Product scope](PRODUCT.md), [architecture](docs/architecture/overview.md) and the [decision register](docs/requirements/decision-register.md) govern this proposal. It leaves the [engineering foundation](docs/implementation/engineering-foundation.md) and its outstanding checks unchanged. This is the design recommendation for DEC26. It grants no product, route or implementation approval.

## Follow the road

A resident notices a blocked drain. An officer receives several reports about it. An inspector needs to know which drain, and a reviewer needs to know who verified the repair. Use the **road name, current state and next safe action** as the thread through these views. Keep the distinctions between observation, assessment and resolution visible.

Aim for reassurance at first contact and precision during a shift. Take visual cues from the road itself. An open bend, a short painted line and the contrast of red earth against vegetation carry more local meaning than a crest. The illustrated minibus and hillside town give the public site warmth. In operations the same green, lettering and directional stroke become a stable navigation edge and selected row. Reserve the large illustration for places where it can aid orientation. Keep it away from evidence and operational data.

| Study        | What to judge                                                                                               |
| ------------ | ----------------------------------------------------------------------------------------------------------- |
| 01 Public    | Can someone identify the service, sign in and learn the safety boundary without seeing private activity?    |
| 02 Citizen   | Can Ama distinguish work in progress from a draft stored on this device?                                    |
| 03 Reporting | Can she search in everyday terms, recognise a drain, save and continue safely? Four steps are illustrative. |
| 04 Executive | Can an oversight lead distinguish incoming volume from the current backlog and reach urgent cases?          |
| 05 Incidents | Can an officer keep place in the queue while reviewing severity, priority, associated reports and activity? |
| 06 Geography | Can an inspector identify the same incident in either representation and see location uncertainty?          |
| 07 Specimen  | Do the wordmark, focus treatment, numbers and 22 category drawings read together at natural size?           |

### Trust and voice

- Always use **Roadwatch Ghana**. Use **A Neuvora Product** in the public footer, about view and quiet shell footer. Never put it in the primary action or shrink it into a favicon. No state seals, partner marks or implied government authority.
- Speak directly and without blame. Citizen copy starts with an observation (“What did you see?”). Use sentence case and concrete verbs. Authority copy names the record and consequence (“Transfer incident”, “Verify repair”). Pair references with readable names. Reserve “verified” for an authorised assessment. Keep report, incident, asset and work order distinct.
- Give an outcome and a next step. “Saved on this device. Reconnect to send.” becomes “Report received” with a reference only after service acceptance. Explain why a photo is requested. Never ask someone to drive, enter traffic or approach danger for evidence. Separate emergency guidance from reporting and verify any emergency number before publication.
- Follow DEC13. Guests see information and only approved aggregates. Require authentication for individual incidents, maps and detailed maintenance. Show authorised organisation, jurisdiction and record scope. Omit sensitive notes and identity from citizen updates. Frontend visibility and mock roles cannot enforce access.

### Identity construction

[Two strokes](docs/design/mark.svg) form a forward-leaning W. The negative space reads as a lane. The detached clay terminal marks a moment of observation along a continuous journey. Pair the symbol with Source Sans 3 bold in title case, optically tight at −0.045em. Keep Ghana on the same baseline. Allow a gap of a quarter of the mark height and half its height clear on each side of the lockup.

Use the horizontal signature from 176 px wide on light paper or white. Reverse the complete silhouette to white on forest. For single-ink printing use solid black, preserving the lane and gap. Compact spaces take the symbol with the full accessible name. For 16–20 px favicons test a simplified solid W with the terminal joined. At 24 px and up retain the separation. Centre a white mark within the inner two thirds of a forest app tile, allowing platform masking. Optical exports, user recognition and trademark clearance remain open.

## Colour, type and space

[Tokens](docs/design/tokens.css) are the sole proposed value source. Raw pigments and the neutral ramp feed semantic roles, then component aliases such as `--button-bg` and `--row-selected`. Carry this layering into scoped CSS variables and the existing Tailwind architecture after approval. Reference roles in components. Illustration pigments are local to the artwork.

- **Brand** uses pine for action, forest for navigation, paper for storytelling, paint for a directional accent and clay for the mark. Use white work surfaces over a quiet canvas. Dark mode raises surfaces one neutral step, lightens interactive ink and keeps text dark on bright actions. Respect the appearance preference and system default. The specimen shows reverse identity, not a complete dark screen.
- **Interaction** uses default, hover and pressed action pairs. A selected surface also gets an inset rule and a check, label or current-state marker. Use a 3 px focus ring with 2 px contrasting separation. Substitute a surface halo over imagery. Thin rules only separate content. Essential boundaries use edge. Disabled controls retain legible text and explain unavailability.
- **Meaning** uses success with check, warning with caution sign, error with error text and information with a named cue. Severity always includes level and name from [the lifecycle](docs/workflows/incident-lifecycle.md), 1 Minor through 5 Critical. Unknown has its own neutral label. Priority uses a separate ordered field and violet emphasis, with override history. No invented ranks, weights or deadlines. Critical safety comes before volume.
- **Progress** pairs a calendar with scheduled, tools with in progress, a completion tick with repair completed, a clock with pending verification, a shield with resolution verified and text with closed. Retain all approved lifecycle names in operations. A completed repair still requires independent verification. Citizen summaries need mapping approval. Use separate chart and map palettes for data.

Representative ratios calculated from rendered tokens using relative luminance. The [WCAG 2.2 AA target](https://www.w3.org/TR/WCAG22/) is at least 4.5∶1 for normal text and 3∶1 for large text and essential non-text contrast.

| Pair                    | Light |  Dark |
| ----------------------- | ----: | ----: |
| Text / surface          | 14.44 | 13.42 |
| Muted / surface         |  6.02 |  8.21 |
| Button label / action   |  6.94 | 11.18 |
| Label / hover           |  8.94 | 13.23 |
| Label / pressed         | 12.26 |  8.69 |
| Focus / surface         |  6.64 |  9.20 |
| Control edge / surface  |  4.36 |  5.16 |
| Critical / selected row |  6.72 |  4.89 |

Paint on forest gives 8.28∶1 and pine on paper 6.49∶1. These checks cover solid pairs only. Recheck compositing, adjacent chart marks, map halos, focus visibility, high contrast, enlarged text and assistive technology on actual controls before claiming compliance.

### Typography

Use **Source Sans 3**, then Segoe UI, Arial and sans-serif. Its open shapes suit street names and compact columns. A single upright variable file serves editorial and operational views. Self-host with swap, reserve line boxes and preload only if measured useful. Use rem equivalents of these nominal pixel pairs and unitless leading. Allow wrapping before truncation. Use lining tabular figures for money, measures, times and identifiers, align decimals and right-align quantities.

| Use                         | Size / line    | Weight           | Tracking          |
| --------------------------- | -------------- | ---------------- | ----------------- |
| Public display              | 40/44 to 74/74 | 700              | −0.05em           |
| Page heading                | 30/34 to 34/38 | 700              | −0.035em          |
| KPI                         | 32/38 to 42/52 | 700              | −0.04em           |
| Section / lead              | 21/28 or 22/30 | 650 or 400       | −0.02em or normal |
| Reading / form              | 17/24 or 18/26 | 400, 650 actions | normal            |
| Operational / table         | 16/22 or 15/21 | 400, 600 labels  | normal            |
| Caption / axis              | 14/20          | 400 or 600       | normal            |
| Short navigation group only | 12/16          | 650              | 0.10em            |

Default to en-GH, Africa/Accra and GHS. Externalise sentences, test expanded labels and check Ɛ ɛ Ɔ ɔ Ŋ ŋ Ƒ ƒ Ʋ ʋ and stacked tone marks in context with native readers before language release. Check shaping, fallback and clipping per language. No translation or full glyph coverage is presumed.

### Composition

Use the 4 px spacing scale, 8–12 px within controls, 16–24 px between related fields, 32–64 px between sections. Keep a flat page plane, 1 px divisions, 6 px controls and 10 px panels. Use shadow only for floating surfaces. Reserve circles for radio choices, avatars and loci.

| Width       | Grid and gutters                         | Behaviour                                                                                                         |
| ----------- | ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Below 640   | 4 columns, 16 px margins, 12 px gaps     | Single reading order, labelled bottom navigation, full-width tasks and list-first geography                       |
| 640–959     | 8 columns, 24 px margins, 16 px gaps     | Paired short fields, toolbar overflow, authority drawer and one detail pane                                       |
| 960–1279    | 12 columns, 28 px margins, 20 px gaps    | 214 px sidebar where content fits, collapsible to labelled menu, secondary panel only with sufficient table width |
| 1280 and up | 12 columns, 32–64 px margins, 24 px gaps | 240 px sidebar, persistent 320–400 px context, charts aligned to shared rows                                      |

Cap public content at 1200 px, citizen workspace at 1040 px, prose at 68ch and reporting forms at 640 px. Operations can grow to 1600 px and maps can fill the viewport. Collapse by available content width. Keep skip link, header, landmarks, page heading and primary action in reading order. Avoid obscuring focus with sticky bars or the software keyboard.

Follow [information architecture](docs/architecture/information-architecture.md) and the [interface inventory](docs/requirements/interface-inventory.md). Citizen navigation keeps Overview, Explore, Report, My reports and Account in reach, with notifications above. The authority header keeps scope, freshness and account visible. Group permitted destinations in one sidebar. Inspectors and contractors get comfortable field controls, moderators get paired evidence and decisions, admins get explicit scope and change summaries. A detail view opens with identity, state and safe next action, then relevant evidence, history and secondary tabs. Preserve the originating query and scroll position. Use an inline pane for comparison, a drawer for brief context and a dedicated page for long tasks.

## Component contracts

Plan custom Neuvora components around native semantics and approved Radix primitives where useful. Compose controls into field, collection, shell and feedback patterns, then domain views. Keep service state in typed feature boundaries. Share keyboard behaviour, naming and tokens across the two authenticated experiences. Density belongs to the task.

Comfortable controls are 48 px high with 16 px insets. Use 52 px for a mobile next action and 36–40 px for compact pointer tools. Keep touch targets at least 44 × 44 px and avoid shrinking them for field staff. Every action needs an accessible name, visible keyboard focus, pressed feedback and an understandable busy or unavailable state. Include visible wording in the accessible name.

| Family                         | Anatomy and behaviour to implement after approval                                                                                                                                                                                                                                                                                                                                         |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Buttons, icon buttons, links   | One filled primary per task, outline secondary, quiet inline and destructive with explicit consequence. Verb and optional leading glyph. Square icon tools get a name and hint. Underline inline destination links. During submission keep width, announce progress and block repeat activation.                                                                                          |
| Inputs and textareas           | Persistent label, requirement, entry, hint and associated error. Support read-only, invalid and restored states. Let multiline evidence descriptions grow. Preserve pasted values. Use suitable keyboards and autocomplete.                                                                                                                                                               |
| Select and combobox            | Native short list first. Searchable long lists show input, options, count, selection and no matches. Support arrows, Enter, Escape and spoken active option. Expose categories progressively, keep all 22 reachable and require description and review for RW22.                                                                                                                          |
| Checkbox, radio, switch        | Clickable label around a 20 px mark. Use fieldset and legend for multi or single choice, mixed state for partial selection. Switch only for immediate settings with explicit state. Announce failed saves and restore the previous value.                                                                                                                                                 |
| Date and time                  | Label observed time separately from submission time. Offer typed and picker entry, example format, clear, local timezone and inline range errors. Keyboard access to calendar and manual path.                                                                                                                                                                                            |
| Search, filters and validation | Search, clear, visible applied scope, result count and reset. Keep tablet filters in a drawer with Apply. Preserve input and focus on updates. Validate after interaction, connect errors to fields and focus a linked summary on failed submit.                                                                                                                                          |
| Navigation, tabs, breadcrumbs  | Label regions and current location. Links for routes, arrow-key tabs for related panels, ordered ancestors for deep records. Use manual activation for expensive tabs. Restore focus on return.                                                                                                                                                                                           |
| Dialogs and drawers            | Title, consequence, explicit action and cancel. Centre short decisions up to 480 px. Use a side drawer or full-height phone sheet for temporary tasks. Modal surfaces contain focus, support Escape and return focus. Protect unsaved work. A persistent panel stays nonmodal.                                                                                                            |
| Menus, popovers and tooltips   | Anchored trigger with expanded state. Menus use arrow keys for commands. Popovers contain lightweight controls in tab order. Hints appear on focus and hover, remain reachable and dismiss on Escape. Never hide essential guidance in a hint.                                                                                                                                            |
| Tables and pagination          | Caption, sortable headers with announced order, clear selection, scoped row actions, range, previous and next. Use 40 px single-line or 56 px two-line rows and 64 px touch rows. Preserve selection by stable ID. On narrow screens prioritise key columns with accessible detail or labelled horizontal scrolling. Page first, virtualise only after keyboard and reading-order checks. |
| Status and notifications       | Text and glyph first. Use inline persistent action for failures, polite status for saves, urgent announcement only for immediate danger. Notification centre keeps unread state, time, scope and destination. Never rely on a disappearing toast.                                                                                                                                         |
| Evidence uploads               | Labelled picker, safe capture alternative, preview, filename, privacy state and remove. Per-file progress, cancel and retry preserve the draft. Distinguish local, uploading, processing, failed and accepted. Reveal only permitted redacted evidence.                                                                                                                                   |
| Progress, stepper and timeline | Determinate value when known, otherwise a named busy state. Numbered steps name the current task and allow safe backtracking. Ordered history records actor role where allowed, timestamp, state and corrections. Distinguish skipped and pending steps.                                                                                                                                  |
| KPI, chart and map controls    | Scope, descriptive heading, value and unit, time, coverage and source, then insight and drilldown. Offer table or list, named zoom and reset, layer state, keyboard equivalents and adjacent legend. Keep access restrictions on every alternative.                                                                                                                                       |
| Loading, empty and failure     | Shape skeletons to content and hide them from assistive technology. Announce loading once. Distinguish first use with a safe next step, no matches with clear filters, partial results with coverage, and failure with retry. A restricted view gives a safe explanation without confirming hidden records.                                                                               |
| Offline and conflict           | Persistent connection notice and per-item status. Local draft, queued, syncing, failed, conflicted and service accepted remain distinct. Keep input on retry, let users compare revisions and resolve conflicts explicitly. Trusted services must enforce idempotency and concurrency.                                                                                                    |

### Icons and assets

Prefer **Lucide React** for general tools. Its open outlines, current-colour sizing and modest corners fit forms and dense rows. The architecture lists no second general library. A fully custom general set would duplicate common actions and add maintenance. Reserve original drawings for the infrastructure vocabulary that general libraries cannot reliably distinguish.

Use a 24-unit square with a 2-unit safe inset, approximately 2-unit round strokes and joins. Centre optical mass against the label, snapping straight edges at small sizes. Use 16 px inline, 20 px navigation, 24 px category and 32 px instructional glyphs. Use the same action name everywhere. Hide decorative duplicates from speech. Never swap an action glyph for a different meaning by role.

[Specimen 07](docs/design/index.html#system) and [icon paths](docs/design/icons.js) follow [RW01–RW22](docs/requirements/reporting-taxonomy.md) in order. Short captions are recognition aids only. Test broken surface versus loose aggregate, grate versus water, barrier versus works and transport versus cycling with local readers. Always show a descriptive label. Require legibility review at actual size before export.

- Use a cropped landscape for onboarding and a small relevant outline for true empty states. Use quiet skeletons for loading, text with checks or warnings for feedback. Missing, hidden and processing evidence each need a distinct labelled placeholder. Never substitute an illustration for proof.
- Use initials or a neutral silhouette for authorised accounts and text for organisations until marks are approved. No reporter avatars on public records. Use consented, licensed infrastructure images with capture context, accessible descriptions, provenance and safe redaction. Avoid sensitive coordinates, faces, plates and metadata in previews, exports and logs.
- The mark, [landscape](docs/design/road.svg), map geometry and review glyphs were drawn for this proposal. No tile feed, photo library, third-party icon paths or partner artwork is embedded. Before release record creator, origin, rights, attribution, permitted edits, version and approval per asset.

### Motion

CSS first. Give presses and small feedback 100 ms, disclosure and anchored popovers 160 ms, dialogs and drawers up to 220 ms. Use the token entry curve for arrival and the shorter exit curve for dismissal. Preserve scroll on navigation, move focus immediately to the task heading on progression and keep validation still. No route-wide slides. Avoid continuous shimmer. Use a labelled progress state. Only interpolate comparable chart updates over 160 ms. Keep critical changes immediate. Pan maps on request with a short settle and no automatic fly-through. Under reduced motion remove travel, interpolation, smooth scrolling and decorative loops, retain status text and immediate focus. No additional motion dependency.

## Seeing the work

Use [analytics guidance](docs/analytics/analytics-and-intelligence.md) and the [39 draft metrics](docs/analytics/metric-catalogue.md) without altering their definitions or closing their dependencies. The review gallery uses static drawings. Future implementations use Apache ECharts and MapLibre GL JS behind the approved feature boundaries. Design guidance included manual consultation of the pinned OpenAI dashboard and cartographic references at revision `89a096c0a8e28ea159dac28ce1d2313b2045a5fa`.

### Analytics

- Present a scoped question, a short KPI row, linked charts and an actionable record list. Study 04 shows 343 accepted submissions (MET01) and 194 canonical incidents created (MET02) over seven days, then 286 active incidents at a point in time (MET04). Median current-cycle age uses 280 dated cycles, leaving six missing (MET05). The severity bars total 286 including 12 unknown (MET06). Keep priority separate. Active-state eligibility, merge version and valid timestamps still matter.
- Compare matched periods and populations only. Show baseline dates, absolute difference, denominator and unit. Suppress relative change on zero or unknown bases. Use a linear time axis and unsmoothed solid or dashed lines with real gaps. Start magnitude bars at zero. Use aligned horizontal bars for categories, labelled bins for distributions, common-scale small multiples for regions. Avoid dual axes and adding stock snapshots.
- Map series to stable categorical tokens, then combine labels, dashes, symbols or patterns. Sequential ramps express ordered amounts with explicit bounds. Avoid default palettes and silent aggregation. Offer a keyboard-accessible legend, persistent selections, focus and touch equivalents to hover, and a captioned data table with exact values and source. State freshness, coverage, missing values and uncertainty in the view and export. Missing is never zero.
- Label simulations at view and export level. Distinguish observed records, patterned estimates, forecasts with horizon and uncertainty band, and separately labelled recommendations subject to human judgement. Never render model confidence as physical severity.
- Carry scope, dates and permissions through filters and drilldown. Disclose exclusions, preserve query state on return and permit reset. On small screens stack comparisons, reduce tick frequency and switch to table before labels collide. Retain underlying data. Recheck theme contrast and large-data rendering with representative fixtures.

### Geography

- Quiet land, blocks, water and parks sit below cased roads, dashed labelled boundaries and legible street names. Keep attribution visible above sheets and controls. Verify rights, source quality, coordinate precision, date and boundary authority before using any dataset. No provider, authoritative coverage or offline caching rights are assumed.
- At overview zoom, cluster by visible incident count and disclose inclusion and urgent content. Zoom or list members on activation. Never infer duplicate identity from proximity. At street scale, pair numbered, severity-coloured markers with named list entries and category icons. Use a category glyph at close zoom where space permits. Distinguish assets with outlined squares. A selected feature gets a contrasting double ring and matching row. A dashed uncertainty circle needs a textual accuracy explanation. Avoid false precision.
- Keep assessed road condition on labelled segments with ordered steps, line patterns and unknown coverage. Separate the heat layer for reporting density with unit, period, radius and scale. Participation does not measure road condition. Only shade jurisdictions with comparable normalised measures and explicit denominators. Keep unobserved areas visibly distinct.
- Group layers, legend, zoom, locate and reset. Show active scope and offer explicit area search after panning. Synchronise selection by stable ID in both directions, retain focus and avoid recentering loops. On phones use a list toggle and adjustable sheet with named expand and collapse buttons. Provide address search, manual position correction and a full keyboard-operable list and detail path without map gestures or GPS. Location denial must be recoverable.

## Rights, review and handoff

- [Adobe Source Sans 3 release](https://github.com/adobe-fonts/source-sans/tree/6ff242b93a9b863cbe55a27630e0d2d26bcc11de) provides the unmodified upright variable WOFF2 from `WOFF2/VF/SourceSans3VF-Upright.ttf.woff2`. The [included SIL OFL 1.1](docs/design/LICENSE.md) permits commercial embedding. Preserve the licence and notices, respect the reserved name Source, and never sell the font by itself. Only the review uses this local copy.
- [Lucide's licence](https://github.com/lucide-icons/lucide/blob/main/LICENSE) permits commercial use under ISC with MIT terms for Feather-derived work. Preserve both notices and verify the exact package version before distribution. No package added. These checks do not clear trademarks or future data rights.
- Browser review covered the seven studies, title links, synthetic counts and fit of the overview at 320, 390, 768, 1024 and 1440 px. The critique led to clearer separation of the greeting from the landscape, corrected street labels and full-size phone views. Dense tables and map symbols still need task testing. The reviewed palette and artwork do not establish accessibility compliance or responsive application behaviour.

**One product-owner checkpoint.** Approve or request changes to the direction as a whole, including the W and endorsement, editorial illustration, type and theme tokens, citizen and operational densities, Lucide and category sketches, and chart and map conventions. Record the decision against DEC26. Keep detailed routes, status mappings, geographic disclosure, data rights and metric policies with their existing owners.

After approval, sequence the work as follows.

1. Validate small mark exports, glyph coverage and accessible colour pairings. Translate approved values into the existing CSS and theme boundaries.
2. Build and test primitives, form feedback, shell navigation and density modes. Test keyboard, screen readers, forced colours, reduced motion, zoom, reflow and touch.
3. Exercise one citizen report and one scoped authority review with stateful mocks, including offline recovery and independent verification. Test composable tables before integrating chart and map adapters.
4. Validate data parity, privacy, performance and browser regressions before expanding to other modules. Keep real enforcement, evidence processing, AI, routing and institutional actions behind trusted integrations.

This milestone stops at review.
