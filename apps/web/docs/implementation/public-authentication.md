# Public information and authentication

## Implementation checklist

| Scope       | Journey and allocation                | Deliverable                                                                                    |
| ----------- | ------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Discovery   | CJ01, C01.01–12, PUB01–12             | Ten public pages, responsive entry and safety guidance, no unapproved aggregates               |
| Citizen     | CJ02–03, C02.01–07/12, AUT01–07/12–13 | Register, verify, sign in, recover, reset, end and resume a session. Google remains a boundary |
| Institution | AJ01, A01.01–12, AUA01–13             | Invitation, activation, verification, MFA, recovery, scoped workspace and denial               |
| Shared      | S01–11, S18, S20–22, S26–30           | Adaptation, accessibility, feedback, privacy, service separation and regression checks         |

The subsequent [citizen application](citizen.md) covers reporting, profile, optional security settings and simulated deletion and export requests (AUT08–11). Institutional operations remain outside this milestone.

## Implemented frontend

[Public information](../architecture/information-architecture.md) uses the proposed paths. Discovery starts at `/`, with `/about`, `/how-it-works`, `/impact`, `/partnerships`, `/help` and `/contact`. The public footer also links to `/privacy`, `/terms` and `/accessibility`. These last three are drafts awaiting legal, institutional and accessibility review. No approved aggregates exist for publication. No maps, incident details, operational records or implied partnerships are published.

The [approved study](../design/index.html?view=public) supplies the headline, introductory copy, two-column composition, mobile stack and editorial photograph. [Circle the Wonderland](https://commons.wikimedia.org/wiki/File:Circle_the_Wonderland.jpg) by Goldenwabbit shows Kwame Nkrumah Interchange, Accra. Next.js resizes and optimises the existing local rendition. Responsive display crops and adaptations of the photograph retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Keep the attribution, change notice and licence with reproductions.

[Shared presentation](../../src/features/publication/frame.tsx) uses the existing Wordmark, appearance control, drawer, motion and semantic tokens. Public articles are server-rendered with en-GH content. Mobile navigation and the development forms use client islands. [PasswordInput](../../src/components/ui/password.tsx) composes Input and IconButton, preserves the registered ref and toggles visibility. Its specimen lives in the development catalogue.

The public origin must come from an approved build-time `ROADWATCH_SITE_ORIGIN` (HTTPS origin without a trailing slash). Without it, canonical links and sitemap discovery are omitted and the sitemap has no URLs. Only the ten public paths are eligible. Identity and restricted routes have noindex metadata. Crawling rules provide no access enforcement.

## Simulated journeys

Run `npm.cmd run dev:mock` in `apps/web`. Use only test data. Normal development and production omit the simulation forms and show unavailable services. The development identity selector is separate under Development tools. Reloading the tab clears the simulated session and institutional challenge. No account or password change persists.

- CJ02 uses `/auth/register` and `/auth/verify-email` for registration, expired code recovery, resend and verification. CJ03 uses `/auth/sign-in`, `/auth/recovery` and `/auth/reset`. Recovery gives the same acknowledgement for known and unknown names. The citizen milestone extends safe return to the listed citizen routes. Unknown destinations fall back to the overview and writes are never replayed. Sign-out and simulated expiry clear the scoped query cache and invoke owner cleanup.
- AJ01 uses `/authority/auth/invitation` for inspection and acceptance of a fixed synthetic association and for activation. `/authority/auth/verify` simulates email and identity checks. `/authority/auth/sign-in` leads to `/authority/auth/mfa`. A challenge must exist and can be cancelled, rejected, expired or consumed. `/authority/auth/recovery` contains both request and reset. Recovery never grants a session. Only the existing authority workspace can be resumed.
- Follow the sample details in each form. Use `000000` for expiry, `111111` for invalid codes and `999999` for an outage. Use the local parts `pending`, `suspended`, `unassigned`, `multi` or `error` at `example.test` to exercise applicable identity scenarios. The multi-office fixture exercises AUA07–09 in the scoped probe. Its selector only lists assigned offices. AUA13 denies entry without an association. Actual revocation, step-up policy, role changes and scope enforcement are service responsibilities.
- Enquiries can validate, fail, retain entered text and simulate acceptance. Use `error@example.test` for failure. The [mock transport](../../src/mocks/entry-client.ts) sends only action and scenario selectors. No messages, addresses, passwords or verification codes enter that transport. The mock accepts illustrative codes and outcomes and does not simulate a persistent credential database.

## Integration and review gates

| Operation                       | Trusted contract still required                                                                                                                                       |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Registration and authentication | Validate identity and password policy, return generic failure, pending verification or a scoped session. Google integration awaits approval. Phone OTP stays deferred |
| Email and recovery              | Issue and consume single-use links or codes, rate-limit resend, protect against enumeration, support expiry and invalidation, and confirm reset without bypassing MFA |
| Invitations and MFA             | Validate recipient, issuer, validity and membership. Return authoritative verification steps, challenge outcomes, organisations, roles, grants and record scope       |
| Sessions                        | Enforce expiry, revocation, sign-out and scope changes server-side. Reauthorise every read and action. Never replay a mutation on return                              |
| Enquiries                       | Agree delivery channel, recipient, privacy handling, anti-abuse controls, validation, retry and confirmed receipt before collecting live contact data                 |

The [decision register](../requirements/decision-register.md) remains authoritative. DEC13 retains the guest-map discrepancy, DEC14 covers account and communication policy, DEC26 retains remaining module decisions and DEC29 requires trusted contracts. The mock examples do not settle those decisions.

## Verification

- TypeScript, ESLint, Prettier, production build and Git whitespace checks passed. Vitest passed 48 tests across seven files. The dependency audit reported zero vulnerabilities. No packages changed. The existing ESLint installation peer warnings remain documented in [progress](progress.md#eslint-peer-warnings).
- Installed Chrome passed 16 development tests including both capture suites. After tightening the mock registration gate, four focused journeys passed again through verification, entry, recovery and MFA. All seven production checks passed including catalogue 404, browser bundle sample exclusions, worker isolation, unavailable forms, guest restrictions and discovery metadata. Earlier failures from the ref lint rule, test fixture typing, formatting and ambiguous link and route announcer selectors were corrected.
- All 20 public and identity paths passed horizontal overflow checks at 320, 390, 768, 1024, 1280 and 1440 px. Representative axe, keyboard, focus, form feedback, theme and reduced-motion checks passed. This is not WCAG certification. Physical keyboards on mobile devices, screen readers, further locales and actual service flows still need evaluation.
- For local sheets set `$env:PUBLIC_REVIEW="true"` and `$env:PLAYWRIGHT_CHANNEL="chrome"`, then run `npm.cmd run test:browser` with the test port free. Inspect `artifacts/public-auth-desktop.png` and `artifacts/public-auth-mobile.png`. The headline, introduction and hero action match the study. Additional navigation and appearance controls accommodate the full site. Review led to reflowing the phone credit and shortening the citizen introduction. The sheets include the photograph credited above and stay out of Git.
