# Roadwatch Ghana frontend requirements

This directory is the detailed frontend requirements register for Roadwatch Ghana, a Neuvora product for national road maintenance, monitoring and infrastructure intelligence in Ghana. The platform connects road users and responsible authorities through infrastructure reporting, verification, maintenance coordination and analysis.

The source for Batch 01 is the supplied brief and its continuation, derived from approved Roadwatch Ghana planning and the *Frontend Master Specification & Implementation Blueprint*, version 1.0, dated 14 December 2026. The [product definition](../../PRODUCT.md) establishes approved scope and access boundaries. The [architecture overview](../architecture/overview.md) records the accepted technical direction, and [implementation progress](../implementation/progress.md) tracks delivered work and verification.

## Requirement identifiers and status

- Preserve the approved `RW01` through `RW22` reporting category identifiers. Use the category ID when referencing an entry across documents. Keep IDs stable when wording changes.
- Preserve reserved functional requirement IDs in the forms `Cnn.nn` for citizen modules, `Ann.nn` for authority modules and `Snn` for shared requirements, where `n` represents a digit. The [functional requirements register](functional-requirements.md) links all 380 drafted entries to the approved ranges and module scopes. Detailed product-owner approval and final reconciliation remain pending.
- Keep Batch 03C extensions separate from the 380 baseline requirements: `AC01`–`AC20` identify 20 proposed access control extensions and `GV01`–`GV25` identify 25 proposed governance extensions. DI01–DI18 add 18 [data integrity extensions](data-integrity-requirements.md), bringing the separate extension register to 63. These 63 entries elaborate the baseline and identify additional proposed obligations; they do not renumber or replace baseline requirements. Preserve R01–R15, the 115 proposed permission identifiers/allocations and PV01–PV32. Reconciliation issue keys are review labels, not additional requirement IDs.
- Record the source, version and section or decision reference for each requirement or group of related requirements. Assign additional requirement identifiers when their conventions are agreed and documented in this register.
- Mark a requirement **Approved** when it follows an approved source or recorded human decision. Mark a candidate change **Proposed** until it receives approval. Record missing details and conflicting decisions as open alignment items.
- Track delivery separately from approval. **Planned** means delivery is pending. **Implemented** requires verification evidence and a reference to implementation progress. Label simulations explicitly and identify the deferred real service they represent.

The current implementation is the Next.js foundation, including the root layout, metadata, global styles and development placeholder. Public, citizen and authority workflows, reporting, incident tracking, maintenance coordination and live analytics are planned capabilities.

## Deferred dependencies

Frontend development uses synthetic data and planned simulated services. Production identity, backend enforcement of access and organizational boundaries, API integration contracts, production storage and hosting, AI services and external providers remain deferred or open. Confirm contracts and access rules with the backend team before integration. Paid services require human approval.

## Open product alignment

