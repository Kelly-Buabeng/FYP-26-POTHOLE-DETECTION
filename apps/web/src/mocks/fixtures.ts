import type { MockSession, Organization } from "@/features/authentication/models";
import type { PermissionId, RoleId } from "@/features/authentication/permission-catalogue";
import type { Incident } from "@/features/incidents/models";
import type { CitizenReport, Evidence } from "@/features/reporting/models";
import type { InfrastructureAsset } from "@/features/assets/models";
import type { Inspection } from "@/features/inspections/models";
import type {
  WorkOrder,
  Assignment,
  RepairVerification,
  IncidentWorkLink,
} from "@/features/maintenance/models";
import type { Notification } from "@/features/notifications/models";
import type { ModerationCase } from "@/features/moderation/models";
import type { Jurisdiction, Responsibility } from "@/features/geospatial/models";
import { simulationTime } from "@/config/environment";
export const fixtureTime = simulationTime;
const validity = "2030-01-01T00:00:00Z"; // Synthetic validity only, not an approved session policy.
export const organizations: Organization[] = [
  { id: "org-coastal", name: "Synthetic Coastal Infrastructure Office", synthetic: true },
  { id: "org-inland", name: "Synthetic Inland Infrastructure Office", synthetic: true },
];
export const jurisdictions: Jurisdiction[] = [
  { id: "area-coastal", label: "Fictional Accra-area coverage", boundaryStatus: "synthetic" },
  { id: "area-inland", label: "Fictional Kumasi-area coverage", boundaryStatus: "synthetic" },
];
export const responsibilities: Responsibility[] = organizations.map((o, i) => ({
  organizationId: o.id,
  jurisdictionId: jurisdictions[i].id,
  validFrom: fixtureTime,
  validUntil: null,
  source: "synthetic",
}));
export const incidents: Incident[] = [
  {
    id: "incident-drain",
    version: 1,
    title: "Synthetic blocked drain near a fictional market",
    categoryId: "RW04",
    organizationId: "org-coastal",
    jurisdictionId: "area-coastal",
    stage: "Acknowledged",
    severity: null,
    priority: null,
    location: { latitude: 5.6037, longitude: -0.187, accuracyMetres: 80, source: "manual" },
    reportIds: ["report-one", "report-two"],
    assetId: "asset-drain",
    updatedAt: fixtureTime,
    source: "synthetic",
  },
  {
    id: "incident-surface",
    version: 1,
    title: "Synthetic surface defect on a fictional access road",
    categoryId: "RW01",
    organizationId: "org-inland",
    jurisdictionId: "area-inland",
    stage: "Under verification",
    severity: null,
    priority: null,
    location: { latitude: 6.6885, longitude: -1.6244, accuracyMetres: null, source: "manual" },
    reportIds: ["report-three"],
    assetId: null,
    updatedAt: fixtureTime,
    source: "synthetic",
  },
];
export const reports: CitizenReport[] = [
  {
    id: "report-one",
    version: 1,
    reporterId: "citizen-ama",
    categoryId: "RW04",
    subtypeLabel: "Blocked gutters",
    observedAt: fixtureTime,
    acceptedAt: fixtureTime,
    location: incidents[0].location,
    description: "Synthetic observation only.",
    incidentId: "incident-drain",
    state: "approved",
    evidenceIds: ["evidence-one"],
  },
  {
    id: "report-two",
    version: 1,
    reporterId: "citizen-kojo",
    categoryId: "RW04",
    subtypeLabel: null,
    observedAt: fixtureTime,
    acceptedAt: fixtureTime,
    location: incidents[0].location,
    description: "Independent synthetic confirmation.",
    incidentId: "incident-drain",
    state: "approved",
    evidenceIds: [],
  },
  {
    id: "report-three",
    version: 1,
    reporterId: "citizen-kojo",
    categoryId: "RW01",
    subtypeLabel: "Potholes",
    observedAt: fixtureTime,
    acceptedAt: fixtureTime,
    location: incidents[1].location,
    description: "Synthetic road observation.",
    incidentId: "incident-surface",
    state: "under-review",
    evidenceIds: [],
  },
];
export const evidence: Evidence[] = [
  {
    id: "evidence-one",
    reportId: "report-one",
    kind: "photo",
    capturedAt: null,
    originalReference: "synthetic:original-one",
    derivativeReference: "synthetic:redacted-one",
    privacyState: "processed",
    synthetic: true,
  },
];
export const assets: InfrastructureAsset[] = [
  {
    id: "asset-drain",
    version: 1,
    updatedAt: fixtureTime,
    name: "Synthetic drainage asset",
    organizationId: "org-coastal",
    jurisdictionId: "area-coastal",
    condition: { state: "unknown", reason: "No engineering assessment" },
  },
];
export const inspections: Inspection[] = [
  {
    id: "inspection-one",
    version: 1,
    updatedAt: fixtureTime,
    incidentId: "incident-drain",
    assetId: "asset-drain",
    organizationId: "org-coastal",
    state: "scheduled",
    inspectorId: "inspector-esi",
    findings: null,
  },
];
export const workOrders: WorkOrder[] = [
  {
    id: "work-one",
    version: 1,
    updatedAt: fixtureTime,
    organizationId: "org-coastal",
    assetId: "asset-drain",
    kind: "corrective",
    state: "completion-submitted",
  },
  {
    id: "work-preventive",
    version: 1,
    updatedAt: fixtureTime,
    organizationId: "org-coastal",
    assetId: "asset-drain",
    kind: "preventive",
    state: "created",
  },
];
export const workLinks: IncidentWorkLink[] = [
  {
    incidentId: "incident-drain",
    workOrderId: "work-one",
    coverage: "Synthetic partial drain clearance",
    unresolvedDefects: true,
  },
  {
    incidentId: "incident-drain",
    workOrderId: "work-preventive",
    coverage: "Synthetic follow-up asset inspection",
    unresolvedDefects: true,
  },
];
export const assignments: Assignment[] = [
  {
    id: "assignment-one",
    recordId: "work-one",
    userId: "contractor-kwame",
    organizationId: "org-coastal",
    assignedAt: fixtureTime,
  },
];
export const repairReviews: RepairVerification[] = [
  {
    id: "review-one",
    workOrderId: "work-one",
    completedBy: "contractor-kwame",
    reviewerId: "inspector-esi",
    state: "pending",
    evidenceIds: ["evidence-one"],
  },
];
export const notifications: Notification[] = [
  {
    id: "notification-one",
    recipientId: "citizen-ama",
    messageKey: "synthetic.acknowledged",
    entityId: "incident-drain",
    createdAt: fixtureTime,
    readAt: null,
  },
];
export const moderationCases: ModerationCase[] = [
  {
    id: "case-one",
    reportId: "report-three",
    reviewerId: null,
    state: "open",
    decision: null,
    auditReferenceId: null,
  },
];
export const incidentFields = ["id", "title", "categoryId", "stage", "updatedAt"];
function session(
  id: string,
  name: string,
  role: RoleId,
  org: string | null,
  permissions: PermissionId[],
): MockSession {
  return {
    identity: { id, displayName: name, status: "active", roles: [role] },
    audience: org ? "authority" : "citizen",
    organizationId: org,
    memberships: org ? [{ organizationId: org, active: true, role }] : [],
    invitationComplete: true,
    mfaComplete: true,
    expiresAt: validity,
    revision: 0,
    grants: permissions.map((permission) => ({
      permission,
      role,
      organizationId: org,
      jurisdictionIds: org === "org-inland" ? ["area-inland"] : ["area-coastal"],
      recordIds: ["workspace", "incident-drain", "report-one", "work-one", "grant-request"],
      fields: [...incidentFields, "workspace", "decision"],
      validUntil: validity,
    })),
  };
}
// Each development identity has a named, limited portfolio. Existing probe identities stay narrow.
function desk(id: string, name: string, role: RoleId, permissions: PermissionId[]) {
  const context = session(id, name, role, "org-coastal", [
    "authority_workspace.view",
    ...permissions,
  ]);
  for (const grant of context.grants)
    if (grant.permission !== "authority_workspace.view") {
      grant.recordIds = ["coastal-register"];
      grant.fields = grant.permission.endsWith(".export")
        ? ["summary", "export-summary"]
        : ["summary", "decision"];
    }
  return context;
}
// Receiving desks get only addressed exchange slips, never the sending register.
function receiving(id: string, role: RoleId, permissions: PermissionId[]) {
  const s = session(
    id,
    role === "R03" ? "Abena · Inland transfers" : "Ebo · Inland equipment",
    role,
    "org-inland",
    ["authority_workspace.view", ...permissions],
  );
  for (const g of s.grants)
    if (g.permission !== "authority_workspace.view") {
      g.recordIds = ["exchange-register"];
      g.fields = ["summary", "decision"];
    }
  return s;
}
function reviewDesk() {
  const s = desk("custodian", "Adwoa · Evidence custody", "R10", [
    "moderation.view",
    "evidence_redacted.view",
    "evidence_privacy.review",
    "evidence_unredacted.view",
  ]);
  for (const g of s.grants)
    if (g.permission === "evidence_unredacted.view") {
      g.recordIds = ["REV-306"];
      g.fields = ["mask-review"];
    }
  return s;
}
export const personas = {
  receiver: receiving("receiver", "R03", [
    "incidents.view",
    "incidents.transfer",
    "incident_notes.create",
  ]),
  lender: receiving("lender", "R05", ["resources.view", "resource_allocations.edit"]),
  custodian: reviewDesk(),
  technical: desk("technical", "Esi · Service reporting", "R14", [
    "platform_monitoring.view",
    "analytics.view",
    "platform_reports.export",
  ]),
  portfolio: desk("portfolio", "Naa · Coastal planning review", "R05", [
    "analytics.view",
    "analytics.scenario",
    "analytics.drilldown",
    "analytics.export",
    "geospatial.view",
    "incidents.view",
    "assets.view",
    "work_orders.view",
    "inspections.schedule",
    "resources.view",
    "resource_costs.view",
    "maintenance.export",
    "assets.export",
    "resources.export",
  ]),
  scrutiny: desk("scrutiny", "Yaw · Regional reporting", "R11", [
    "analytics.view",
    "analytics.drilldown",
    "analytics.export",
    "oversight.view",
    "governance_reports.export",
    "audit.view",
    "audit.export",
    "incidents.view",
    "incidents.export",
    "geospatial.view",
  ]),

  coordinator: desk("coordinator", "Akosua · Operations", "R03", [
    "incidents.view",
    "incidents.acknowledge",
    "incidents.close",
    "incidents.assign",
    "incidents.transfer",
    "incident_priority.assess",
    "incident_priority.override",
    "incident_notes.create",
    "incident_status.change",
    "incidents.escalate",
    "geospatial.view",
    "inspections.schedule",
    "assets.view",
    "work_orders.view",
    "analytics.view",
    "evidence_redacted.view",
    "routing.simulate",
    "exceptional_access.request",
  ]),
  surveyor: desk("surveyor", "Yaw · Inspector", "R04", [
    "incidents.view",
    "incident_severity.assess",
    "inspections.record",
    "assessments.record",
    "incident_resolution.verify",
    "repair_completion.approve",
    "repair_completion.return",
    "work_orders.view",
    "assets.view",
    "geospatial.view",
    "analytics.view",
    "evidence_redacted.view",
  ]),
  planner: desk("planner", "Afia · Maintenance", "R05", [
    "incidents.view",
    "work_orders.view",
    "work_orders.create",
    "work_orders.edit",
    "work_orders.assign",
    "maintenance_schedules.edit",
    "work_progress.record",
    "work_orders.hold",
    "work_orders.cancel",
    "work_completion.submit",
    "assets.view",
    "assets.create",
    "assets.edit",
    "inspections.schedule",
    "resources.view",
    "teams.edit",
    "resource_allocations.edit",
    "material_consumption.record",
    "resource_costs.view",
    "cost_estimates.edit",
    "expenditure.record",
    "geospatial.view",
    "analytics.view",
  ]),
  crew: desk("crew", "Kweku · Contractor", "R06", [
    "work_orders.view",
    "work_progress.record",
    "work_completion.submit",
    "material_consumption.record",
  ]),
  supervisor: desk("supervisor", "Efua · Supervisor", "R07", [
    "incidents.view",
    "work_orders.view",
    "repair_completion.approve",
    "repair_completion.return",
    "incident_resolution.verify",
    "resources.view",
    "assets.view",
    "analytics.view",
    "geospatial.view",
  ]),
  manager: desk("manager", "Kofi · Administration", "R08", [
    "organizations.view",
    "organizations.create",
    "organizations.edit",
    "jurisdictions.configure",
    "authority_users.view",
    "authority_invitations.create",
    "authority_accounts.suspend",
    "roles.configure",
    "taxonomy.configure",
    "report_forms.configure",
    "routing.configure",
    "routing.simulate",
    "severity_policy.configure",
    "priority_policy.configure",
    "service_levels.configure",
    "communications.draft",
    "data_subject_requests.review",
    "audit.view",
  ]),
  reviewer: desk("reviewer", "Ama · Verification", "R09", [
    "moderation.view",
    "reports.verify",
    "reports.approve",
    "reports.reject",
    "reports.reclassify",
    "report_evidence.request",
    "report_associations.edit",
    "evidence_quality.assess",
    "evidence_privacy.review",
    "evidence_redacted.view",
    "reporter_trust.review",
    "incidents.view",
    "incidents.merge",
    "temporary_hazards.expire",
    "analytics.view",
  ]),
  lead: desk("lead", "Kojo · Review lead", "R10", [
    "moderation.view",
    "reports.verify",
    "appeals.decide",
    "incidents.view",
    "incident_merges.reverse",
    "evidence_privacy.review",
    "evidence_redacted.view",
    "reporter_trust.review",
    "reporting_restrictions.apply",
    "audit.view",
    "analytics.view",
  ]),
  region: desk("region", "Esi · Regional oversight", "R11", [
    "oversight.view",
    "accountability.review",
    "coordination.review",
    "incidents.view",
    "assets.view",
    "work_orders.view",
    "analytics.view",
    "aggregate_publication.approve",
    "audit.view",
  ]),
  national: desk("national", "Ato · National oversight", "R12", [
    "oversight.view",
    "accountability.review",
    "coordination.review",
    "incidents.view",
    "assets.view",
    "work_orders.view",
    "analytics.view",
    "aggregate_publication.approve",
    "audit.view",
  ]),
  auditor: desk("auditor", "Delali · Audit", "R13", [
    "oversight.view",
    "audit.view",
    "accountability.review",
    "privacy_governance.review",
    "data_subject_requests.review",
    "analytics.view",
  ]),
  platform: desk("platform", "Adjoa · Platform", "R14", [
    "platform_monitoring.view",
    "integrations.view",
    "integration_recovery.request",
    "platform_features.configure",
    "audit.view",
  ]),
  governor: desk("governor", "Yaw · Governance", "R15", [
    "exceptional_access.approve",
    "data_subject_requests.review",
    "privacy_governance.review",
    "audit.view",
  ]),
  approver: desk("approver", "Yaa · Approvals", "R08", [
    "configuration.approve",
    "configuration.rollback",
    "communications.publish",
    "access_grants.assign",
    "authority_users.view",
    "organizations.view",
    "audit.view",
  ]),
  controller: desk("controller", "Kobina · Technical review", "R14", [
    "configuration.approve",
    "configuration.rollback",
    "platform_monitoring.view",
    "audit.view",
  ]),
  citizen: session("citizen-ama", "Ama (fictional)", "R02", null, [
    "citizen_reports.view",
    "citizen_reports.create",
    "citizen_evidence.submit",
    "citizen_reports.withdraw",
    "citizen_confirmations.create",
    "citizen_review.request",
    "citizen_incidents.follow",
    "citizen_notifications.manage",
    "citizen_links.share",
    "citizen_account.manage",
    "citizen_account.delete",
    "personal_data.export",
    "citizen_infrastructure.view",
  ]),
  contractor: session("contractor-kwame", "Kwame (fictional)", "R06", "org-coastal", [
    "authority_workspace.view",
    "work_progress.record",
  ]),
  officer: session("officer-kofi", "Kofi (fictional)", "R03", "org-coastal", [
    "authority_workspace.view",
    "incidents.view",
  ]),
  inspector: session("inspector-esi", "Esi (fictional)", "R04", "org-coastal", [
    "authority_workspace.view",
    "repair_completion.approve",
  ]),
  administrator: session("admin-adwoa", "Adwoa (fictional)", "R08", "org-coastal", [
    "authority_workspace.view",
    "access_grants.assign",
  ]),
  superAdmin: session("admin-abena", "Abena (fictional)", "R15", "org-coastal", []),
} satisfies Record<string, MockSession>;
export type PersonaId = keyof typeof personas;
// Separate fixture for service-assigned memberships. Never expand the single-office officer.
const offices = ["org-coastal", "org-inland"] as const;
export function resolvePersona(
  id: string | null,
  organization?: string | null,
): MockSession | null {
  if (id === "multi") {
    const office = offices.find((o) => o === (organization ?? offices[0]));
    if (!office) return null;
    const scoped = session("multi", "Adjoa (fictional)", "R03", office, [
      "authority_workspace.view",
      "incidents.view",
    ]);
    scoped.memberships = offices.map((organizationId) => ({
      organizationId,
      role: "R03",
      active: true,
    }));
    for (const grant of scoped.grants)
      grant.recordIds = [
        "workspace",
        office === "org-coastal" ? "incident-drain" : "incident-surface",
      ];
    return scoped;
  }
  const found =
    id &&
    (Object.hasOwn(personas, id)
      ? personas[id as PersonaId]
      : Object.values(personas).find((p) => p.identity.id === id));
  return found ? structuredClone(found) : null;
}
