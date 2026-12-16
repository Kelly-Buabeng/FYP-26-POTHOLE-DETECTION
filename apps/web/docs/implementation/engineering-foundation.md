# Engineering foundation milestone

The specification at a0cd0ca remains a draft. This milestone establishes engineering infrastructure and neutral verification surfaces. Product workflows and final design remain pending.

## Decision classification

| Classification                   | Decisions                                                                                               | Foundation treatment                                                                                                                                                                      |
| -------------------------------- | ------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Foundation checkpoints           | DEC26, DEC28, DEC30                                                                                     | Use the authorized canonical route skeleton without final navigation/branding. Check installed tooling compatibility and actual test results. Scope approval covers this foundation only. |
| Module-specific blockers         | DEC01, DEC02, DEC05, DEC06, DEC07, DEC08, DEC09, DEC12, DEC15, DEC17, DEC18, DEC21, DEC22, DEC24, DEC25 | Keep unresolved operational mutations denied; no final policy or transition engine. Independent approval and explicit scoped grants remain prerequisites in mock evaluation.              |
| Production integration blockers  | DEC03, DEC04, DEC10, DEC11, DEC14, DEC16, DEC19, DEC20, DEC23, DEC29                                    | Typed provisional contracts and synthetic fixtures only. Real identity, privacy, synchronization, audit, institutions, AI and metrics require trusted services and approval.              |
| Non-blocking for this foundation | DEC13, DEC27                                                                                            | Enforce informational-only public scope; retain PLAN.md discrepancy. Original F1–F60 source remains unavailable. Neither issue is silently resolved.                                      |

These categories describe the current engineering impact; an issue may also block production. The canonical decision register is unchanged.

## Checkpoints

- Git preflight confirmed a clean feature/frontend-foundation at a0cd0ca and open PR #17 into production. The [CI proposal](../architecture/engineering-foundation.md#continuous-integration-proposal) awaits repository approval. No shared workflow was changed.
- Architecture and package review complete. Three existing ESLint peer conflicts remain.
- Domain records, scoped access, service contracts, deterministic fixtures and Dexie draft storage added.
- Four route groups and shared providers added with en-GH messages and no locale URL prefix.
- npm installed the approved libraries. The final audit reported zero known vulnerabilities. npm retained peer warnings for eslint-plugin-import, eslint-plugin-jsx-a11y and eslint-plugin-react and reported deprecated transitive whatwg-encoding 3.1.1. No force install or peer override was applied. npm ls also listed @emnapi/runtime, @img/sharp-wasm32 and tslib as extraneous locally. They were not added as direct dependencies.
- ESLint, Next route type generation, TypeScript, Prettier, the optimized Next.js build and all 30 Vitest tests passed. Tests compare all 115 permission allocations against the draft matrix. The mock evaluator supports eight example actions and denies other actions. Coverage includes scoped access, cancellation, synthetic data relationships, draft isolation and idempotent service responses.
- Playwright ran three mock-development tests and three production tests in installed Chrome. All passed. The bundled browser download encountered network timeouts. Browser startup also printed a console color environment warning. Checks covered skip-link focus, narrow layouts, guest denial, identity switching, scoped mock results, error recovery, logout and absence of production mock controls and worker registration. The production worker URL returned 404. The rebuilt static JavaScript contained no matches for the sampled fixture IDs or incident title.
- Representative axe scans of the public page, restricted authority page and mock citizen view reported no violations. Playwright MCP visual inspection covered public information at 1440 × 900, authority denial at 768 × 1024 and mock identity selection at 390 × 844. Other browser engines, assistive technology, real device storage failures, deployment and full accessibility conformance remain unverified.
- During verification, stale route types, MSW 3 request interception options, the browser-only import in server rendering, and the duplicate alert selector were corrected. The final suites passed after the fixes. The [architecture and service contracts](../architecture/engineering-foundation.md) record provisional assumptions. The scope excludes full background synchronization, operational authorization, institutional integrations and the complete product interface inventory.

No application deployment or real provider connection is authorized by this milestone. Brand identity and design-system development remain the next milestone.
