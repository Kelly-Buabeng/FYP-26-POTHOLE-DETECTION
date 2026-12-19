import { participation } from "./participation";
import { type Criteria, validWindow } from "./filters";
import { personas } from "@/mocks/fixtures";
function personasForRole(role: string) {
  return Object.values(personas)
    .filter((p) => p.identity.roles.some((r) => r === role))
    .flatMap((p) => p.grants.map((g) => g.permission));
}
import { evaluateAccess } from "@/features/authentication/access";
import { simulationTime } from "@/config/environment";
import { z } from "zod";
import type { MockSession } from "@/features/authentication/models";
import { places, publishOutcome } from "@/features/citizen/service";
import { categoryIds } from "@/features/reporting/taxonomy";
import type { Incident } from "@/features/incidents/models";
import {
  allowed,
  active,
  readable,
  visible,
  units,
  office,
  severity,
  row,
  today,
  type History,
  type Item,
  type Kind,
} from "./domain";
import { operations, root, type Field } from "./actions";
import { intake, sample } from "./seed";

export type Values = Partial<Record<Field, string>>;
export type Command = {
  id: string;
  kind: Kind;
  version: number;
  action: string;
  reason: string;
  values: Values;
  key: string;
};
export type Snapshot = {
  rows: Item[];
  history: History[];
  totalReports: number | null;
  daily: Record<string, number>;
  stamp: string;
};
function requireFact(ok: unknown, message: string): asserts ok {
  if (!ok) throw Error(message);
}
const unique = (ids: string[]) => Array.from(new Set(ids));
export function choices(field: Field, r: Item, action: string, rows: Item[]): string[] | undefined {
  switch (field) {
    case "delivery":
      return ["Activate", "Simulate interruption"];
    case "severity":
      return [...severity];
    case "priority":
      return ["Urgent", "Next available", "Planned"];
    case "category":
      return [...categoryIds];
    case "candidate":
      return action === "Assign work"
        ? units
        : action.includes("inspection") || action === "Schedule assessment"
          ? ["surveyor"]
          : ["planner", "coordinator"];
    case "type":
      return ["Corrective", "Preventive", "Emergency"];
    case "permission":
      if (action === "Propose revocation")
        return r.permissions?.filter((p) => p !== "authority_workspace.view") ?? [];
      return (
        (
          {
            R03: ["incidents.view"],
            R04: ["inspections.record"],
            R05: ["work_orders.view"],
            R06: ["work_progress.record"],
          } as Record<string, string[]>
        )[r.group] ?? []
      );
    case "role":
      return ["R03", "R04", "R05", "R06"];
    case "audience":
      return ["Office members", "Following incident", "Saved areas"];
    case "target":
      return [
        "Responsibility review desk",
        "Inland office · overlap",
        "Inland office · no jurisdiction assigned",
      ];
    case "dependency":
      return rows
        .filter((v) => v.kind === "maintenance" && v.id !== r.id && v.state !== "Cancelled")
        .map((v) => v.id);
    case "link":
      return rows
        .filter(
          (v) =>
            v.id !== r.id &&
            (action === "Allocate resource"
              ? v.kind === "resources" && v.state === "Available"
              : action === "Record consumption"
                ? v.kind === "resources" && v.group === "Material" && r.links.includes(v.id)
                : r.kind === "maintenance"
                  ? ["incidents", "inspections", "assets"].includes(v.kind) && active(v)
                  : v.kind === "incidents" && active(v) && v.category === r.category),
        )
        .map((v) => v.id);
  }
}
function linked(all: Item[], record: Item, kind: Kind) {
  return all.filter(
    (v) => v.kind === kind && (record.links.includes(v.id) || v.links.includes(record.id)),
  );
}
export function createAuthorityService() {
  let records = sample(),
    events: History[] = [
      {
        actor: "planner",
        action: "Work scheduled",
        record: "WO-151",
        scope: office,
        id: "schedule-151",
        at: "2026-12-18T09:00:00Z",
        before: "Assigned",
        after: "Scheduled",
        reason: "Surface crew reserved for Castle Road",
        policy: "Demo v1",
        version: 1,
      },
    ],
    seq = 500;
  const receipts = new Map<string, { body: string; id: string }>();
  function valid(s: MockSession) {
    requireFact(
      evaluateAccess({
        session: s,
        permission: "authority_workspace.view",
        target: { id: "workspace", organizationId: s.organizationId },
        fields: ["workspace"],
        facts: { ORG: true },
        now: Date.parse(simulationTime),
      }).allowed,
      "No workspace access.",
    );
    requireFact(
      !records.some(
        (r) =>
          r.kind === "users" &&
          r.owner === s.identity.id &&
          (r.state === "Suspended" || r.state === "Review requested" || r.blocked),
      ),
      "This simulation membership has been suspended.",
    );
  }
  function read(s: MockSession): Snapshot {
    valid(s);
    intake(records);
    const scope = records.filter((r) => readable(s, r));
    const rows = scope.map((v) => {
      const r = structuredClone(v);
      if (r.kind === "incidents") {
        const sources = [
          r,
          ...records.filter(
            (other) => other.org === r.org && other.zone === r.zone && other.mergedInto === r.id,
          ),
        ];
        const reports = sources
          .flatMap((source) => linked(records, source, "verification"))
          .filter((t) => t.org === r.org && t.zone === r.zone);
        r.submitted = reports.length;
        if (allowed(s, "evidence_redacted.view", r))
          r.evidenceCount = reports.filter(
            (rep) => rep.proof && !rep.proof.startsWith("0 "),
          ).length;
        r.unique = new Set(reports.map((t) => t.owner).filter(Boolean)).size;
      }
      if (r.kind === "verification") {
        if (allowed(s, "reporter_trust.review", r) && r.owner) {
          const same = records.filter(
            (t) =>
              t.org === r.org &&
              t.zone === r.zone &&
              t.kind === "verification" &&
              t.owner === r.owner,
          );
          r.trust =
            same.length +
            " submissions in scope · " +
            same.filter((t) => t.state === "Rejected").length +
            " rejected. Review any pattern manually.";
        }
        delete r.owner;
      }
      if (r.kind === "verification")
        r.originalReview =
          !!r.originalReview &&
          r.decisionBy !== s.identity.id &&
          allowed(s, "evidence_unredacted.view", r, false, "mask-review");
      if (!allowed(s, "evidence_redacted.view", r)) {
        delete r.beforeProof;
        delete r.afterProof;
        delete r.proof;
      }
      if (r.kind === "policies") r.submitted = r.amount;
      if (r.kind === "incidents" && !allowed(s, "evidence_redacted.view", r)) delete r.proof;
      if (r.kind === "maintenance" && !allowed(s, "resources.view", r)) delete r.allocations;
      if (!allowed(s, "resource_costs.view", r)) {
        delete r.cost;
        delete r.amount;
      }
      if (
        r.kind === "verification" &&
        ["Privacy hold", "Processing failed"].includes(r.evidenceStatus ?? "")
      )
        delete r.proof;
      if (r.kind === "verification" && !allowed(s, "evidence_redacted.view", r)) delete r.proof;
      r.links = scope
        .filter(
          (other) =>
            other.id !== r.id && (r.links.includes(other.id) || other.links.includes(r.id)),
        )
        .map((other) => other.id);
      return r;
    });
    const audit = allowed(s, "audit.view");
    const history = events
      .filter(
        (e) => e.scope === s.organizationId && (scope.some((v) => v.id === e.record) || audit),
      )
      .map((e) => {
        const canRead = scope.some((v) => v.id === e.record);
        return {
          ...e,
          reason:
            canRead &&
            (audit || e.actor === s.identity.id) &&
            (!e.reason.includes("evidence ") || allowed(s, "evidence_redacted.view")) &&
            (!e.reason.includes("cost ") || allowed(s, "resource_costs.view"))
              ? e.reason
              : "Restricted note",
          actor: audit || e.actor === s.identity.id ? e.actor : "Office member",
          record: canRead || e.record === "Release log" ? e.record : "Restricted",
          before: canRead ? e.before : "Restricted",
          after: canRead || e.record === "Release log" ? e.after : "Restricted",
        };
      });
    const daily: Record<string, number> = {};
    const reports =
      allowed(s, "analytics.view") && allowed(s, "incidents.view")
        ? records.filter(
            (r) => r.kind === "verification" && r.org === office && r.zone === "area-coastal",
          )
        : null;
    for (const r of reports ?? []) daily[r.day] = (daily[r.day] ?? 0) + 1;
    return {
      rows,
      history,
      totalReports: reports?.length ?? null,
      daily,
      stamp:
        events.find(
          (e) =>
            e.scope === s.organizationId &&
            e.record !== "Release log" &&
            (audit || scope.some((r) => r.id === e.record)),
        )?.at ?? today + "T09:00:00Z",
    };
  }
  function execute(s: MockSession, c: Command) {
    valid(s);
    intake(records);
    const actor = s.identity.id,
      cmd = c.action,
      values = c.values,
      key = actor + "/" + c.key,
      body = JSON.stringify(c),
      cached = receipts.get(key);
    requireFact(c.key.trim() && c.reason.trim(), "Enter a decision reason.");
    const next = structuredClone(records);
    const isNew = c.id === "new";
    const r = isNew ? root(c.kind) : next.find((r) => r.kind === c.kind && r.id === c.id);
    requireFact(
      r && visible(s, c.kind) && (isNew || readable(s, r)),
      "Record unavailable for this assignment.",
    );
    if (cached) {
      requireFact(body === cached.body, "Request conflict. Review the accepted operation.");
      return cached.id;
    }
    requireFact(
      c.version === r.version,
      "Changed by another user. Refresh and compare before retrying.",
    );
    const op = operations(s, r).find((a) => a.label === cmd);
    requireFact(op, "Action unavailable. Check permissions and lifecycle.");
    const scope = next.filter((v) => readable(s, v));
    for (const field of op.fields) {
      const val = values[field]?.trim(),
        opts = choices(field, r, cmd, scope);
      if (field === "dependency" && !val) continue;
      requireFact(val && (!opts || opts.includes(val)), "Check " + field + " and available scope.");
      if (["cost", "quantity", "percent", "version"].includes(field))
        requireFact(
          Number.isFinite(Number(val)) &&
            Number(val) > 0 &&
            (field === "cost" || Number.isInteger(Number(val))),
          "Enter a positive amount.",
        );
      if (field === "date")
        requireFact(z.iso.date().safeParse(val).success, "Choose a valid date.");
    }
    const now = new Date().toISOString(),
      before = r.state,
      reason = c.reason.trim();
    const changes: History[] = [];
    function log(item: Item, prior: string, label: string, details = reason) {
      item.version++;
      item.last = label;
      changes.push({
        id: crypto.randomUUID(),
        actor,
        action: label,
        record: item.id,
        at: now,
        before: prior,
        after: item.state,
        reason: details,
        scope: item.org,
        version: item.version,
        policy:
          next
            .filter((v) => v.kind === "policies" && v.live && v.live > 1)
            .map((v) => v.id + " v" + v.live)
            .join(", ") || "Demo v1",
      });
    }
    const getId = (prefix: string) => prefix + "-" + ++seq;
    const peer = next.find((v) => v.id === (r.inbound ?? r.slip));
    const related = (k: Kind) => linked(next, r, k);
    const work = related("maintenance").filter((w) => w.state !== "Cancelled");
    const link = scope.find((v) => v.id === values.link);
    if (isNew) {
      r.id = getId(r.kind.slice(0, 3).toUpperCase());
      r.title = values.title!.trim();
      r.proposedBy = actor;
      r.note = reason;
      if (r.kind === "governance") {
        requireFact(
          Date.parse(values.until!) > Date.now() && values.scope?.trim(),
          "Enter a finite future expiry and purpose-limited scope.",
        );
        r.dueTime = values.until;
        r.owner = actor;
        r.completedBy = actor;
        r.group = "Exceptional access";
        r.note = values.scope;
      }
      if (r.kind === "maintenance") {
        requireFact(
          link && (values.type !== "Preventive" || link.kind === "assets"),
          "Link preventive work to an asset.",
        );
        r.group = values.type!;
        r.links = [link.id];
        r.place = link.place;
        r.road = link.road;
        r.category = link.category;
      }
      if (r.kind === "communications") r.group = values.audience!;
      if (r.kind === "organizations") r.group = "Office";
      if (r.kind === "users") {
        r.group = values.role!;
        r.owner = r.id;
      }
      next.unshift(r);
    }
    if (op.next) r.state = op.next;
    if (op.fields.includes("category")) r.category = z.enum(categoryIds).parse(values.category);
    if (op.fields.includes("road")) r.road = values.road!.trim();
    if (op.fields.includes("date")) {
      r.due = values.date;
      r.originalDue ??= values.date;
    }
    if (
      op.fields.includes("candidate") &&
      cmd !== "Schedule assessment" &&
      cmd !== "Plan inspection"
    ) {
      const candidate = values.candidate!;
      requireFact(
        !next.some((v) => v.kind === "users" && v.owner === candidate && v.state === "Suspended") &&
          !next.some(
            (v) => v.kind === "resources" && v.owner === candidate && v.state === "Unavailable",
          ),
        "Assignee unavailable or restricted.",
      );
      r.assigned = [candidate];
    }
    if (op.fields.includes("evidence"))
      r.proof = [r.proof, cmd + " · " + values.evidence].filter(Boolean).join(" / ");
    switch (cmd) {
      case "Schedule assessment":
      case "Plan inspection": {
        const inspection = row(
          "inspections",
          getId("INS"),
          "Assess " + r.title,
          "Condition",
          "Scheduled",
          {
            assigned: ["surveyor"],
            links: unique([r.id, ...related("assets").map((v) => v.id)]),
            place: r.place,
            road: r.road,
            category: r.category,
            due: values.date,
            originalDue: values.date,
          },
        );
        requireFact(
          !next.some(
            (v) => v.kind === "inspections" && v.state === "Scheduled" && v.due === inspection.due,
          ),
          "Inspector already allocated for this day in the demonstration calendar.",
        );
        next.unshift(inspection);
        log(inspection, "New", "Inspection scheduled");
        break;
      }
      case "Acknowledge":
        r.ack = today;
        r.assigned = [actor];
        break;
      case "Assess severity":
        requireFact(
          related("inspections").some((i) => i.state === "Completed" && i.assigned.includes(actor)),
          "Complete the assigned field inspection first.",
        );
        r.verified = true;
        r.note = reason;
        r.priority = undefined;
        r.group = r.place?.area ?? r.group;
        r.assessed = values.severity as Incident["severity"];
        r.source = "Assessed · " + values.severity;
        if (r.place) r.place.severity = values.severity as Incident["severity"];
        break;
      case "Prioritize":
        requireFact(r.source?.startsWith("Assessed"), "A recorded field assessment is required.");
        r.priority = values.priority;
        break;
      case "Override priority":
        r.priority = values.priority;
        break;
      case "Record condition review":
        r.logbook = [...(r.logbook ?? []), today + " · Observation · " + reason];
        r.note = reason;
        break;
      case "Request ownership review":
        r.logbook = [
          ...(r.logbook ?? []),
          today + " · Current owner " + r.owner + " · review " + values.scope,
        ];
        r.note = "Responsibility review requested · " + values.scope;
        break;
      case "Flag safety concern":
        r.safety = "Attention requested";
        break;
      case "Pause incident":
      case "Await materials":
        r.pausedFrom = before;
        break;
      case "Resume coordination":
        requireFact(r.pausedFrom, "Review the prior stage.");
        r.state = r.pausedFrom;
        r.pausedFrom = undefined;
        break;
      case "Request transfer":
      case "Request Inland loan": {
        requireFact(!r.slip, "Already awaiting a decision.");
        const loan = r.kind === "resources";
        r.transfer = "Pending review";
        r.transferBy = actor;
        r.slip = getId(loan ? "LOAN" : "MOVE");
        const slip = row(
          r.kind,
          r.slip,
          loan ? r.title + " · equipment request" : r.id + " · " + (r.road ?? "Missing location"),
          loan ? "Equipment" : values.target!,
          "Pending review",
          {
            org: "org-inland",
            zone: "area-inland",
            inbound: r.id,
            desk: "Coastal portfolio → Inland office",
            quantity: loan ? Number(values.quantity) : undefined,
            category: r.category,
            note: "Fictional referral · no source register access",
          },
        );
        next.unshift(slip);
        log(slip, "New", "Referral received", "From Coastal portfolio");
        if (!loan) {
          const referral = row(
            "governance",
            getId("GOV"),
            "Transfer review · " + r.id,
            "Responsibility review",
            "Pending review",
            { links: [r.id], proposedBy: actor, note: values.target },
          );
          next.unshift(referral);
          log(referral, "New", "Transfer referred");
        }
        break;
      }
      case "Clarify responsibility":
      case "Return loan":
      case "Approve loan":
      case "Decline loan":
      case "Accept transfer":
      case "Reject transfer":
      case "Request clarification":
      case "Dispute responsibility": {
        requireFact(peer, "Referral unavailable.");
        const origin = r.inbound ? peer : r,
          slip = r.inbound ? r : peer;
        requireFact(
          origin.slip === slip.id && slip.inbound === origin.id && origin.org !== slip.org,
          "Mismatched offices.",
        );
        const previous = peer.state;
        if (cmd === "Accept transfer") {
          requireFact(
            active(origin) &&
              !linked(next, origin, "maintenance").some(
                (x) => !["Cancelled", "Verified"].includes(x.state),
              ),
            "Resolve open work before handover.",
          );
          origin.previous = origin.desk ?? "Coastal office";
          origin.desk = "Inland office";
          origin.assigned = [];
          origin.state = "Transferred";
        }
        if (cmd === "Clarify responsibility") {
          slip.note = values.scope;
          slip.state = "Pending review";
        }
        if (cmd === "Approve loan") {
          const reserved = next
            .filter((v) => v.inbound && v.state === "Allocated" && v.title === r.title)
            .reduce((n, v) => n + (v.quantity ?? 0), 0);
          requireFact(
            reserved <= 3,
            "Inland pool has three demonstration units per equipment type. Review reservations.",
          );
          origin.borrowed = slip.quantity;
          origin.quantity = (origin.quantity ?? 0) + slip.quantity!;
        }
        if (cmd === "Return loan") {
          requireFact(
            (origin.quantity ?? 0) - origin.borrowed! >= (origin.used ?? 0),
            "Release allocations before returning equipment.",
          );
          origin.quantity = origin.quantity! - origin.borrowed!;
          origin.borrowed = 0;
          slip.state = "Returned";
        }
        origin.transfer = slip.state;
        if (["Rejected", "Declined", "Returned"].includes(slip.state)) origin.slip = undefined;
        origin.logbook = [
          ...(origin.logbook ?? []),
          today + " · " + slip.id + " · " + cmd + " · " + reason,
        ];
        log(peer, previous, cmd, "Exchange " + slip.id + " · " + reason);
        break;
      }
      case "Escalate":
        r.note = "Escalated · triage needed";
        break;
      case "Confirm schedule":
        requireFact(
          work.length && work.every((w) => w.state === "Scheduled"),
          "Schedule all linked repairs first.",
        );
        break;
      case "Confirm start":
        requireFact(
          work.some((w) => w.state === "In progress"),
          "No linked work in progress.",
        );
        break;
      case "Record repair completion":
        requireFact(
          work.length && work.every((w) => ["Awaiting verification", "Verified"].includes(w.state)),
          "Completion evidence is missing for linked work.",
        );
        r.completedBy = work[0].completedBy;
        break;
      case "Verify resolution":
        requireFact(
          work.length &&
            work.every((w) => w.state === "Verified" && w.completedBy !== actor && w.approvedBy) &&
            !related("inspections").some((i) => i.state !== "Completed"),
          "Independent approval and completed findings are required.",
        );
        r.approvedBy = actor;
        r.resolved = today;
        break;
      case "Close incident":
        requireFact(
          r.approvedBy && work.every((w) => w.state === "Verified"),
          "Verification incomplete.",
        );
        r.closed = today;
        break;
      case "Merge same defect":
        requireFact(
          link && link.road === r.road && !work.length,
          "Compare the same road and resolve work links before merging.",
        );
        r.previous = before;
        r.mergedInto = link.id;
        r.links.push(link.id);
        r.note = "Canonical issue " + link.id;
        break;
      case "Reverse merge":
        requireFact(r.previous && r.note?.startsWith("Canonical issue"), "Merge history missing.");
        r.state = r.previous;
        r.mergedInto = undefined;
        r.links = r.links.filter((id) => id !== r.note?.slice("Canonical issue ".length));
        r.note = "Merge reversed";
        break;
      case "Expire temporary hazard":
        requireFact(
          r.category === "RW20" && r.last === "Reconfirm hazard",
          "Reconfirmation is required. Permanent defects cannot expire.",
        );
        break;
      case "Link record":
        requireFact(link && !r.links.includes(link.id), "Already linked.");
        r.links.push(link.id);
        break;
      case "Schedule work": {
        const dep = scope.find((v) => v.id === values.dependency);
        requireFact(!dep || dep.state === "Verified", "A dependency is unfinished.");
        requireFact(
          !next.some(
            (v) =>
              v.kind === "maintenance" &&
              v !== r &&
              v.due === r.due &&
              ["Scheduled", "In progress"].includes(v.state) &&
              v.assigned.some((id) => r.assigned.includes(id)),
          ),
          "Scheduling conflict. Choose another team or day.",
        );
        requireFact(
          related("resources").every((v) => v.state === "Available"),
          "An allocated resource is unavailable.",
        );
        r.dependency = dep?.id;
        break;
      }
      case "Start work":
        r.beforeProof = values.evidence;
        r.started = today;
        r.progress = 0;
        break;
      case "Cancel order":
        for (const resource of related("resources")) {
          const quantity = r.allocations?.[resource.id] ?? 0;
          if (quantity) {
            resource.used = Math.max(0, (resource.used ?? 0) - quantity);
            log(resource, resource.state, "Allocation released");
          }
        }
        r.allocations = {};
        break;
      case "Record progress":
        requireFact(
          Number(values.percent) < 100 && Number(values.percent) >= (r.progress ?? 0),
          "Use increasing progress below 100. Submit completion separately.",
        );
        r.progress = Number(values.percent);
        break;
      case "Submit completion":
        r.afterProof = values.evidence;
        r.actualFinish = today;
        r.completedBy = actor;
        r.progress = 100;
        break;
      case "Return for rework":
        r.approvedBy = undefined;
        r.progress = 0;
        break;
      case "Approve repair":
        requireFact(r.completedBy !== actor && r.proof, "Independent evidence required.");
        r.approvedBy = actor;
        r.closed = today;
        break;
      case "Define work requirements":
        r.demand = values.scope;
        r.priority = values.priority;
        break;
      case "Estimate cost":
        r.amount = Number(values.cost);
        break;
      case "Record expenditure":
        r.spentOn = today;
        r.cost = (r.cost ?? 0) + Number(values.cost);
        break;
      case "Allocate resource":
      case "Record consumption": {
        requireFact(link && link.quantity && link.state === "Available", "Resource unavailable.");
        const amount = Number(values.quantity);
        if (cmd === "Allocate resource") {
          requireFact(
            (link.used ?? 0) + amount <= link.quantity,
            "Insufficient available capacity.",
          );
          link.used = (link.used ?? 0) + amount;
          r.allocations ??= {};
          r.allocations[link.id] = (r.allocations[link.id] ?? 0) + amount;
          r.links = unique([...r.links, link.id]);
        } else {
          requireFact(amount <= (r.allocations?.[link.id] ?? 0), "Consumption exceeds allocation.");
          r.allocations![link.id] -= amount;
          link.used! -= amount;
          link.quantity -= amount;
          link.consumed = (link.consumed ?? 0) + amount;
        }
        link.logbook = [
          ...(link.logbook ?? []),
          today + " · " + cmd + " · " + amount + " · " + r.id,
        ];
        log(link, link.state, cmd);
        break;
      }
      case "Update capacity":
        requireFact(
          Number(values.quantity) >= (r.used ?? 0),
          "Capacity cannot fall below allocations.",
        );
        r.quantity = Number(values.quantity);
        break;
      case "Correct asset":
        r.title = values.title!;
        break;
      case "Record finding":
      case "Record safety concern":
        r.finding = cmd;
        r.note = reason;
        break;
      case "Complete inspection":
        r.closed = today;
        for (const asset of related("assets")) {
          const old = asset.state;
          asset.state = "Observed";
          asset.note = r.note;
          asset.logbook = [
            ...(asset.logbook ?? []),
            today + " · " + r.id + " · " + (r.note ?? "Observation"),
          ];
          log(asset, old, "Inspection observation");
        }
        break;
      case "Approve new incident": {
        requireFact(
          !["Privacy hold", "Processing failed"].includes(r.evidenceStatus ?? ""),
          "Review the privacy hold before approval.",
        );
        const issue = row(
          "incidents",
          getId("INC"),
          r.category + " · " + (r.road || "Unlocated issue"),
          "Location unverified",
          "Verified",
          { category: r.category, road: r.road, verified: true },
        );
        next.unshift(issue);
        r.links = [issue.id];
        log(issue, "Under verification", "Verified issue registered");
        break;
      }
      case "Associate same issue":
        requireFact(
          link && link.road?.toLowerCase() === r.road?.toLowerCase(),
          "Check road and category before association.",
        );
        r.links = [link.id];
        break;
      case "Reject report":
        r.decisionBy = actor;
        break;
      case "Request restriction review":
        r.restriction = "Requested";
        r.reviewer = actor;
        break;
      case "Refer restriction for execution":
        requireFact(r.reviewer !== actor, "Independent review required.");
        r.restriction = "Execution pending";
        break;
      case "Assess evidence":
        r.quality = reason;
        break;
      case "Record AI disagreement":
        r.quality = "Disputed · human assessment required";
        break;
      case "Inspect original for masking":
        r.originalReview = true;
        break;
      case "Simulate restriction":
        r.restriction = "Restricted in simulation";
        break;
      case "Lift simulated restriction":
        r.restriction = "Lifted";
        break;
      case "Report processing failure":
        r.evidenceStatus = "Processing failed";
        r.originalReview = false;
        break;
      case "Flag privacy issue":
        r.originalReview = false;
        r.proof = "Withheld · privacy issue";
        r.evidenceStatus = "Privacy hold";
        break;
      case "Review masking":
        r.proof = "Masking reviewed · originals withheld";
        r.evidenceStatus = "Masking reviewed";
        break;
      case "Review invitation":
      case "Request reactivation":
        r.proposedBy = actor;
        break;
      case "Provision membership":
        r.approvedBy = actor;
        r.permissions = [];
        r.blocked = true;
        r.note = "Directory provisioned · no session or privileges issued";
        break;
      case "Restore reviewed account":
        r.approvedBy = actor;
        break;
      case "Propose revocation":
        r.proposedBy = actor;
        r.note = "Revoke " + values.permission;
        r.proposal = values.permission;
        break;
      case "Review delegated grant":
        r.approvedBy = actor;
        break;
      case "Apply reviewed change": {
        const grant = r.permissions?.find((p) => p === r.proposal);
        if (r.note?.startsWith("Revoke")) {
          requireFact(grant, "Grant no longer present.");
          r.permissions = r.permissions!.filter((p) => p !== grant);
          r.blocked = true;
        } else if (r.proposal?.startsWith("R")) {
          r.group = r.proposal;
          r.permissions = [];
          r.blocked = true;
        } else {
          const permission = personasForRole(r.group).find((p) => p === r.proposal);
          requireFact(permission, "Outside delegation.");
          r.permissions = Array.from(new Set([...(r.permissions ?? []), permission]));
        }
        r.note = "Directory simulation only · changed memberships require trusted reissue";
        break;
      }
      case "Propose delegated permission":
        r.proposal = values.permission;
        r.proposedBy = actor;
        r.note = "Requested " + values.permission + " · Coastal register only";
        break;
      case "Propose role change":
        r.proposal = values.role;
        r.proposedBy = actor;
        r.previous = r.group;
        r.note = "Requested " + values.role;
        break;
      case "Propose coverage change":
        r.previous = r.note;
        r.note = values.scope;
        break;
      case "Draft revision":
        r.previous = r.versions?.find((v) => v.number === r.live)?.rule;
        r.approvedBy = undefined;
        r.amount = undefined;
        r.note = values.policy;
        r.proposedBy = actor;
        r.revision = (r.revision ?? 1) + 1;
        break;
      case "Edit proposal":
        r.note = values.policy;
        r.proposedBy = actor;
        r.amount = undefined;
        break;
      case "Validate draft":
        requireFact(r.note?.trim() && r.note !== r.previous, "A changed proposal is required.");
        break;
      case "Simulate change":
        r.amount = next.filter(
          (v) =>
            v.kind === "incidents" &&
            active(v) &&
            v.org === r.org &&
            v.zone === r.zone &&
            (!r.category || r.category === v.category),
        ).length;
        break;
      case "Execute approved activation":
        requireFact(
          r.approvedBy === actor && r.note && r.revision && r.amount !== undefined,
          "Validated approval missing.",
        );
        if (values.delivery === "Simulate interruption") {
          r.state = "Activation failed";
          break;
        }
        r.live = r.revision;
        r.versions = [
          ...(r.versions ?? []),
          { number: r.live, rule: r.note, category: r.category },
        ];
        break;
      case "Approve rollback":
      case "Approve version":
      case "Approve dispatch":
      case "Review exceptional access":
        r.approvedBy = actor;
        break;
      case "Request rollback":
        requireFact(
          r.versions?.some((v) => v.number === Number(values.version) && v.number < r.live!),
          "Choose a prior activated version.",
        );
        r.rollback = Number(values.version);
        r.proposedBy = actor;
        r.approvedBy = undefined;
        break;
      case "Execute rollback":
        {
          const target = r.versions?.find((v) => v.number === r.rollback);
          requireFact(target && actor === r.approvedBy, "Rollback approval required.");
          r.live = target.number;
          r.note = target.rule;
          r.category = target.category;
          r.rollback = undefined;
          break;
        }
        break;
    }
    if (
      r.kind === "verification" &&
      ["Approved", "Associated", "Rejected", "Verified"].includes(r.state) &&
      before !== r.state
    )
      r.decided = today;
    if (r.kind === "maintenance" && before !== r.state) {
      if (r.delayStart) {
        r.delays = [...(r.delays ?? []), { from: r.delayStart, to: today }];
        r.delayStart = undefined;
      }
      if (["Awaiting resources", "On hold"].includes(r.state)) r.delayStart = today;
    }
    if (
      r.kind === "verification" &&
      cmd === "Associate same issue" &&
      ["Privacy hold", "Processing failed"].includes(r.evidenceStatus ?? "")
    )
      requireFact(false, "Review privacy before association.");
    if (r.place && r.kind === "incidents") r.place.stage = r.state as Incident["stage"];
    log(
      r,
      before,
      cmd,
      reason +
        (op.fields.length ? " · " : "") +
        op.fields
          .filter((f) => values[f])
          .map((f) => f + " " + values[f])
          .join(" / "),
    );
    records = next;
    events = [...changes, ...events];
    receipts.set(key, { body, id: r.id });
    if (r.kind === "verification" && r.source && before !== r.state)
      publishOutcome(
        r.id,
        r.state === "Approved"
          ? "Verified"
          : r.state === "Associated"
            ? "Associated for review"
            : r.state,
        r.links[0] ?? null,
      );
    if (cmd === "Accept transfer" && peer) {
      for (const report of linked(records, peer, "verification"))
        if (report.source) publishOutcome(report.id, "Transferred", peer.id);
    }
    if (r.kind === "incidents" && !r.inbound && r.state !== before) {
      const place = places.find((p) => p.id === r.id);
      if (place) place.stage = r.state as Incident["stage"];
      for (const report of linked(records, r, "verification"))
        if (report.source && report.state !== "Under verification")
          publishOutcome(report.id, r.state, r.mergedInto ?? r.id);
    }
    return r.id;
  }
  return {
    read,
    participation(s: MockSession, c: Criteria) {
      valid(s);
      if (
        !allowed(s, "analytics.view") ||
        !allowed(s, "incidents.view") ||
        !validWindow(c) ||
        c.work ||
        c.asset ||
        c.team
      )
        return null;
      return participation(records, c);
    },
    recordRelease(s: MockSession, operation: string, count: number) {
      valid(s);
      events.unshift({
        id: crypto.randomUUID(),
        record: "Release log",
        scope: s.organizationId!,
        at: new Date().toISOString(),
        actor: s.identity.id,
        action: operation,
        before: "Internal review",
        after: count + " rows",
        policy: "Synthetic register v1",
        version: 1,
        reason: "No file contents retained",
      });
    },
    execute,
    async load(s: MockSession, signal: AbortSignal) {
      await new Promise((resolve) => setTimeout(resolve, 60));
      signal.throwIfAborted();
      return read(s);
    },
  };
}
export const authorityService = createAuthorityService();
