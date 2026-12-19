import type { PermissionId } from "@/features/authentication/permission-catalogue";
import type { MockSession } from "@/features/authentication/models";
import { evaluateAccess } from "@/features/authentication/access";
import type { Place } from "@/features/citizen/service";
import { simulationTime } from "@/config/environment";
export const modules = {
  intelligence: ["Analytics", "analytics.view"],
  reports: ["Reports", "analytics.view"],
  incidents: ["Incidents", "incidents.view"],
  maps: ["Incident map", "geospatial.view"],
  inspections: ["Inspections", "incidents.view"],
  maintenance: ["Maintenance", "work_orders.view"],
  schedule: ["Schedule", "work_orders.view"],
  assets: ["Assets", "assets.view"],
  resources: ["Resources", "resources.view"],
  verification: ["Review queue", "moderation.view"],
  organizations: ["Organisations", "organizations.view"],
  users: ["Users and access", "authority_users.view"],
  policies: ["Policies", "configuration.approve"],
  communications: ["Communications", "communications.draft"],
  platform: ["Platform", "platform_monitoring.view"],
  governance: ["Governance", "oversight.view"],
  audit: ["Audit history", "audit.view"],
} as const satisfies Record<string, [string, PermissionId]>;
export type Module = keyof typeof modules;
export type Kind = Exclude<Module, "intelligence" | "reports" | "maps" | "schedule" | "audit">;
export type History = {
  actor: string;
  at: string;
  before: string;
  after: string;
  action: string;
  reason: string;
  version: number;
  scope: string;
  record: string;
  id: string;
  policy: string;
};
export type Item = {
  kind: Kind;
  id: string;
  title: string;
  state: string;
  group: string;
  org: string;
  zone: string;
  version: number;
  day: string;
  place?: Place;
  links: string[];
  assigned: string[];
  due?: string;
  priority?: string;
  owner?: string;
  note?: string;
  completedBy?: string;
  approvedBy?: string;
  proposedBy?: string;
  amount?: number;
  cost?: number;
  spentOn?: string;
  quantity?: number;
  used?: number;
  progress?: number;
  dependency?: string;
  category?: Place["category"];
  road?: string;
  proof?: string;
  source?: string;
  submitted?: number;
  unique?: number;
  verified?: boolean;
  mergedInto?: string;
  original?: string;
  trust?: string;
  evidenceStatus?: string;
  allocations?: Record<string, number>;
  assessed?: Place["severity"];
  reviewer?: string;
  demand?: string;
  permissions?: PermissionId[];
  restriction?: string;
  pausedFrom?: string;
  transfer?: string;
  transferBy?: string;
  desk?: string;
  inbound?: string;
  slip?: string;
  borrowed?: number;
  originalReview?: boolean;
  beforeProof?: string;
  afterProof?: string;
  quality?: string;
  confirmation?: boolean;
  resolved?: string;
  decided?: string;
  actualFinish?: string;
  finding?: string;
  logbook?: string[];
  versions?: { number: number; rule: string; category?: Item["category"] }[];
  live?: number;
  rollback?: number;
  proposal?: string;
  blocked?: boolean;
  consumed?: number;
  delayStart?: string;
  delays?: { from: string; to: string }[];

  evidenceCount?: number;
  safety?: string;

  closed?: string;
  ack?: string;
  previous?: string;
  started?: string;
  originalDue?: string;
  revision?: number;
  last?: string;
  appeal?: string;
  decisionBy?: string;
  dueTime?: string;
};
export const today = "2026-12-18";
export const severity = ["Minor", "Low", "Moderate", "High", "Critical"] as const;
export const area = "area-coastal",
  office = "org-coastal";
export const pathFor = (k: Module, id?: string) =>
  "/authority/" +
  ([
    "organizations",
    "users",
    "policies",
    "communications",
    "platform",
    "governance",
    "audit",
  ].includes(k)
    ? "management/"
    : k === "schedule"
      ? "maintenance/"
      : "") +
  k +
  (id ? "/" + encodeURIComponent(id) : "");
