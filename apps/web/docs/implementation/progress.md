# Roadwatch Ghana implementation progress

**Current milestone · 18 December 2026** — [Authority workflows and supporting photography](authority.md) are available for development review. The scope record identifies exercised paths, partial functionality and service-dependent decisions. The advanced intelligence centre and full release QA remain separate work.

The [citizen application](citizen.md) has eight protected routes for development review. Reporting, local recovery, history, exploration, notifications and account actions use synthetic services. Live delivery, authorization and real incident data remain unavailable.

[Public information and account entry](public-authentication.md) provides ten public pages and ten citizen and authority identity routes. Contact delivery and identity operations are development simulations. Production shows service availability and collects no credentials or enquiries.

The [engineering foundation](engineering-foundation.md) extends specification baseline a0cd0ca. See [module ownership and service boundaries](../architecture/engineering-foundation.md) and [local verification](../../README.md#local-development). The product owner approved Institutional Precision at `284e248`. The [production design-system foundation](design-system.md) now provides shared tokens, controls, scoped shells and a development-only catalogue. Detailed specifications and policies remain subject to the [decision register](../requirements/decision-register.md).

The frontend foundation is being integrated under `apps/web/` in the shared repository. The approved workflow uses feature branches from `production`, pull requests into `production` for integration testing, then reviewed pull requests into `main`.

The remote `PLAN.md` is a draft and proposes guest access to an incident map. The approved [product definition](../../PRODUCT.md) restricts guest access to incident maps, individual records and operational maintenance information. This discrepancy needs a team decision before implementation. Neither document is silently superseded here.

## Specification history through a0cd0ca

- Consolidated milestone 07: [traceability](../requirements/traceability-and-reconciliation.md) accounts for 380 baseline requirements, 63 extensions, 22 categories, 15 roles, 115 preserved permissions, 32 preserved access scenarios, 59 journeys, 479 interfaces and 39 metrics. All 29 original reconciliation topics are retained in the 30-item [decision register](../requirements/decision-register.md); F1–F60 source details remain unavailable. The [readiness summary](readiness.md) recommends module architecture and foundation implementation as the next milestone, which has not begun.


- Consolidated specification milestone 06: analytics/intelligence specification and 39 proposed metric definitions drafted, including distinct recall-target interpretation, operational cohorts and accessible visualization/geospatial standards.

- Consolidated specification milestone 05: canonical information architecture and 479 proposed interface entries drafted. Counts and source references are indexed for final validation; no routes or components implemented.

- Consolidated specification milestone 04E: DI01–DI18 drafted and the canonical incident lifecycle extended with proposed transitions, citizen messages and separate entity models. Original incident labels remain unchanged.

- Consolidated specification milestone 04D: GJ01–GJ14 drafted in `docs/workflows/governance-user-journeys.md`; 59 total journey allocations are documented. Detailed approval remains pending.

- Product vision and high-level functional planning.
- Reporting taxonomy, user role and workflow planning.
- Information architecture and interface planning.
- Development toolkit preparation and Neuvora Frontend Standards verification.
- Technical architecture approval and workspace inspection.
- Detailed requirements Batch 01. The [requirements register](../requirements/README.md) links the approved reporting taxonomy and incident lifecycle, records planned behavior and identifies open alignment items and deferred integrations.
- Functional requirements Batch 02A. The [module-level register](../requirements/functional-requirements.md) reserves 380 identifiers across citizen, authority and shared requirements. Atomic wording and acceptance criteria remain pending reconciliation.
- Citizen functional requirements Batch 02B. The [citizen draft](../requirements/citizen-functional-requirements.md) records 64 requirements from Part 1 across public access, authentication, workspace and reporting. Part 2 adds 63 across exploration, report management, engagement, and settings and support. The C01–C08 ID and title allocations are provisionally accepted. Wording and acceptance criteria for all 127 remain pending detailed product-owner approval.
- Authority functional requirements Batches 02C.1–02C.4. The [authority draft](../requirements/authority-functional-requirements.md) covers all 223 requirements for A01–A12. Their ID and title allocations are provisionally accepted. Detailed wording and acceptance criteria remain pending product-owner approval.
- Shared functional requirements Batch 02D. The [shared draft](../requirements/shared-functional-requirements.md) adds 30 proposals, completing the draft of 127 citizen, 223 authority and 30 shared requirements. The 380-entry draft remains pending detailed product-owner approval and final reconciliation.
- Role definitions and access control Batch 03A. The [roles and access draft](../requirements/roles-and-access-control.md) documents 15 role profiles, access scopes, account and frontend behavior, and separation-of-duties safeguards. Definitions and proposed default scopes are provisionally accepted; detailed policy approval and backend enforcement remain pending.
- Granular permissions Batch 03B. The [permissions draft](../requirements/permissions-matrix.md) defines 115 proposed permissions across 11 domains, A/C/D allocations covering all 15 roles, contextual safeguards, 11 field classifications, sensitive-action restrictions and 32 documentation-level access scenarios. Detailed product-owner approval remains pending. Validation checked identifiers, role allocations, purpose/scope/condition completeness, baseline references, relative links and unchanged 380 atomic requirements. These are documentation checks, not executed application authorization tests. Only frontend Markdown changed in that batch.
- Access control and governance Batch 03C. The [access control draft](../requirements/access-control-requirements.md) defines AC01–AC20 and the [governance draft](../requirements/governance-requirements.md) defines GV01–GV25: 45 proposed extensions separate from the 380 baseline requirements. The drafts include contextual enforcement, sensitive-action responsibilities, an audit event envelope and seven reconciliation items. Documentation validation checked exact IDs/titles, acceptance criteria, boundaries, baseline/permission/condition references and relative links. The baseline documents, 15 role definitions, 115 permission identifiers/allocations and 32 prior scenarios remain unchanged. Only frontend Markdown changed; no application authorization tests or legal-compliance assessment were performed. Batch 03 drafting is complete, pending detailed approval and final reconciliation.
- Citizen journeys Batch 04A. The [journey draft](../workflows/citizen-user-journeys.md) defines CJ01–CJ15 with actor, goal, entry, permissions, data, numbered flow, alternatives, recovery, state, feedback, accessibility, privacy, completion, integration boundaries and open decisions. It records seven journey reconciliation topics and preserves the seven prior Batch 03C items. Documentation checks validate identifiers, references and unchanged baseline documents; no application journeys were executed. The 15 citizen allocations are provisionally accepted; detailed formulations remain pending approval.

- Authority journeys Batch 04B. The [authority draft](../workflows/authority-user-journeys.md) defines AJ01–AJ20 with scoped actors/actions, numbered flows, recovery, contextual analytics and audit history. It distinguishes reports, incidents, assets, inspections, work orders, repair approval and resolution verification; preventive work may originate without a report. Eight reconciliation topics preserve earlier open decisions and reserve detailed transitions and DI01–DI18 for Batch 04E. Documentation checks cover exact IDs/titles, required fields, references, relative links and unchanged baseline/access/citizen documents. Only frontend Markdown changed; no application journeys or security/accessibility tests were executed. Later consolidated milestones complete the moderation/governance drafts.
- Moderation journeys Batch 04C. The [moderation draft](../workflows/moderation-user-journeys.md) defines MJ01–MJ10 with human verification, limited simulated pothole AI review, report decisions, duplicate correction, privacy safeguards, trust restrictions, appeals and contextual quality analytics. Seven new reconciliation topics retain all prior issues. Documentation validation checks IDs, structure, references, links and unchanged baseline/access/citizen/authority documents. These are planned workflows, not executed application or model tests. Later consolidated milestones complete governance and proposed lifecycle reconciliation.

These items record planning work. The requested specification programme is drafted; detailed approval and product implementation remain pending.

## Consolidated specification validation at a0cd0ca

On 16 December 2026, automated documentation checks verified 380 unique baseline IDs, 63 extensions (AC20/GV25/DI18), 15 roles, 115 distinct permission IDs, 32 access scenarios, 59 journeys, 479 interface IDs in the required family ranges, 22 categories and 39 metrics. All 29 original reconciliation topics appear in the consolidated crosswalk. The 14 GJ and 18 DI titles match the supplied brief, ignoring terminal sentence punctuation.

The check resolved 3,462 relative Markdown links and anchors, checked new identifier/permission references, required GJ/DI/metric fields, interface types/priorities and baseline coverage. It found no uncovered baseline ID or interface without baseline references. Git comparison against f33c1b2 confirmed that protected baseline, role, permission/allocation, scenario, taxonomy and earlier journey files remain unchanged; the original incident lifecycle is preserved as an unchanged prefix. Its 13 principal and eight alternative labels remain intact. All 13 changed files are frontend Markdown; whitespace checks passed.

Review retained authenticated operational access, distinct entity states, independent repair approval, finite exceptional access, metric provenance and simulation boundaries. The unavailable F1–F60 source, substantive policy approvals and real integrations prevent unconditional readiness. These are documentation checks only: no application, browser, accessibility-conformance, authorization, AI or backend tests were performed. Application source, dependencies, configuration, backend files and root PLAN.md remain unchanged. Outcome: CONDITIONAL PASS pending the decision register and later implementation assurance.

## Implemented and checked

The original Next.js scaffold included a root layout, metadata, global styles and a development placeholder. Initialization checks passed for dependency installation, strict type checking, import alias resolution, linting and production build. The development server returned HTTP 200 for the root page. Git was initialized on `main`.

The engineering milestone replaces that placeholder with neutral route groups, local simulation, typed service and persistence contracts and a test harness. The [verification record](engineering-foundation.md#checkpoints) distinguishes current results from the earlier documentation checks.

## Tooling observations

### ESLint peer warnings

The initialization npm log recorded three `ERESOLVE overriding peer dependency` warnings under `eslint-config-next` 16.5.1. The [lockfile](../../package-lock.json) confirms the affected versions. The declared ESLint peer ranges for `eslint-plugin-import` 2.32.0, `eslint-plugin-jsx-a11y` 6.10.2 and `eslint-plugin-react` 7.37.5 extend through ESLint 9 and exclude the installed 10.17.0.

Installation exited successfully and lint passed on the placeholder. Compatibility across additional rules and future code remains unverified. Recheck peer support during tooling review before changing dependencies.

The current decision is to retain ESLint 10.17.0 temporarily. Next.js supports it while some bundled plugins still declare peer ranges ending at ESLint 9. Keep the warnings visible and review official compatibility updates before changing versions.

### Visualization specialists

Native visualization specialists have been unavailable in the working skill catalog. Use a registered specialist when present. Otherwise follow `neuvora-frontend-standards/references/visualization.md` and its verified pinned source. Open only the selected specialist’s `SKILL.md` and resolve needed local, shared, asset and sibling references from its actual source directory. Report this as manual reference loading. If the source is inaccessible, disclose the gap and use available Neuvora guidance.

## Pending work

- Review the completed [specification drafts](../requirements/README.md#documentation-batches) and resolve the consolidated decision register, including the unavailable original F1–F60 source. Documentation coverage is not detailed approval.
- Review all Batch 03 drafts with the product owner; reconcile institutional mandates, delegation, independent approval, field disclosure, finite exceptional-access validity, audit references and backend authorization/execution contracts. Resolve the [seven reconciliation items](../requirements/governance-requirements.md#reconciliation-register) before finalizing the affected policy; the drafts do not establish production controls.
- Coordinate shared CI approval. Review remaining routes, real service contracts and sensitive storage policies before affected features.
- Reuse the approved design system for future modules and evaluate each extension against the catalogue.
- Obtain publication reviews, connect trusted contact and identity services, review the connected citizen and authority journeys and resolve remaining gaps in the authority record.
- Develop advanced analytics and infrastructure intelligence.
- Complete comprehensive quality assurance and assess backend integration readiness.
