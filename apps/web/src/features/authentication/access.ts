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
  "incidents.close",
  "incidents.view",
  "repair_completion.approve",
  "access_grants.assign",
  "work_progress.record",
  "incidents.view",
  "incidents.acknowledge",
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
  "analytics.drilldown",
  "analytics.scenario",
  "analytics.export",
  "audit.export",
  "platform_reports.export",
  "incidents.export",
  "maintenance.export",
  "resources.export",
  "assets.export",
  "governance_reports.export",
  "evidence_unredacted.view",
  "evidence_redacted.view",
  "routing.simulate",
  "exceptional_access.request",
  "incident_severity.assess",
  "inspections.record",
  "assessments.record",
  "incident_resolution.verify",
  "repair_completion.approve",
  "repair_completion.return",
  "work_orders.create",
  "work_orders.edit",
  "work_orders.assign",
  "maintenance_schedules.edit",
  "work_progress.record",
  "work_orders.hold",
  "work_orders.cancel",
  "work_completion.submit",
  "assets.create",
  "assets.edit",
  "resources.view",
  "teams.edit",
  "resource_allocations.edit",
  "material_consumption.record",
  "resource_costs.view",
  "cost_estimates.edit",
  "expenditure.record",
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
  "severity_policy.configure",
  "priority_policy.configure",
  "service_levels.configure",
  "communications.draft",
  "data_subject_requests.review",
  "audit.view",
  "moderation.view",
  "reports.verify",
  "reports.approve",
  "reports.reject",
  "reports.reclassify",
  "report_evidence.request",
  "report_associations.edit",
  "evidence_quality.assess",
  "evidence_privacy.review",
  "reporter_trust.review",
  "incidents.merge",
  "temporary_hazards.expire",
  "appeals.decide",
  "incident_merges.reverse",
  "reporting_restrictions.apply",
  "oversight.view",
  "accountability.review",
  "coordination.review",
  "aggregate_publication.approve",
  "privacy_governance.review",
  "platform_monitoring.view",
  "integrations.view",
  "integration_recovery.request",
  "platform_features.configure",
  "exceptional_access.approve",
  "configuration.approve",
  "configuration.rollback",
  "communications.publish",
  "access_grants.assign",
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
