# Roadwatch Ghana — Frontend

A Neuvora Product. This is the frontend application for the shared [FYP-26-POTHOLE-DETECTION repository](https://github.com/Kelly-Buabeng/FYP-26-POTHOLE-DETECTION), located at `apps/web/`.

Roadwatch Ghana is a web platform in development for national road maintenance, monitoring and infrastructure intelligence in Ghana. The planned product connects road users with authorities across reporting, verification and maintenance.

The [public website and account entry pages](docs/implementation/public-authentication.md) use the [engineering foundation](docs/architecture/engineering-foundation.md). Normal development and production deny operational access. No live authentication, infrastructure data or final product workflows are connected.

Frontend contributors own the web application, its accessibility, frontend tests and documentation under `apps/web/`. Coordinate API contracts and integration with the backend team. Preserve teammates' files outside this directory.

## Local development

Use Node.js, npm and Git. The verified Windows environment used Node.js 24.13.0, npm 11.6.2 and Git 2.46.0.windows.1. Run commands from `apps/web/`. PowerShell users can use the Windows commands below without changing execution policy. On other platforms use `npm` in place of `npm.cmd` and `npm run typecheck` for type checking.

For a fresh checkout, install the locked dependencies and start development.

```powershell
npm.cmd ci
npm.cmd run dev
```

For a local simulation, use `npm.cmd run dev:mock` instead of dev. Open /auth/sign-in or /authority/auth/sign-in, follow the simulation instructions or open Development tools to select a fictional identity. Use the workspace response selector to exercise scoped results, failure and recovery. A full reload ends the in-memory session. Use synthetic information only. The worker and mock controls require explicit development mode.

For the [citizen application](docs/implementation/citizen.md), choose Ama in Development tools. Use the overview to start a report or explore synthetic incidents. Sign-out removes unsent device work. Set `$env:CITIZEN_REVIEW="true"` before the development browser suite for local desktop and mobile contact sheets in `artifacts/`.

For the [authority workspace](docs/implementation/authority.md), open /authority/auth/sign-in in mock mode, expand Development tools and choose Akosua · Operations for the dashboard. Use the account menu to switch development identities in the same tab. A reload resets the demo office. Set `$env:AUTHORITY_REVIEW="true"` for the local authority review captures.

Open the local URL printed by Next.js, usually `http://localhost:3000`. Stop the server with Ctrl+C. See the [installation observation](docs/implementation/progress.md#eslint-peer-warnings) for known npm warnings.

| Task                                              | Windows command         |
| ------------------------------------------------- | ----------------------- |
| Lint with ESLint                                  | `npm.cmd run lint`      |
| Type-check with the installed TypeScript compiler | `npm.cmd run typecheck` |
| Build for production                              | `npm.cmd run build`     |
| Serve a completed build locally                   | `npm.cmd run start`     |

Run `npm.cmd run format:check` and `npm.cmd test` for formatting, unit and integration checks. Use `npm.cmd run format` to format the engineering files. Install the Playwright browser once with `npx.cmd playwright install chromium`. Run `npm.cmd run test:browser` with other dev servers stopped. After a successful build, run `npm.cmd run test:browser:production`. These suites start and stop their own local servers. To use installed Chrome, set the PLAYWRIGHT_CHANNEL environment variable to chrome for the test process.

## Contributing frontend changes

Start a scoped `feature/frontend-*` branch from an up-to-date `production` branch. Keep commits small and use frontend-scoped Conventional Commits, such as `feat(frontend): initialize Roadwatch Ghana application`. Run relevant checks from `apps/web/` before committing. Push the feature branch and open a pull request into `production` for team review. The team tests integrated changes there and promotes them to `main` through a separate reviewed pull request. Confirm repository permissions, required reviewers and checks with the team. Do not merge or force-push without authorization. See [agent instructions](AGENTS.md) for the detailed workflow.

## Current foundation

Next.js 16.5.1 with App Router and Turbopack, React and React DOM 19.3.1, strict TypeScript 5.9.3, Tailwind CSS 4.3.3 and ESLint 10.17.0. [package.json](package.json) defines scripts and direct dependencies. [package-lock.json](package-lock.json) records resolved versions.

| Repository path                              | Contents                                                                      |
| -------------------------------------------- | ----------------------------------------------------------------------------- |
| [Public page](src/app/%28public%29/page.tsx) | Public information homepage                                                   |
| [src/app/layout.tsx](src/app/layout.tsx)     | Document shell and metadata                                                   |
| [src/app/globals.css](src/app/globals.css)   | Tailwind import, base colors and local system fonts                           |
| [next.config.ts](next.config.ts)             | Turbopack CSS handling and agent generation settings                          |
| [tsconfig.json](tsconfig.json)               | Strict checking and `@/*` mapped to `./src/*`                                 |
| [eslint.config.mjs](eslint.config.mjs)       | Next.js Core Web Vitals and TypeScript rules                                  |
| [.gitignore](.gitignore)                     | Local dependencies, generated output, environment files and browser artifacts |

## Project documentation

- [Product definition](PRODUCT.md) — scope and access boundaries
- [Frontend requirements register](docs/requirements/README.md) — detailed requirements, batch index and open alignment items
- [Architecture overview](docs/architecture/overview.md) — installed, approved, conditional and deferred technology
- [ADR 0001](docs/decisions/0001-application-architecture.md) — why the experiences share one application
- [Implementation progress](docs/implementation/progress.md) — completed work, open items and tooling observations
- [Agent instructions](AGENTS.md) — engineering conventions, approvals and verification
