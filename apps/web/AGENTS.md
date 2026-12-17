# Working on Roadwatch Ghana

Neuvora is building a comprehensive national platform for road maintenance, monitoring and infrastructure intelligence. Build frontend first for future backend integration. The current milestone does not narrow the product to an MVP.

## Before editing

1. Start with explicit human requirements and approved decisions. Check [product scope](PRODUCT.md), applicable requirements, the [architecture](docs/architecture/overview.md) and [progress](docs/implementation/progress.md). Inspect affected code and local changes.
2. Use `neuvora-frontend-standards` for applicable design, engineering, visualization, accessibility, asset and delivery guidance. Load only the relevant specialist and references. Specialist defaults cannot override the approved scope or architecture.
3. For framework behavior, consult the installed Next.js documentation under `node_modules/next/dist/docs/app/`. Start with `index.md` and check the relevant API or guide. Keep automatic agent file generation disabled.
4. Surface conflicts, explain the consequence and propose the smallest compatible resolution. Obtain a human decision before a material departure. Continue independent work.

Get approval before material scope or major architecture changes, significant dependencies, new creative directions or major redesigns, paid services, real authentication or infrastructure integrations, deployment, publishing, remote pushes and destructive or irreversible operations. Proceed with routine work within existing approvals.

## Design governance

Follow [Institutional Precision](DESIGN.md) and the [design-system implementation guide](docs/implementation/design-system.md). Reuse existing controls, layouts, typography, category paths and semantic roles from [production tokens](src/styles/tokens.css). Keep the Option C wordmark intact. Extend components for documented product needs and show the new states in the development catalogue. Avoid parallel palettes, one-off identities and duplicated controls. Check narrow and wide layouts, both themes, keyboard operation and reduced motion. Keep catalogue fixtures out of production.

## Implementation rules

- Keep one Next.js App Router app. Organize by feature, use strict TypeScript and keep Server Components by default. Limit client boundaries to interactive or browser-dependent code.
- Build reusable, accessible components with Tailwind CSS and CSS custom-property tokens. Follow approved Roadwatch Ghana direction. Avoid generic dashboard templates and unapproved identities.
- Keep business data out of views. Use typed contracts and replaceable API clients. Separate remote data, shared client state, form state and URL state. Validate consistently at boundaries and provide actionable errors.
- Prefer small, reviewable changes. Justify new dependencies, abstractions and any use of the TypeScript `any` type. Prefer existing solutions and narrow unknown inputs.
- Never commit secrets, credentials or private data. Use synthetic datasets and protect personal and location information. Frontend authentication and permissions are simulations until enforced by the backend. Label simulated AI, routing, authentication and analytics honestly.
- Distinguish observed, simulated, estimated and predicted data. Independently check calculations against known inputs before trusting a rendered result.
- Target WCAG 2.2 AA. Support responsive layouts, keyboard access, visible focus and reduced motion. Provide meaningful loading, empty, error and recovery states.

## Delivery

Before each task, inspect the active branch, upstream and working tree. Synchronize with the agreed integration base and create a scoped `feature/frontend-*` branch from `production`. Keep changes within `apps/web/` unless the team approves a wider scope. Preserve teammates' work and resolve conflicts deliberately.

Use frontend-scoped Conventional Commits. Run relevant checks from `apps/web/` before committing, review staged paths and verify the author identity. Push only an authorized feature branch. Open a pull request into `production` for review and testing. Integrate `production` into `main` through the team's reviewed pull request process. Follow required checks and reviews. Never force-push, bypass reviews or merge a pull request automatically without authorization. Do not publish secrets or generated artifacts. Report branch names, Git actions, commit IDs and pull request status accurately.

Preserve the workspace path. On Windows use `npm.cmd` and `npx.cmd` if PowerShell blocks scripts. Keep execution policy unchanged and browser artifacts and local secrets out of Git.

Run [focused checks](README.md#local-development) and review affected behavior. For substantial UI work, use a real browser, preferably Playwright MCP. Inspect desktop, tablet and phone renders against the approved direction. Exercise keyboard navigation, the main task and recovery from failure. Fix and recheck affected behavior.

Update relevant decisions and progress when they change. Report files changed, checks actually run, outcomes, assumptions and remaining limitations. Never report an unperformed check as passed.
