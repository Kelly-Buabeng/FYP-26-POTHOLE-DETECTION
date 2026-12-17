import { permissionCatalogue, type PermissionId } from "./permission-catalogue";
import type { MockSession } from "./models";

export interface AccessTarget {
  id: string;
  organizationId: string | null;
  jurisdictionId?: string;
  ownerId?: string;
  assigneeIds?: string[];
  completedBy?: string;
  requestedBy?: string;
  beneficiaryId?: string;
}
export interface AccessRequest {
  permission: PermissionId;
  session: MockSession | null;
  target: AccessTarget;
  fields: string[];
  now: number;
  // Future service assertions, never inferred from UI visibility or role seniority.
  facts?: Readonly<Record<string, boolean>>;
}
export type AccessResult = { allowed: true } | { allowed: false; reason: string };
const supported = new Set<PermissionId>([
  "public_information.view",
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
  "authority_workspace.view",
  "incidents.view",
  "repair_completion.approve",
  "access_grants.assign",
  "work_progress.record",
]);
export function evaluateAccess(r: AccessRequest): AccessResult {
  const deny = (reason: string): AccessResult => ({ allowed: false, reason });
  if (!supported.has(r.permission)) return deny("unresolved-action");
  if (r.permission === "public_information.view")
    return r.facts?.PUB === true ? { allowed: true } : deny("publication-required");
  const s = r.session;
  if (!s || s.identity.status !== "active" || !(Date.parse(s.expiresAt) > r.now))
    return deny("session-required");
  if (
    s.audience === "authority" &&
    (!s.invitationComplete ||
      !s.mfaComplete ||
      !s.organizationId ||
      !s.memberships.some((m) => m.active && m.organizationId === s.organizationId))
  )
    return deny("membership-or-mfa-required");
  if (r.target.organizationId !== s.organizationId) return deny("organization-mismatch");
  if (
    (r.permission.startsWith("citizen_") || r.permission === "personal_data.export") !==
    (s.audience === "citizen")
  )
    return deny("audience-mismatch");
  if (s.audience === "citizen" && s.organizationId !== null)
    return deny("personal-context-required");
  if (
    (["incidents.view", "repair_completion.approve", "work_progress.record"].includes(
      r.permission,
    ) ||
      (r.permission === "citizen_infrastructure.view" && r.target.id !== "workspace")) &&
    !r.target.jurisdictionId
  )
    return deny("geography-required");
  if (!r.fields.length) return deny("field-scope-required");
  const rule = permissionCatalogue[r.permission];
  const grants = s.grants.filter(
    (g) =>
      g.permission === r.permission &&
      s.identity.roles.includes(g.role) &&
      (s.audience !== "authority" ||
        s.memberships.some(
          (m) => m.active && m.organizationId === s.organizationId && m.role === g.role,
        )) &&
      ([...rule.allowed, ...rule.conditional] as readonly string[]).includes(g.role) &&
      g.organizationId === s.organizationId &&
      Date.parse(g.validUntil) > r.now &&
      g.recordIds.includes(r.target.id) &&
      r.fields.every((f) => g.fields.includes(f)) &&
      (!r.target.jurisdictionId || g.jurisdictionIds.includes(r.target.jurisdictionId)),
  );
  if (!grants.length) return deny("explicit-scoped-grant-required");
  for (const condition of rule.conditions) {
    if (condition === "OWN") {
      if (r.target.ownerId !== s.identity.id) return deny("ownership-required");
    } else if (condition === "ASSIGN") {
      if (!r.target.assigneeIds?.includes(s.identity.id)) return deny("assignment-required");
    } else if (condition === "INDEP") {
      if (!r.target.completedBy || r.target.completedBy === s.identity.id)
        return deny("independent-review-required");
    } else if (condition === "GRANT") {
      if (
        !r.target.beneficiaryId ||
        r.target.beneficiaryId === s.identity.id ||
        !r.target.requestedBy ||
        r.target.requestedBy === s.identity.id ||
        r.facts?.GRANT !== true
      )
        return deny("independent-delegation-required");
    } else if (r.facts?.[condition] !== true) return deny("condition-required:" + condition);
  }
  return { allowed: true };
}
