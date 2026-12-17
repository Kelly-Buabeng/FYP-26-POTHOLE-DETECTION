# ADR 0001 — One modular Next.js App Router application

**Status** — Accepted

## Context

Neuvora plans three connected [Roadwatch Ghana experiences](../../PRODUCT.md) with different audiences and information boundaries. The public website needs informational pages. Citizens and authorities need interactive workflows, with additional role and organizational restrictions for authorities. Frontend development begins before real backend services are available.

## Decision

Use a single modular Next.js App Router application with React and strict TypeScript. Keep public, citizen and authority route boundaries distinct. Group behavior by feature and share the design system and typed service contracts.

Build frontend workflows against replaceable typed clients with simulated API behavior and synthetic data. Later, connect clients to real services, verify their contracts and enforce access in the backend. Keep authorization decisions independent of what the interface hides.

## Alternatives considered

| Option | Benefit | Reason for choosing the accepted approach |
| --- | --- | --- |
| React with Vite | A straightforward client application with flexibility over routing and rendering | App Router supplies integrated routing, layouts and server rendering conventions for both public content and interactive experiences. |
| Separate frontend applications | Independent releases and more isolation between audiences | A single application reduces repeated setup and coordination around shared components, contracts and cross-experience changes during frontend development. |

## Benefits and trade-offs

One codebase lets a change to shared behavior be reviewed alongside the experiences that consume it. Typed boundaries allow frontend work to proceed while service details evolve.

A shared release can affect several audiences. Careless imports can increase client bundles or expose restricted data. Server and client boundaries require deliberate review. Simulated responses can diverge from real services.

## Consequences

Review changes to shared modules across affected experiences. Check what data crosses each boundary, measure rendering costs and test integration assumptions against real services when available. National capacity requires workload testing. Production security requires backend enforcement and security verification.

Use the [architecture overview](../architecture/overview.md) for technology status and implementation guidance.

## When to revisit

Reassess if release coordination repeatedly blocks delivery, isolation requirements cannot be met within one app, measured performance limits persist after targeted changes, or backend constraints conflict with the rendering or service model. Record and approve any material change before implementation.
