# Roadwatch Ghana — Design direction

**Approved direction · Execution pending final visual review · 16 December 2026 · A Neuvora Product**

[Desktop gallery](docs/design/index.html#desktop) · [Mobile gallery](docs/design/index.html#mobile) · [Proposed tokens](docs/design/tokens.css)

Open the gallery locally with JavaScript enabled. Each preview links to a full-size responsive study. Preview frames show the first 1100 px at desktop width or 910 px at phone width. The full studies scroll. Navigation between studies, disclosure, category selection and paired map selections support review. Other controls illustrate appearance only. All operational content is synthetic. No application routes, external services or user submissions are involved.

[Product scope](PRODUCT.md), [architecture](docs/architecture/overview.md) and the [decision register](docs/requirements/decision-register.md) govern this proposal. It leaves the [engineering foundation](docs/implementation/engineering-foundation.md) and its outstanding checks unchanged. This is the design recommendation for DEC26. It grants no product, route or implementation approval.

## A shared institutional identity

A resident notices a blocked drain. An officer receives several reports about it. An inspector needs to know which drain, and a reviewer needs to know who verified the repair. Use the **road name, current state and next safe action** as the thread through these views. Keep the distinctions between observation, assessment and resolution visible.

The product owner approved a monochrome institutional identity, the stacked Option C wordmark, restrained national accents and realistic editorial photography. This supersedes the green palette, [archived W](docs/design/archive/mark.svg), illustrated road and Source Sans 3 from `f0e0ded`. No decorative road animation. The exact typography, tokens and seven compositions below are proposed executions.

Use a recognisable Ghanaian setting on the public page. Move attention to tasks after sign-in. Give a citizen's next action and an officer's next decision equal care. Use alignment and weight to make them easy to find. Keep safety, scope, dates and limitations readable.

| Study        | What to judge                                                                                               |
| ------------ | ----------------------------------------------------------------------------------------------------------- |
| 01 Public    | Can someone identify the service, sign in and learn the safety boundary without seeing private activity?    |
| 02 Citizen   | Can Ama distinguish work in progress from a draft stored on this device?                                    |
| 03 Reporting | Can she recognise a drain, correct a location and add evidence safely? The three steps are illustrative.    |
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

Use live type in [study 07](docs/design/index.html?view=system). Set **Roadwatch** in carbon at weight 750, with **Ghana** beneath at 79% of its size, weight 660 and dark grey. Use −0.036em tracking above and −0.027em below. Align the left stems optically. Draw a 2 px minimum line just inside the width of Ghana, with equal red, gold and green segments. This line is decorative and never conveys status.

Use 23 px for the public signature, 21 px in the authority sidebar and 18–19 px in compact headers. Preserve both lines in navigation. Leave at least half the height of Ghana clear on all sides. Reverse the text to off-white and light grey on carbon. Keep a single-ink print variant without the accent. For favicon review try a single bold R at 16 and 32 px. No freestanding symbol or trademark clearance is implied.

## Colour, type and space

[Tokens](docs/design/tokens.css) are the sole proposed value source. Raw pigments and the neutral ramp feed semantic roles, then component aliases such as `--button-bg` and `--row-selected`. Carry this layering into scoped CSS variables and the existing Tailwind architecture after approval. Reference roles in components. Keep the photographic colour range separate from UI tokens.

- **Brand** uses carbon #111111 for actions and headings, graphite #292929 for hover, slate #71717A for control edges, ash #E4E4E7 for dividers, off-white #F7F7F8 for supporting areas and white #FFFFFF for primary surfaces. Secondary text uses #595960. Reserve colour for the signature and meaningful states or data. Use carbon canvas, #1C1C1E raised panels, #C2C2C9 secondary labels and light actions in dark mode. Respect system and user preferences. The specimen demonstrates the reversed identity only.
- **Interaction** uses default, hover and pressed action pairs. A selected surface also gets an inset rule and a check, label or current-state marker. Use a 3 px focus ring with 2 px contrasting separation. Substitute a surface halo over imagery. Thin rules only separate content. Essential boundaries use edge. Disabled controls retain legible text and explain unavailability.
- **Meaning** uses success with check, warning with caution sign, error with error text and information with a named cue. Severity always includes level and name from [the lifecycle](docs/workflows/incident-lifecycle.md), 1 Minor through 5 Critical. Unknown has its own neutral label. Priority uses a separate ordered field and violet emphasis, with override history. No invented ranks, weights or deadlines. Critical safety comes before volume.
- **Progress** pairs a calendar with scheduled, tools with in progress, a completion tick with repair completed, a clock with pending verification, a shield with resolution verified and text with closed. Retain all approved lifecycle names in operations. A completed repair still requires independent verification. Citizen summaries need mapping approval. Use separate chart and map palettes for data.

Representative ratios calculated from rendered tokens using relative luminance. The [WCAG 2.2 AA target](https://www.w3.org/TR/WCAG22/) is at least 4.5∶1 for normal text and 3∶1 for large text and essential non-text contrast.

| Pair                    | Light |  Dark |
| ----------------------- | ----: | ----: |
| Text / surface          | 18.88 | 15.89 |
| Muted / surface         |  6.95 |  9.60 |
| Button label / action   | 18.88 | 17.64 |
| Label / hover           | 14.55 | 14.88 |
| Label / pressed         | 11.48 | 10.66 |
| Focus / surface         |  6.64 |  8.81 |
| Control edge / surface  |  4.83 |  5.94 |
| Critical / selected row |  6.79 |  7.13 |

These checks cover solid pairs only. Recheck compositing, adjacent chart marks, map halos, focus visibility, high contrast, enlarged text and assistive technology on actual controls before claiming compliance.

### Typography

Use **Inter**, then Segoe UI, Arial and sans-serif. Source Sans 3 remains readable, but Inter's variable optical sizing gives the two-line wordmark more compact proportions and lets one file serve editorial display and dense numeric columns. Keep optical sizing automatic. Self-host with swap, reserve line boxes and preload only if measured useful. Use rem equivalents of these nominal pixel pairs and unitless leading. Allow wrapping before truncation. Use lining tabular figures for money, measures, times and identifiers, align decimals and right-align quantities.

| Use                 | Size / line    | Weight           | Tracking           |
| ------------------- | -------------- | ---------------- | ------------------ |
| Public display      | 28/30 to 82/85 | 600              | −0.047em           |
| Page heading        | 26/30 to 40/46 | 610              | −0.036em           |
| KPI                 | 30/36 to 52/62 | 580              | −0.042em           |
| Section / lead      | 19/24 or 20/29 | 610 or 400       | −0.034em or normal |
| Reading / form      | 16/24          | 400, 550 actions | normal             |
| Operational / table | 14/21          | 400, 610 labels  | −0.009em           |
| Caption / axis      | 12/18 to 13/20 | 400 or 520       | −0.01em            |

Default to en-GH, Africa/Accra and GHS. Externalise sentences, test expanded labels and check Ɛ ɛ Ɔ ɔ Ŋ ŋ Ƒ ƒ Ʋ ʋ and stacked tone marks in context with native readers before language release. Check shaping, fallback and clipping per language. No translation or full glyph coverage is presumed.

### Composition

Use the 4 px spacing scale, 8–12 px within controls, 16–24 px between related fields, 32–64 px between sections. Keep a flat page plane, 1 px divisions, 8 px controls and 10–12 px panels. Use shadow only for floating surfaces. Reserve circles for radio choices, avatars and loci.

| Width      | Grid and gutters             | Behaviour                                                                                                   |
| ---------- | ---------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Up to 740  | 4 columns, 16–20 px margins  | Single column, bottom citizen navigation, two KPI pairs, stacked incident rows and map with contextual list |
| 741–960    | 8 columns, 24 px margins     | Two citizen panes, compact navigation, full-width selected record before its table                          |
| 961–1200   | 12 columns, 28 px margins    | Collapsible navigation, side-by-side incident detail, aligned chart pair                                    |
| Above 1200 | 12 columns, 32–64 px margins | Persistent sidebar, aligned KPI strip and split chart, list and detail panes                                |

Cap public content at 1430 px, citizen workspace at 1160 px, prose at 68ch and reporting forms at 640 px. Operations can grow to 1600 px and maps can fill the viewport. Collapse by available content width. Keep skip link, header, landmarks, page heading and primary action in reading order. Avoid obscuring focus with sticky bars or the software keyboard.

Follow [information architecture](docs/architecture/information-architecture.md) and the [interface inventory](docs/requirements/interface-inventory.md). Citizen navigation keeps Overview, Explore, Report, My reports and Account in reach, with notifications above. The authority header keeps scope, freshness and account visible. Group permitted destinations in one sidebar. Inspectors and contractors get comfortable field controls, moderators get paired evidence and decisions, admins get explicit scope and change summaries. A detail view opens with identity, state and safe next action, then relevant evidence, history and secondary tabs. Preserve the originating query and scroll position. Use an inline pane for comparison, a drawer for brief context and a dedicated page for long tasks.

## Component contracts

Plan custom Neuvora components around native semantics and approved Radix primitives where useful. Compose controls into field, collection, shell and feedback patterns, then domain views. Keep service state in typed feature boundaries. Share keyboard behaviour, naming and tokens across the two authenticated experiences. Density belongs to the task.

Comfortable controls are 48 px high with 16 px insets. Use 44–52 px for a mobile next action and 36–40 px for compact pointer tools. Keep touch targets at least 44 × 44 px and avoid shrinking them for field staff. Every action needs an accessible name, visible keyboard focus, pressed feedback and an understandable busy or unavailable state. Include visible wording in the accessible name.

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

Use a 24-unit square with a 2-unit safe inset, 1.7-unit round strokes and joins. Centre optical mass against the label, snapping straight edges at small sizes. Use 16 px inline, 20 px navigation, 24 px category and 32 px instructional glyphs. Use the same action name everywhere. Hide decorative duplicates from speech. Never swap an action glyph for a different meaning by role.

[Specimen 07](docs/design/index.html?view=system) and [icon paths](docs/design/icons.js) follow [RW01–RW22](docs/requirements/reporting-taxonomy.md) in order. Short captions are recognition aids only. Test broken surface versus loose aggregate, grate versus water, barrier versus works and transport versus cycling with local readers. Always show a descriptive label. Require legibility review at actual size before export.

- Use concise onboarding guidance and a small relevant outline for true empty states. Use quiet skeletons for loading, text with checks or warnings for feedback. Missing, hidden and processing evidence each need a distinct labelled placeholder. Never substitute an illustration for proof.
- Use initials or a neutral silhouette for authorised accounts and text for organisations until marks are approved. No reporter avatars on public records. Use consented, licensed infrastructure images with capture context, accessible descriptions, provenance and safe redaction. Avoid sensitive coordinates, faces, plates and metadata in previews, exports and logs.
- Map geometry and review icons are original study drawings. The public photograph is credited below. No tile feed, third-party icon paths or partner artwork is embedded. Keep an asset record of creator, origin, rights, attribution, version and approved use.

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

- [Inter v4.1](https://github.com/rsms/inter/tree/v4.1/docs/font-files) supplies the locally hosted upright InterVariable.woff2. The [SIL OFL 1.1](docs/design/inter-license.txt) permits commercial embedding. Preserve the copyright and licence. Never sell the font on its own. No Apple font or runtime font service.
- [Circle the Wonderland](https://commons.wikimedia.org/wiki/File:Circle_the_Wonderland.jpg) by Goldenwabbit, 11 June 2023, shows Kwame Nkrumah Interchange in Accra. The [1920 px Wikimedia rendition](https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/Circle_the_Wonderland.jpg/1920px-Circle_the_Wonderland.jpg) is stored as `accra.jpg` with responsive display cropping. The photo and any adaptations of it are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Commercial use is permitted with attribution, licence link, indication of changes and ShareAlike on adaptations. Retain the credit when sharing the sheets. The photo provides context only and implies no partnership or deployment.
- [Lucide's licence](https://github.com/lucide-icons/lucide/blob/main/LICENSE) permits commercial use under ISC with MIT terms for Feather-derived work. Preserve both notices and verify the exact package version before distribution. No package added. These checks do not clear trademarks or future data rights.
- Chrome review covered every study at 320, 390, 768, 1024, 1280 and 1440 px. The critique led to looser headline and signature tracking, a full-width mobile reporting action, clearer menu separation, left-aligned search and taller compact touch controls. No document-level horizontal overflow appeared at the six widths. Recheck native readers, real evidence workflows, zoom, font coverage, cross-browser input, colour perception and long operational records before release. These studies cannot establish compliance.
- The two local, untracked review captures are `test-results/desktop-review.png` and `test-results/mobile-review.png`. For an individual full-size study, select its tile in either gallery. The phone and desktop previews share the same markup and reflow rules.

**Final visual checkpoint.** Review the execution of Option C, public photography and typography, citizen flow, operational density and responsive behaviour. The direction is approved. The final execution and production implementation still need sign-off under DEC26. Detailed routes, status mappings, geographic disclosure, data rights and metric policies remain with their existing owners.

After approval, sequence the work as follows.

1. Validate small mark exports, glyph coverage and accessible colour pairings. Translate approved values into the existing CSS and theme boundaries.
2. Build and test primitives, form feedback, shell navigation and density modes. Test keyboard, screen readers, forced colours, reduced motion, zoom, reflow and touch.
3. Exercise one citizen report and one scoped authority review with stateful mocks, including offline recovery and independent verification. Test composable tables before integrating chart and map adapters.
4. Validate data parity, privacy, performance and browser regressions before expanding to other modules. Keep real enforcement, evidence processing, AI, routing and institutional actions behind trusted integrations.

This milestone stops at review.