- The repository’s draft `PLAN.md` proposes guest access to an incident map. The approved [product definition](../../PRODUCT.md) restricts guests to public information and approved aggregate statistics and excludes access to incident maps, individual incident records and operational maintenance information. The team needs to reconcile the draft with the approved scope before implementing guest access.
- Detailed citizen permissions and authority role and organization boundaries remain open. The approved product definition and architecture govern access while detailed rules are being documented.
- Batch 01 leaves exact evidence rules by category, subtype identifiers, detailed lifecycle transitions and permissions, citizen-facing status mappings, temporary-hazard expiry policies, and numerical priority rules and service-level durations for later reconciliation. Emergency contact numbers require verification before release.
- Batch 02B drafts wording and acceptance criteria for all 127 citizen requirements, pending detailed product-owner approval. The C01–C08 ID and title allocations are provisionally accepted. The [citizen draft](citizen-functional-requirements.md#decisions-pending-reconciliation) records additional content, policy and integration decisions.
- Batches 02C.1–02C.4 draft all 223 authority requirements for A01–A12, pending detailed product-owner approval. The A01–A12 ID and title allocations are provisionally accepted. The [authority draft](authority-functional-requirements.md#decisions-pending-reconciliation) records open operational, analytical, access, platform and governance decisions.
- Batch 02D drafts all 30 shared requirements for S01–S30. The [shared draft](shared-functional-requirements.md#decisions-pending-reconciliation) records open privacy, integration, localization, verification and analytics decisions. Batch 02 drafting is complete at 380 requirements, pending detailed product-owner approval and final reconciliation.
- Batch 03A drafts 15 role templates and the proposed access control architecture. The role definitions and proposed default scopes are provisionally accepted; detailed policy approval remains pending. The [roles and access draft](roles-and-access-control.md#decisions-pending-approval) records open access, identity, institutional and workflow policies.
- Batch 03B drafts [granular permissions and operational restrictions](permissions-matrix.md): 115 proposed permissions across 11 domains, explicit A/C/D allocations for all 15 roles, contextual and field restrictions, and 32 documentation-level access scenarios. Detailed product-owner approval remains pending; the [open decisions](permissions-matrix.md#decisions-pending-approval) include delegation, approval chains, sensitive disclosure and exceptional access. No production authorization is implemented by these documents.
- Batch 03C drafts 20 [access control extensions](access-control-requirements.md) and 25 [governance extensions](governance-requirements.md), each with acceptance criteria, baseline/permission/condition references and integration boundaries. The [reconciliation register](governance-requirements.md#reconciliation-register) records seven proposed policy/contract corrections or ambiguities, including finite exceptional-access validity, independent sensitive-access review, audit references, privacy-case fields and deferred execution. Batch 03 drafting is complete, pending detailed product-owner approval and final reconciliation; existing baseline, role, permission and scenario documents remain unchanged.
- Batch 04A drafts [15 citizen user journeys](../workflows/citizen-user-journeys.md), CJ01–CJ15, covering public discovery, account access, reporting, duplicate handling, offline recovery, exploration, tracking, feedback and preferences. The 15 allocations are provisionally accepted; detailed formulations and reconciliation remain pending.

- Batch 04B drafts [20 authority user journeys](../workflows/authority-user-journeys.md), AJ01–AJ20, with incident, inspection, maintenance, resource and analytical flows. Detailed approval and reconciliation remain pending. The [authority reconciliation topics](../workflows/authority-user-journeys.md#reconciliation-and-outstanding-decisions) preserve the seven Batch 03C and seven Batch 04A topics and identify inspection-assignment, work-order, relationship, reopening and resource-editing gaps.
- Batch 04C drafts [10 moderation and verification journeys](../workflows/moderation-user-journeys.md), MJ01–MJ10, covering queue review, human verification, limited pothole AI assistance, report decisions, duplicate correction, evidence privacy, trust, appeals and quality analysis. Detailed approval and reconciliation remain pending. Seven moderation topics preserve all earlier open items; later milestones below complete the remaining draft specification.

## Documentation batches

| Batch | Scope |
| --- | --- |
| 01 | [Reporting taxonomy](reporting-taxonomy.md) and [incident lifecycle](../workflows/incident-lifecycle.md) |
| 02 | [Functional requirements](functional-requirements.md) · Batch 02A covers module scope and ID allocations |
| 02B | [Citizen functional requirements](citizen-functional-requirements.md) · Parts 1 and 2 drafted, pending detailed product-owner approval |
| 02C.1 | [Authority functional requirements, Part 1](authority-functional-requirements.md) · Drafted, pending detailed product-owner approval |
| 02C.2 | [Authority functional requirements, Part 2](authority-functional-requirements.md#a04--geospatial-intelligence) · Drafted, pending detailed product-owner approval |
| 02C.3 | [Authority functional requirements, Part 3](authority-functional-requirements.md#a07--resource-management) · Drafted, pending detailed product-owner approval |
| 02C.4 | [Authority functional requirements, Part 4](authority-functional-requirements.md#a10--administration) · Completes the authority draft, pending detailed product-owner approval |
| 02D | [Shared functional requirements](shared-functional-requirements.md) · Completes Batch 02 drafting, pending detailed product-owner approval and final reconciliation |
| 03 | Roles, permissions and governance |
| 03A | [Role definitions and access control architecture](roles-and-access-control.md) · Drafted, pending detailed product-owner approval |
| 03B | [Granular permissions matrix and operational restrictions](permissions-matrix.md) · Drafted, pending detailed product-owner approval |
| 03C | [Access control](access-control-requirements.md) and [governance](governance-requirements.md) extensions · Completes Batch 03 drafting, pending detailed product-owner approval and final reconciliation |
| 04 | User journeys and maintenance workflows |
| 04A | [Citizen user journeys and workflows](../workflows/citizen-user-journeys.md) · Drafted, pending detailed product-owner approval and reconciliation |
| 04B | [Authority user journeys and operational workflows](../workflows/authority-user-journeys.md) · Drafted, pending detailed product-owner approval and reconciliation |
| 04C | [Moderation and verification user journeys](../workflows/moderation-user-journeys.md) · Drafted, pending detailed product-owner approval and reconciliation |
| 04D | [Governance user journeys](../workflows/governance-user-journeys.md) · 14 proposed journeys, 59 total |
| 04E | [Lifecycle reconciliation](../workflows/incident-lifecycle.md#batch-04e-proposed-reconciliation) and [18 data integrity extensions](data-integrity-requirements.md) · Proposed |
| 05 | [Information architecture](../architecture/information-architecture.md) and [479 interface specifications](interface-inventory.md) · Proposed allocations |
| 06 | [Analytics and intelligence](../analytics/analytics-and-intelligence.md) and [39 metric definitions](../analytics/metric-catalogue.md) · Proposed |
| 07 | [Traceability and reconciliation](traceability-and-reconciliation.md), [decision register](decision-register.md) and [implementation readiness](../implementation/readiness.md) · Draft complete; approvals remain open |

## Consolidated specification status

Batches 04D, 04E, 05, 06 and 07 are drafted. The register now accounts for 380 baseline requirements, 63 separate extensions, 22 categories, 15 roles, 115 unchanged permissions, 32 unchanged access scenarios, 59 journeys, 479 proposed interface specifications and 39 proposed metric definitions. The [decision register](decision-register.md) consolidates all 29 earlier reconciliation topics into 23 overlapping issues and adds seven programme decisions. The original F1–F60 source remains unavailable; complete source reconciliation cannot be certified.

Detailed approval, interface/route allocations, transition grants, policies, metric definitions and production integrations remain pending. The current status is documentation completion, not implemented workflows or blanket approval. Historical “future batch” statements in protected source documents record their original milestones. Use this index and [readiness](../implementation/readiness.md) for current status. The next recommended milestone is frontend module architecture and foundation implementation; it has not begun.

## Maintenance

Update this register when an approved decision changes a requirement, a dependency is resolved or delivery evidence changes. Preserve stable identifiers and record the decision source, affected requirements and any open follow-up. Update implementation progress when verified delivery changes. Add links for later batches when their documents exist, and check relative links when moving or renaming a file.
