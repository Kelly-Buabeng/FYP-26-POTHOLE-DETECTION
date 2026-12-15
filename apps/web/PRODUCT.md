# Roadwatch Ghana product definition

Roadwatch Ghana is a Neuvora product. This overview sets the approved scope. See [implementation progress](docs/implementation/progress.md) for what exists today.

## Vision and mission

**Vision** — Preserve Ghana’s investment in road infrastructure through a comprehensive national platform for citizen participation, coordinated maintenance and decisions grounded in reliable data.

**Mission** — Connect road users and responsible authorities through accessible reporting, infrastructure monitoring, verification, maintenance coordination and analytical intelligence.

Reporting a pothole is one entry point. The product covers the broader infrastructure lifecycle, from monitoring conditions and planning preventive work to coordinating corrective maintenance and tracking outcomes.

## Experiences and access

One interconnected web platform will offer a public website and two primary authenticated experiences.

| Experience | Intended access and purpose |
| --- | --- |
| Informational public website | Guests may see public information and approved aggregate statistics that reveal no restricted information. |
| Citizen application | Authenticated citizens report and track incidents. Detailed permissions remain open. |
| Authority application | Restricted access by role and organization for operations, moderation, administration and national oversight. |

Guests must never have access to incident maps, individual incident records or operational maintenance information. Apply that restriction to data returned as well as what appears on screen.

## Planned capabilities

- **Citizen participation** — Incident reporting and tracking, notifications and citizen engagement.
- **Infrastructure monitoring** — Condition monitoring, inspections, asset management and geospatial intelligence.
- **Maintenance operations** — Duplicate identification and confirmation, incident verification and prioritization, coordination by authorities, work orders and maintenance scheduling.
- **Decision support** — Analytics and infrastructure intelligence for maintenance planning and oversight.
- **Governance** — Moderation, accountable decisions, role-based access and organizational boundaries.

## Product principles

Design for national scale and citizen accessibility. Prioritize responsive web delivery and usable journeys on low-bandwidth connections. Protect privacy and safety, preserve analytical integrity and make maintenance decisions accountable. Keep simulations realistic enough to prepare for integration.

## Delivery boundaries

Development starts with the frontend, realistic synthetic data and simulated workflows. Real backend services, authentication, AI and external integrations are deferred, as are native Android and iOS applications and passive dashcam collection. No external funding is secured. Paid services require human approval.

The [frontend requirements register](docs/requirements/README.md) tracks detailed specifications and open decisions. Batch 01 covers the reporting taxonomy and incident lifecycle. Detailed functional requirements, permission matrices and screen inventories are planned for later batches.
