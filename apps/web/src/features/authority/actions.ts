import type { PermissionId } from "@/features/authentication/permission-catalogue";
import type { MockSession } from "@/features/authentication/models";
import { active, allowed, readable, type Item, type Kind, policyFamilies } from "./domain";
export type Field =
  | "title"
  | "date"
  | "type"
  | "candidate"
  | "evidence"
  | "severity"
  | "priority"
  | "link"
  | "quantity"
  | "category"
  | "cost"
  | "percent"
  | "until"
  | "audience"
  | "road"
  | "version"
  | "role"
  | "dependency"
  | "target"
  | "policy"
  | "permission"
  | "delivery"
  | "scope";
export type Operation = { label: string; permission: PermissionId; next?: string; fields: Field[] };
const configure: PermissionId[] = [
  "taxonomy.configure",
  "report_forms.configure",
  "routing.configure",
  "severity_policy.configure",
  "priority_policy.configure",
  "service_levels.configure",
  "routing.configure",
  "routing.configure",
  "report_forms.configure",
  "platform_features.configure",
];
export function root(kind: Kind): Item {
  return {
    kind,
    id: "new",
    org: "org-coastal",
    zone: "area-coastal",
    group: "",
    state: "New",
    title: "New record",
    version: 0,
    day: "",
    links: [],
    assigned: [],
  };
}
export function operations(session: MockSession, r: Item) {
  const list: Operation[] = [];
  const add = (label: string, permission: PermissionId, next?: string, ...fields: Field[]) => {
    if (allowed(session, permission, r, true)) list.push({ label, permission, next, fields });
  };
  const st = r.state,
    actor = session.identity.id;
  if (r.id === "new") {
    switch (r.kind) {
      case "assets":
        add("Register asset", "assets.create", "Unknown", "title", "category", "road");
        break;
      case "maintenance":
        add("Create work order", "work_orders.create", "Open", "title", "type", "link");
        break;
      case "organizations":
        add("Propose organisation", "organizations.create", "Proposed", "title");
        break;
      case "users":
        add("Invite member", "authority_invitations.create", "Invitation pending", "title", "role");
        break;
      case "communications":
        add("Draft message", "communications.draft", "Draft", "title", "audience");
        break;
      case "governance":
        if (allowed(session, "exceptional_access.request", { ...r, dueTime: "2099-01-01" }, true))
          list.push({
            label: "Request exceptional access",
            permission: "exceptional_access.request",
            fields: ["title", "scope", "until"],
            next: "Requested",
          });
        break;
    }
    return list;
  }
  if (!readable(session, r)) return [];
  if (r.inbound) {
    if (st === "Pending review") {
      if (r.kind === "incidents") {
        add("Accept transfer", "incidents.transfer", "Accepted");
        add("Reject transfer", "incidents.transfer", "Rejected");
        add("Request clarification", "incidents.transfer", "Clarification requested");
        add("Dispute responsibility", "incidents.transfer", "Disputed");
      } else {
        add("Approve loan", "resource_allocations.edit", "Allocated");
        add("Decline loan", "resource_allocations.edit", "Declined");
      }
    }
    if (r.kind === "incidents") add("Coordination note", "incident_notes.create");
    return list;
  }
  if (r.transfer === "Accepted") {
    add("Coordination note", "incident_notes.create");
    return list;
  }
  switch (r.kind) {
    case "incidents":
      if (st === "Verified") add("Run routing simulation", "routing.simulate", "Routed");
      if (st === "Routed") add("Acknowledge", "incidents.acknowledge", "Acknowledged");
      if (st === "Acknowledged")
        add(
          "Schedule assessment",
          "inspections.schedule",
          "Assessment scheduled",
          "date",
          "candidate",
        );
      if (st === "Assessment scheduled") {
        add("Assess severity", "incident_severity.assess", undefined, "severity");
        add("Prioritize", "incident_priority.assess", "Prioritized", "priority");
      }
      if (st === "Prioritized")
        add("Assign responsibility", "incidents.assign", "Assigned", "candidate");
      if (st === "Assigned") add("Confirm schedule", "incident_status.change", "Repair scheduled");
      if (st === "Repair scheduled") add("Confirm start", "incident_status.change", "In progress");
      if (st === "In progress")
        add("Record repair completion", "incident_status.change", "Repair completed");
      if (st === "Repair completed")
        add("Verify resolution", "incident_resolution.verify", "Resolution verified", "evidence");
      if (st === "Resolution verified") add("Close incident", "incidents.close", "Closed");
      if (st === "Duplicate") add("Reverse merge", "incident_merges.reverse");
      if (["Assigned", "Repair scheduled", "In progress"].includes(st)) {
        add("Pause incident", "incident_status.change", "On hold");
        add("Await materials", "incident_status.change", "Awaiting resources");
      }
      if (["On hold", "Awaiting resources"].includes(st))
        add("Resume coordination", "incident_status.change");
      if (active(r)) {
        if (r.priority)
          add("Override priority", "incident_priority.override", undefined, "priority");
        if (r.assigned.length) add("Hand over", "incidents.assign", undefined, "candidate");
        add("Coordination note", "incident_notes.create");
        add("Request missing information", "incident_notes.create");
        add("Flag safety concern", "incident_notes.create");
        add("Review location and category", "incident_notes.create");
        add("Escalate", "incidents.escalate");
        if (!r.slip) add("Request transfer", "incidents.transfer", undefined, "target");
        if (["Disputed", "Clarification requested"].includes(r.transfer ?? ""))
          add("Clarify responsibility", "incidents.transfer", undefined, "scope");
        if (r.category === "RW20") {
          add("Reconfirm hazard", "incident_notes.create");
          add("Expire temporary hazard", "temporary_hazards.expire", "Expired", "evidence");
        }
        add("Merge same defect", "incidents.merge", "Duplicate", "link");
      }
      break;
    case "inspections":
      if (st === "Scheduled") add("Begin inspection", "inspections.record", "On site");
      if (st === "On site") {
        add("Record finding", "inspections.record", "Finding open", "evidence");
        add("Record safety concern", "inspections.record", "Finding open", "evidence");
      }
      if (st === "Finding open") {
        add("Complete inspection", "inspections.record", "Completed", "evidence");
        add("Schedule reinspection", "inspections.schedule", "Scheduled", "date", "candidate");
      }
      if (st === "Completed") add("Request follow-up", "inspections.record", "Finding open");
      break;
    case "assets":
      add("Correct asset", "assets.edit", undefined, "title", "road", "category");
      add("Record condition review", "assets.edit", "Assessment requested");
      add("Request ownership review", "assets.edit", undefined, "scope");
      add("Plan inspection", "inspections.schedule", undefined, "date", "candidate");
      break;
    case "maintenance":
      if (
        [
          "Open",
          "Assigned",
          "Scheduled",
          "Awaiting resources",
          "On hold",
          "Rework requested",
        ].includes(st)
      ) {
        add("Assign work", "work_orders.assign", "Assigned", "candidate");
        if (r.assigned.length)
          add("Schedule work", "maintenance_schedules.edit", "Scheduled", "date", "dependency");
        add("Link record", "work_orders.edit", undefined, "link");
        add("Estimate cost", "cost_estimates.edit", undefined, "cost");
        add("Define work requirements", "work_orders.edit", undefined, "priority", "scope");
        add("Allocate resource", "resource_allocations.edit", undefined, "link", "quantity");
        add("Cancel order", "work_orders.cancel", "Cancelled");
      }
      if (["Scheduled", "Rework requested"].includes(st))
        add("Start work", "work_progress.record", "In progress", "evidence");
      if (["Assigned", "Scheduled", "In progress"].includes(st)) {
        add("Await resources", "work_orders.hold", "Awaiting resources");
        add("Record delay", "work_orders.hold", "On hold");
      }
      if (st === "In progress") {
        add("Record progress", "work_progress.record", undefined, "percent");
        add("Record consumption", "material_consumption.record", undefined, "quantity", "link");
        add("Submit completion", "work_completion.submit", "Awaiting verification", "evidence");
      }
      if (st === "Awaiting verification") {
        add("Approve repair", "repair_completion.approve", "Verified", "evidence");
        add("Return for rework", "repair_completion.return", "Rework requested");
      }
      if (st !== "Cancelled") add("Record expenditure", "expenditure.record", undefined, "cost");
      break;
    case "resources":
      add(
        st === "Available" ? "Mark unavailable" : "Restore availability",
        "teams.edit",
        st === "Available" ? "Unavailable" : "Available",
      );
      if (r.group === "Equipment") {
        if (!r.slip) add("Request Inland loan", "resource_allocations.edit", undefined, "quantity");
        if (r.borrowed) add("Return loan", "resource_allocations.edit");
      }
      add("Update capacity", "teams.edit", undefined, "quantity");
      break;
    case "verification":
      if (["Under verification", "Information requested", "Escalated"].includes(st)) {
        add("Verify report", "reports.verify", "Verified");
        add("Request information", "report_evidence.request", "Information requested");
        add("Reject report", "reports.reject", "Rejected");
        add("Reclassify", "reports.reclassify", undefined, "category");
        add("Correct reported location", "reports.verify", undefined, "road");
        add("Escalate review", "reports.verify", "Escalated");
        add("Assess evidence", "evidence_quality.assess");
        if (r.category === "RW01") add("Record AI disagreement", "evidence_quality.assess");
      }
      if (st === "Verified") {
        add("Approve new incident", "reports.approve", "Approved");
        add("Associate same issue", "report_associations.edit", "Associated", "link");
      }
      if (st === "Appealed" && actor !== r.decisionBy) {
        add("Uphold decision", "appeals.decide", "Rejected");
        add("Return for review", "appeals.decide", "Under verification");
      }
      if (st === "Rejected") add("Correct decision", "reports.verify", "Under verification");
      add("Flag privacy issue", "evidence_privacy.review");
      add("Review masking", "evidence_privacy.review");
      add("Report processing failure", "evidence_privacy.review");
      if (
        r.evidenceStatus === "Masking reviewed" &&
        allowed(session, "evidence_unredacted.view", r, false, "mask-review")
      )
        list.push({
          label: "Inspect original for masking",
          permission: "evidence_unredacted.view",
          fields: [],
        });
      if (r.restriction === "Execution pending")
        add("Simulate restriction", "reporting_restrictions.apply");
      if (r.restriction === "Restricted in simulation")
        add("Lift simulated restriction", "reporting_restrictions.apply");
      add("Request restriction review", "reporter_trust.review");
      if (r.restriction === "Requested" && r.reviewer !== actor)
        add("Refer restriction for execution", "reporting_restrictions.apply");
      break;
    case "organizations":
      if (st === "Pending approval") break;
      if (r.group === "Jurisdiction")
        add("Propose coverage change", "jurisdictions.configure", "Pending approval", "scope");
      else add("Request lifecycle change", "organizations.edit", "Pending approval");
      break;
    case "users":
      if (st === "Active") {
        add("Suspend access", "authority_accounts.suspend", "Suspended");
        add("Propose delegated permission", "roles.configure", "Pending review", "permission");
        add("Propose role change", "roles.configure", "Pending review", "role");
      }
      if (st === "Active")
        add("Propose revocation", "roles.configure", "Pending review", "permission");
      if (st === "Execution pending" && r.approvedBy === actor)
        add("Apply reviewed change", "access_grants.assign", "Active");
      if (st === "Pending review") add("Decline change", "access_grants.assign", "Active");
      if (st === "Pending review")
        add("Review delegated grant", "access_grants.assign", "Execution pending");
      if (st === "Activation pending")
        add("Provision membership", "access_grants.assign", "Active");
      if (st === "Review requested")
        add("Restore reviewed account", "access_grants.assign", "Active");
      if (st === "Invitation pending")
        add("Review invitation", "authority_invitations.create", "Activation pending");
      if (st === "Suspended")
        add("Request reactivation", "authority_invitations.create", "Review requested");
      break;
    case "policies": {
      const p = configure[policyFamilies.indexOf(r.group)];
      if (!p) break;
      if (st === "Active")
        add(
          "Draft revision",
          p,
          "Draft",
          ...(["Taxonomy", "Reporting fields"].includes(r.group) ? ["category" as const] : []),
          "policy",
        );
      if (st === "Draft") add("Edit proposal", p, "Draft", "policy");
      if (st === "Draft") add("Validate draft", p, "Validated");
      if (st === "Validated") add("Simulate change", p, "Simulated");
      if (st === "Simulated") add("Submit for approval", p, "Pending review");
      if (st === "Pending review" && r.proposedBy !== actor) {
        add("Approve version", "configuration.approve", "Approved");
        add("Return revision", "configuration.approve", "Draft");
      }
      if (st === "Approved" && actor !== r.approvedBy)
        add("Request activation", p, "Activation pending");
      if (["Activation pending", "Activation failed"].includes(st) && actor === r.approvedBy)
        add("Execute approved activation", "configuration.approve", "Active", "delivery");
      if (st === "Active" && r.live && r.live > 1)
        add("Request rollback", p, "Rollback pending", "version");
      if (st === "Rollback pending")
        add("Approve rollback", "configuration.approve", "Rollback approved");
      if (st === "Rollback approved" && actor === r.approvedBy)
        add("Execute rollback", "configuration.rollback", "Active");
      break;
    }
    case "communications":
      if (st === "Draft") add("Submit message", "communications.draft", "Pending review");
      if (st === "Pending review" && actor !== r.proposedBy)
        add("Approve dispatch", "communications.publish", "Delivery unavailable");
      break;
    case "platform":
      if (st !== "Review requested")
        add("Request recovery review", "integration_recovery.request", "Review requested");
      break;
    case "governance":
      if (r.group === "Exceptional access" && st === "Requested")
        add("Review exceptional access", "exceptional_access.approve", "Execution pending");
      if (st === "Decision pending") {
        const permission =
          r.group === "Privacy request"
            ? "data_subject_requests.review"
            : "privacy_governance.review";
        add("Withhold release", permission, "Withheld");
        add("Refer for trusted execution", permission, "Execution pending", "scope");
      }
      if (r.group === "Exceptional access" && st === "Requested")
        add("Deny exception", "exceptional_access.approve", "Denied");
      if (st === "Response requested")
        add("Record response", "accountability.review", "Reviewed", "scope");
      if (st === "Pending review") {
        if (r.group === "Privacy request")
          add("Review privacy request", "data_subject_requests.review", "Decision pending");
        else if (["Retention", "Disclosure"].includes(r.group))
          add("Record privacy review", "privacy_governance.review", "Decision pending");
        else if (r.group === "Aggregate publication")
          add("Approve aggregate review", "aggregate_publication.approve", "Publication pending");
        else add("Review responsibility", "accountability.review", "Response requested");
      }
  }
  return list;
}
