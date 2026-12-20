# Roadwatch Ghana architecture

The frontend lives in `apps/web/` of the shared repository. The team's API lives in `apps/api/`. The frontend architecture below remains approved independently of backend implementation choices. Integration contracts and guest access rules still require alignment with the team.

[ADR 0001](../decisions/0001-application-architecture.md) records the accepted choice of one modular Next.js App Router application. The [product definition](../../PRODUCT.md) governs audience and information boundaries. The sections below separate the current implementation from intended architecture.

## Installed and validated foundation

The [manifest](../../package.json) and [lockfile](../../package-lock.json) define the dependencies. These direct package versions were checked against the local installation.

| Area | Installed packages |
| --- | --- |
| Framework and rendering | `next` 16.5.1 with Turbopack, `react` and `react-dom` 19.3.1 |
| Type checking | `typescript` 5.9.3, `@types/node` 24.13.6, `@types/react` 19.3.4, `@types/react-dom` 19.3.0 |
| Styling | `tailwindcss` and `@tailwindcss/turbopack` 4.3.3 |
| Linting | `eslint` 10.17.0 and `eslint-config-next` 16.5.1 |

The [root layout](../../src/app/layout.tsx) now composes the [engineering foundation](engineering-foundation.md). It supplies localization, isolated client state and neutral route groups. The design system remains pending.

[Next.js configuration](../../next.config.ts) disables automatic agent instructions (`agentRules`) and upgrade guidance (`experimental.agentUpgrade`). Consult `node_modules/next/dist/docs/app/` for version-matched documentation after installing dependencies. See [progress](../implementation/progress.md) for validation history and lint peer warnings.

## Approved direction

Keep public, citizen and authority routing distinct within one application. Organize behavior by feature. Share design primitives and contracts, keeping audience-specific behavior within its feature. The [information architecture](information-architecture.md) now proposes route hierarchy, shells and navigation; detailed paths and module layout remain pending approval.

Prefer Server Components for rendering. Place client boundaries around browser APIs, local interaction and stateful controls. Keep expensive maps and charts off unrelated rendering paths. Check load cost on constrained connections and devices.

Use typed API clients with replaceable implementations. Keep synthetic business data behind simulated service responses so views can handle success, empty results, delays and errors through the same contract. Future backend services must enforce authentication, permissions and organizational boundaries on each restricted request. Frontend route checks provide simulated behavior only.

Keep calculations independent of chart rendering. Validate units, denominators, periods and active filters against known inputs. Preserve data provenance and provide accessible alternatives to visual information. Target WCAG 2.2 AA across the shared system.

Intended formatting defaults are locale `en-GH`, time zone `Africa/Accra` and currency `GHS`. Keep messages and formatting ready for localization. Plan for stale data, connectivity loss and recovery before adding offline storage. Review location sensitivity before caching data.

## Approved additions and installation status

Install dependencies incrementally when an approved feature needs them. Tailwind CSS and ESLint are already installed. The [foundation package review](engineering-foundation.md#dependency-review) distinguishes installed libraries from deferred components, charts, mapping and table tools. GitHub Actions remains a proposal pending shared repository approval. Review licensing, attribution, provider costs and privacy before adopting assets or services.

| Responsibility | Intended choice |
| --- | --- |
| Shared components | Custom Neuvora components for Roadwatch Ghana using Radix UI primitives, Tailwind CSS and CSS custom-property design tokens |
| State | TanStack Query for remote data, Zustand for genuinely shared client state, local state for transient interaction, URL state for shareable navigation and filters |
| Forms | React Hook Form for form state and Zod for validation |
| Services | Typed API clients and Mock Service Worker (MSW) for simulated responses |
| Analytics and maps | Apache ECharts and MapLibre GL JS |
| Offline data | IndexedDB through Dexie.js when offline functionality is implemented |
| Dates and localization | date-fns and next-intl |
| Data-heavy views | TanStack Table and TanStack Virtual where complexity or measured rendering cost justifies them |
| Verification | Vitest, React Testing Library, Playwright and axe-core |
| Tooling | Prettier alongside existing ESLint, with GitHub Actions planned for future automation |

## Conditional choices

- Consider D3.js for specialized visualization, deck.gl for demanding spatial layers and Turf.js for geographic calculations. Identify the specific gap in the approved stack first.
- Consider Motion when native CSS and browser features cannot meet the interaction need.
- Review DiceBear licensing and privacy, including any externally transmitted data, before adoption.
- The [production design-system foundation](../implementation/design-system.md) installs Lucide React, selected Radix primitives and TanStack Table. The typed category registry uses the approved RW01–RW22 drawings. Charting and mapping engines remain deferred.

## Deferred decisions

Backend implementation, identity infrastructure, production data storage, hosting and external service providers remain open. Library choices do not select providers or authorize paid services. Real integration, deployment and production security validation come later.

## Detailed specification and implementation readiness

The [information architecture](information-architecture.md), [interface inventory](../requirements/interface-inventory.md), [analytics and intelligence specification](../analytics/analytics-and-intelligence.md) and [metric catalogue](../analytics/metric-catalogue.md) elaborate the approved direction. Detailed allocations remain proposals. The foundation implements only the neutral route boundaries described above. [Traceability](../requirements/traceability-and-reconciliation.md) connects requirements, permissions, journeys and interfaces; [readiness](../implementation/readiness.md) identifies decisions, dependencies and recommended sequencing. Preserve one shared authority application and authenticated operational maps; no unconditional privileged bypass is introduced.