export function allowed(
  s: MockSession,
  p: PermissionId,
  r?: Item,
  write = false,
  purpose?: "report" | "mask-review",
) {
  const actor = s.identity.id;
  const incoming = s.organizationId === "org-inland",
    org = incoming ? "org-inland" : office,
    zone = incoming ? "area-inland" : area;
  if (s.organizationId !== org || (r && (r.org !== org || r.zone !== zone))) return false;
  const original = p === "evidence_unredacted.view";
  if (
    original &&
    (purpose !== "mask-review" || !r || r.kind !== "verification" || !r.assigned.includes(actor))
  )
    return false;
  const isReviewer = !!r && r.proposedBy !== actor && r.owner !== actor && r.decisionBy !== actor;
  return evaluateAccess({
    session: s,
    permission: p,
    fields: [
      purpose === "report"
        ? "export-summary"
        : original
          ? "mask-review"
          : write
            ? "decision"
            : "summary",
    ],
    now: Date.parse(simulationTime),
    target: {
      id: original ? r!.id : incoming ? "exchange-register" : "coastal-register",
      jurisdictionId: zone,
      organizationId: org,
      assigneeIds: r?.assigned,
      completedBy: r?.completedBy,
      requestedBy: r?.proposedBy,
      beneficiaryId: r?.owner,
    },
    facts: {
      ORG: true,
      EXP: purpose === "report",
      RESP: true,
      FIELDS: true,
      DELEG: true,
      SENS: true,
      FLOW: true,
      LOG: true,
      REVIEW: isReviewer,
      GRANT: isReviewer,
      APPEAL: isReviewer,
      EXCEPTION: !!r?.dueTime && Date.parse(r.dueTime) > Date.now(),
    },
  }).allowed;
}
export function visible(s: MockSession, k: Module, r?: Item) {
  if (s.organizationId === "org-inland")
    return (
      (k === "incidents" || k === "resources") &&
      (!r || !!r.inbound) &&
      allowed(s, modules[k][1], r)
    );
  if (r && (r.org !== office || r.zone !== area)) return false;
  const check = (id: PermissionId) =>
    allowed(s, id, r ?? row("incidents", "navigation", "", "", ""));
  switch (k) {
    case "verification":
      return r
        ? check("moderation.view")
        : allowed(s, "moderation.view", {
            ...row("verification", "probe", "", "", ""),
            assigned: [s.identity.id],
          });
    case "policies":
      return (
        check("configuration.approve") ||
        check("routing.configure") ||
        check("platform_features.configure")
      );
    case "communications":
      return check("communications.draft") || check("communications.publish");
    case "governance":
      return (
        check("oversight.view") ||
        check("privacy_governance.review") ||
        check("data_subject_requests.review") ||
        check("aggregate_publication.approve") ||
        check("exceptional_access.approve") ||
        (!r && s.identity.id === "coordinator") ||
        (!!r && r.owner === s.identity.id)
      );
    case "inspections":
      return (
        check("inspections.schedule") ||
        (s.identity.id === "surveyor" && (!r || check("inspections.record"))) ||
        (check("repair_completion.approve") && !!r)
      );
    case "maintenance":
    case "schedule":
      return (
        check("work_orders.view") &&
        (s.identity.id !== "crew" || !r || r.assigned.includes(s.identity.id))
      );
    default:
      return check(modules[k][1]);
  }
}
export function row(
  kind: Kind,
  id: string,
  title: string,
  group: string,
  state: string,
  rest: Partial<Item> = {},
): Item {
  return {
    kind,
    id,
    title,
    group,
    state,
    org: office,
    zone: area,
    version: 1,
    day: today,
    links: [],
    assigned: [],
    ...rest,
  };
}
export const closed = ["Closed", "Rejected", "Duplicate", "Expired"];
export const active = (r: Item) => !closed.includes(r.state);
export const units = ["planner", "crew"];
export const policyFamilies = [
  "Taxonomy",
  "Reporting fields",
  "Routing",
  "Severity",
  "Priority",
  "Service level",
  "Escalation",
  "Workflow",
  "Notifications",
  "Platform feature",
];
export function readable(s: MockSession, r: Item) {
  if (!visible(s, r.kind, r)) return false;
  if (s.identity.id === "custodian" && r.id !== "REV-306") return false;
  if (r.kind === "governance") {
    if (r.group === "Exceptional access")
      return r.owner === s.identity.id || allowed(s, "exceptional_access.approve", r);
    if (r.group === "Privacy request") return allowed(s, "data_subject_requests.review", r);
    if (["Retention", "Disclosure"].includes(r.group))
      return allowed(s, "privacy_governance.review", r);
    return allowed(s, "oversight.view", r) || allowed(s, "aggregate_publication.approve", r);
  }
  if (r.kind === "policies")
    return (r.group === "Platform feature") === s.identity.roles.includes("R14");
  return true;
}
