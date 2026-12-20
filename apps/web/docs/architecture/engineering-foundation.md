# Engineering foundation

Use the [information architecture](information-architecture.md) and [decision register](../requirements/decision-register.md) to review product changes. The implementation records distinguish interactive simulations from production integrations.

## Module boundaries

The single root layout supplies the en-GH document, messages and a provider instance per mounted tree. The [public and authentication route inventory](../implementation/public-authentication.md) covers the public group and the two identity branches. The citizen group owns the eight [citizen routes](../implementation/citizen.md) under /citizen. The authority group owns /authority and the [scoped operational routes](../implementation/authority.md). Group names never appear in URLs. Moderation, administration and regional or national oversight remain inside the authority application. No map or detailed operational view is public.

- Keep src/app responsible for routing, server composition and layout. Use client components at interactive boundaries. Never serialize private data into a page hidden by a client guard. A future trusted service must authorize each read and mutation.
- Features own models, validation, service adapters and feature controls. Authentication owns access checks. Reporting owns the category vocabulary. Incidents own their separate status vocabulary and list contract. Geospatial, assets, inspections, maintenance, moderation and notifications own their respective records. Work links represent a many-to-many relationship. A completed job cannot close an incident. Feedback cannot reopen it.
- Add resources, analytics, administration and governance feature modules when their first behaviors are approved. Resources own people, equipment and materials. Analytics owns metric calculations. Administration owns users and organizations. Governance owns policy versions and review. Avoid empty feature folders or imports from another feature's UI.
- Common IDs and value shapes live in src/types. Domain models may depend on them and on explicit shared domain types. Keep src/services transport and cache utilities independent of UI. Hooks compose these with features. Keep reusable controls in src/components and presentation rules in src/styles. Fixtures and handler state belong in src/mocks. Production code must never rely on fixture values.
- Use React Hook Form and Zod for structured input. Keep temporary controls local. Zustand holds the in-memory session context. TanStack Query owns remote results. Shareable, safe filters may use URL state. Create a new store and query client per tree. Identity or organization changes cancel requests, clear cache and increment scope revision. Never reuse server results or queued operations under another context.

## Provisional services

The browser starts MSW through the Next.js client instrumentation entry only in explicit mock development. The local worker route returns 404 otherwise. No production API base, authentication provider or deployment is configured. MSW's Node adapter rejects unexpected requests during tests. Browser mock handlers reject unknown paths under the mock prefix and allow normal framework assets to pass through.

| Local mock contract                         | Behavior                                                                                                                                                                                      |
| ------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| GET /__roadwatch_mock/v1/incidents          | Validates cursor, limit, categoryId and updatedAt sort. Returns only scoped summaries, nullable total, next cursor, correlation ID, source, as-of time and quality.                           |
| POST /__roadwatch_mock/v1/draft-submissions | Tests synthetic owner and idempotency behavior. Requires synchronizing state and matching key. The same payload returns the previous reference. Changed content under the same key conflicts. |

The synthetic persona, organization and scenario headers are test inputs with no security value. Fixtures have a fixed simulation clock. Normal, empty, restricted, partial, stale, error and conflict responses are available in the read probe. Known data quality is independent of client cache age. Do not treat a missing total as zero. The client validates JSON with Zod, consumes cancellation signals, normalizes failures and carries response correlation IDs where supplied. Replace the transport and contracts after backend review. Never log credentials, raw evidence or reporter details.

Query keys include identity, organization, revision, domain and filters. The initial client freshness interval is 30 seconds and inactive cache collection is five minutes. These are engineering defaults. One retry is allowed for network and service availability failures. Mutations require explicit handling. After accepted changes, invalidate affected domain keys within the original scope. Recheck authorization before retry and resolve conflicts against the current version.

## Simulation and storage limits

The catalogue mirrors the proposed 115 allocations. Only the small explicitly supported action set enters the evaluator. Missing or unsupported conditions deny access. Explicit scoped grants, role eligibility, membership, geography, record and field scope apply together. Independent review and delegation checks are representative simulations. No role bypasses them. MFA, invitations and identity flags are fictional. Real authorization, audit integrity, verification and privacy controls remain external dependencies.

