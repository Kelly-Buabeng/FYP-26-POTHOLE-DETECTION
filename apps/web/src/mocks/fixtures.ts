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
export const personas = {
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