The Dexie repository is a local contract exercised with fake IndexedDB. Citizen development also exercises IndexedDB in the browser for explicit draft saving and foreground queue retries. Real synchronization requires trusted services. Only approved minimal draft fields may be stored. Keep secrets, sensitive evidence and personal details out of the store, including notes. Preserve stable client and idempotency IDs. Queued and synchronizing states have no acceptance reference. Service confirmation must supply a reference and time. Preserve failed and conflicting states for user recovery. Isolate by owner and organization, clear on logout and report unavailable storage. Decide retention, device sharing, revocation and evidence protection under DEC11 before enabling real persistence.

Messages are organized by namespace in messages/en-GH.json. Next-intl uses Africa/Accra without locale URL prefixes. Intl formats GHS amounts and metric distances. Keep raw measurements in declared units, preserve unknown values and use date-fns for ISO parsing. Further languages including Twi need approved translations.

## Dependency review

The manifest and lockfile record the exact installation. Existing Next.js 16.5.1, React and React DOM 19.3.1, TypeScript 5.9.3, Tailwind 4.3.3 and ESLint 10.17.0 remain in place.

| Responsibility            | Installed direct packages                                                                                   |
| ------------------------- | ----------------------------------------------------------------------------------------------------------- |
| State and validation      | @tanstack/react-query 5.108.7, zustand 5.1.0, react-hook-form 7.93.0, @hookform/resolvers 7.0.21, zod 4.6.7 |
| Storage and localization  | dexie 4.4.7, date-fns 4.4.0, next-intl 4.17.3                                                               |
| Mocks and unit tests      | msw 3.0.11, vitest 5.1.2, fake-indexeddb 6.2.9, jsdom 26.1.0                                                |
| Testing Library           | react 16.3.3, dom 10.4.2, jest-dom 8.0.0, user-event 14.6.15                                                |
| Browser and accessibility | @playwright/test 1.66.0, @axe-core/playwright 4.14.1, axe-core 4.14.1                                       |
| Tooling                   | prettier 3.10.3, @types/node 24.13.6                                                                        |

Node 24.13.0 matches the selected types and Vitest peer range. jsdom 31.3.0 required a newer runtime, so the test environment uses 26.1.0. The original foundation packages declare MIT licenses except Dexie, fake-indexeddb and Playwright (Apache-2.0), and the axe packages (MPL-2.0). Review transitive notices and licenses again before distribution. Preserve the [ESLint peer limitation](../implementation/progress.md#eslint-peer-warnings). MapLibre GL JS now renders synthetic geography in citizen development. The design system supplies Radix and TanStack Table. The authority dashboard uses lazy Apache ECharts. Virtual, direct D3, deck.gl and Motion remain deferred.

## Continuous integration proposal

No shared workflow was present. The frontend ownership boundary requires repository coordination before adding .github/workflows/frontend.yml. The following proposal is ready for review and has no deployment step. It has not run in GitHub Actions.

```yaml
name: Frontend checks
on:
  pull_request:
    branches: [production, main]
    paths: ["apps/web/**", ".github/workflows/frontend.yml"]
  push:
    branches: ["feature/frontend-*"]
    paths: ["apps/web/**", ".github/workflows/frontend.yml"]
permissions:
  contents: read
jobs:
  frontend:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: apps/web
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 24
          cache: npm
          cache-dependency-path: apps/web/package-lock.json
      - run: npm ci
      - run: npm run lint
      - run: npm run typecheck
      - run: npm run format:check
      - run: npm test
      - run: npm run build
      - run: npx playwright install --with-deps chromium
      - run: npm run test:browser:production
      - run: npm run test:browser
```

Tests under tests/ cover representative domain and service contracts, browser startup and access boundaries. Use the [local commands](../../README.md#local-development). Add acceptance, security, concurrency, cross-browser, assistive technology and low-bandwidth checks as each module is authorized. The current checks cannot certify compliance or all requirement scenarios.
