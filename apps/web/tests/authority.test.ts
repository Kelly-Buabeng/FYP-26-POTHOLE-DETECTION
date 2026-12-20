import { median, measures, distribution } from "@/features/authority/metrics";
import { row } from "@/features/authority/domain";
import { test, expect } from "vitest";
import { personas as p, type PersonaId } from "@/mocks/fixtures";
import { createAuthorityService, type Values } from "@/features/authority/service";
import type { Kind } from "@/features/authority/domain";
import { initial } from "@/features/reporting/observation";
import { createLocalDraft } from "@/lib/persistence/drafts";
import { citizenService } from "@/features/citizen/service";
function setup() {
  const api = createAuthorityService();
  const rows = (user: PersonaId) => api.read(p[user]).rows;
  function act(
    user: PersonaId,
    id: string,
    action: string,
    values: Values = {},
    kind: Kind = "incidents",
    version?: number,
  ) {
    const row = rows(user).find((r) => r.id === id);
    return api.execute(p[user], {
      action,
      id,
      values,
      kind: row?.kind ?? kind,
      key: crypto.randomUUID(),
      version: version ?? row?.version ?? 0,
      reason: "Checked synthetic case file",
    });
  }
  return { api, rows, act };
}
test("citizen to independent closure preserves separate assignment, approval and notification events", () => {
  const { api, act, rows } = setup();
  const citizen = citizenService(p.citizen);
  const report = citizen.submit(
    {
      ...createLocalDraft({ ownerId: p.citizen.identity.id, organizationId: null }, "RW01", ""),
      observation: {
        ...initial("RW01"),
        confirmed: true,
        road: "Demo Street",
        decision: "different",
      },
    },
    "normal",
  )!;
  expect(() => act("reviewer", report.id, "Approve new incident")).toThrow();
  act("reviewer", report.id, "Verify report");
  act("reviewer", report.id, "Approve new incident");
  const id = rows("reviewer").find((r) => r.id === report.id)!.links[0];
  const op = (action: string, v: Values = {}) => act("coordinator", id, action, v);
  op("Run routing simulation");
  op("Acknowledge");
  op("Schedule assessment", { date: "2026-12-21", candidate: "surveyor" });
  expect(() => op("Prioritize", { priority: "Urgent" })).toThrow();
  const inspection = rows("surveyor").find(
    (r) => r.kind === "inspections" && r.links.includes(id),
  )!.id;
  act("surveyor", inspection, "Begin inspection");
  act("surveyor", inspection, "Record finding", { evidence: "Field sheet 11" });
  act("surveyor", inspection, "Complete inspection", { evidence: "Sheet signed" });
  act("surveyor", id, "Assess severity", { severity: "High" });
  op("Prioritize", { priority: "Planned" });
  op("Override priority", { priority: "Urgent" });
  op("Assign responsibility", { candidate: "planner" });
  const job = act(
    "planner",
    "new",
    "Create work order",
    { type: "Corrective", link: id, title: "Patch" },
    "maintenance",
  );
  act("planner", job, "Assign work", { candidate: "crew" });
  act("planner", job, "Schedule work", { date: "2026-12-25" });
  op("Confirm schedule");
  act("crew", job, "Start work", { evidence: "Before" });
  op("Confirm start");
  expect(() => op("Record repair completion")).toThrow();
  expect(() => act("crew", job, "Submit completion")).toThrow();
  act("crew", job, "Submit completion", { evidence: "After" });
  expect(() => act("crew", job, "Approve repair", { evidence: "After" })).toThrow();
  op("Record repair completion");
  expect(() => act("surveyor", id, "Verify resolution", { evidence: "Sample" })).toThrow();
  act("supervisor", job, "Approve repair", { evidence: "Independent site visit" });
  act("surveyor", id, "Verify resolution", { evidence: "Field check" });
  op("Close incident");
  expect(citizen.snapshot().reports.find((r) => r.id === report.id)?.status).toBe("Closed");
  expect(citizen.snapshot().alerts[0].text).toContain("Closed");
  expect(api.read(p.auditor).history.length).toBeGreaterThan(19);
});
test("field scope, isolation, revocation, conflict and transfer exceptions", () => {
  const { api, rows, act } = setup();
  expect(rows("crew").every((r) => r.assigned.includes("crew"))).toBe(true);
  expect(rows("crew").map((r) => r.amount)).not.toContain(780);
  expect(rows("manager").some((r) => r.kind === "incidents")).toBe(false);
  expect(() => api.read({ ...p.planner, organizationId: "org-inland" })).toThrow();
  expect(() => api.read({ ...p.planner, expiresAt: "2020-01-01" })).toThrow();
  act("coordinator", "incident-drain", "Request transfer", {
    target: "Responsibility review desk",
  });
  expect(() =>
    act("coordinator", "incident-drain", "Request transfer", {
      target: "Responsibility review desk",
    }),
  ).toThrow();
  expect(() =>
    act("coordinator", "incident-drain", "Coordination note", {}, "incidents", 1),
  ).toThrow(/Changed/);
  act("manager", "USR-1", "Suspend access");
  expect(() => rows("planner")).toThrow();
});
test("allocation, capacity, asset links and scheduling conflicts", () => {
  const { rows, act } = setup();
  const id = act(
    "planner",
    "new",
    "Create work order",
    { title: "Preventive", type: "Preventive", link: "AST-401" },
    "maintenance",
  );
  expect(rows("planner").find((r) => r.id === "AST-401")?.links).toContain(id);
  act("planner", id, "Allocate resource", { quantity: "2", link: "TEAM-6" });
  expect(() =>
    act("planner", id, "Allocate resource", { quantity: "1", link: "TEAM-6" }),
  ).toThrow();
  act("planner", id, "Assign work", { candidate: "crew" });
  expect(() => act("planner", id, "Schedule work", { date: "2026-12-18" })).toThrow(/conflict/);
});
test("separate drafting, approval and execution, no self-grant or live publishing", () => {
  const { rows, act } = setup();
  act("manager", "CFG-3", "Draft revision", { policy: "Check overlap first" });
  for (const action of ["Validate draft", "Simulate change", "Submit for approval"])
    act("manager", "CFG-3", action);
  expect(() => act("manager", "CFG-3", "Approve version")).toThrow();
  act("approver", "CFG-3", "Approve version");
  act("manager", "CFG-3", "Request activation");
  expect(rows("manager").find((r) => r.id === "CFG-3")?.state).toBe("Activation pending");
  act("manager", "USR-3", "Propose role change", { role: "R05" });
  expect(() => act("manager", "USR-3", "Review delegated grant")).toThrow();
  act("approver", "USR-3", "Review delegated grant");
  expect(p.crew.identity.roles).toEqual(["R06"]);
});
test("permanent issues stay open, duplicates require review, evidence remains private", () => {
  const { rows, act } = setup();
  expect(() =>
    act("reviewer", "incident-drain", "Expire temporary hazard", { evidence: "Sample" }),
  ).toThrow();
  act("reviewer", "REV-305", "Verify report");
  act("reviewer", "REV-305", "Associate same issue", { link: "incident-drain" });
  expect(rows("coordinator").find((r) => r.id === "incident-drain")?.submitted).toBeGreaterThan(1);
  expect(
    rows("reviewer")
      .filter((r) => r.kind === "verification")
      .every((r) => !r.owner),
  ).toBe(true);
});
test("dashboard denominators, adjacent windows and scoped counts", () => {
  const { api } = setup();
  const data = api.read(p.coordinator);
  const subset = [
    row("incidents", "one", "A", "Osu", "Routed", { day: "2026-12-12" }),
    row("incidents", "two", "B", "Osu", "Closed", { day: "2026-12-11", closed: "2026-12-13" }),
    row("incidents", "three", "C", "Airport", "Routed", { day: "2026-12-18" }),
  ];
  const m = measures(
    { ...data, daily: { "2026-12-18": 2, "2026-12-12": 5, "2026-12-11": 9 } },
    subset,
    7,
    false,
  );
  expect([
    m.issues,
    m.open.length,
    m.age,
    m.resolution,
    m.ack,
    m.reports,
    m.previous.reports,
  ]).toEqual([2, 2, 3, 2, null, 7, 9]);
  expect(measures(data, subset, 7, true).reports).toBeNull();
  expect(median([])).toBeNull();
  expect(distribution(subset, (r) => r.group)).toEqual([
    ["Osu", 2],
    ["Airport", 1],
  ]);
  expect(api.read(p.crew).totalReports).toBeNull();
  expect(api.read(p.crew).daily).toEqual({});
});
test("retry is idempotent and a clone cannot broaden the membership", () => {
  const { api } = setup();
  const c = {
    id: "incident-drain",
    kind: "incidents" as const,
    key: "test-retry",
    action: "Coordination note",
    values: {},
    reason: "Contacted demo team",
    version: 1,
  };
  api.execute(p.coordinator, c);
  api.execute(p.coordinator, c);
  expect(api.read(p.coordinator).history.filter((e) => e.record === c.id)).toHaveLength(1);
  expect(() => api.execute(p.coordinator, { ...c, reason: "edited" })).toThrow(/conflict/);
  const narrowed = structuredClone(p.coordinator);
  narrowed.grants.forEach((g) => (g.jurisdictionIds = ["area-inland"]));
  expect(api.read(narrowed).rows.filter((r) => r.kind === "incidents")).toHaveLength(0);
});
test("privacy holds prevent approval, appeals need a different reviewer", () => {
  const { act, rows } = setup();
  act("reviewer", "REV-306", "Flag privacy issue");
  act("reviewer", "REV-306", "Verify report");
  expect(() => act("reviewer", "REV-306", "Approve new incident")).toThrow(/privacy/);
  act("reviewer", "REV-306", "Review masking");
  act("reviewer", "REV-306", "Approve new incident");
  citizenService(p.citizen).update("report-review", "citizen_review.request", {
    at: "2026-12-18T11:00:00Z",
    kind: "Moderation appeal",
    note: "Please check",
  });
  expect(() => act("reviewer", "report-review", "Uphold decision")).toThrow();
  act("lead", "report-review", "Return for review");
  expect(rows("lead").find((r) => r.id === "report-review")?.state).toBe("Under verification");
});
test("work can be returned for rework and a separate field check is still required", () => {
  const { act, rows } = setup();
  act("crew", "WO-151", "Start work", { evidence: "Pre-work photo A" });
  act("crew", "WO-151", "Submit completion", { evidence: "Finish photo A" });
  act("supervisor", "WO-151", "Return for rework", { evidence: "Edge incomplete" });
  expect(rows("crew").find((r) => r.id === "WO-151")?.state).toBe("Rework requested");
  expect(rows("coordinator").find((r) => r.id === "castle")?.state).toBe("Repair scheduled");
});
test("exceptional access decisions expire and never release data", () => {
  const { act, rows } = setup();
  expect(() =>
    act(
      "coordinator",
      "new",
      "Request exceptional access",
      { title: "Site check", scope: "One incident", until: "2000-01-01T00:00:00Z" },
      "governance",
    ),
  ).toThrow();
  const id = act(
    "coordinator",
    "new",
    "Request exceptional access",
    {
      title: "Site check",
      scope: "One incident",
      until: new Date(Date.now() + 60000).toISOString(),
    },
    "governance",
  );
  expect(() => act("coordinator", id, "Review exceptional access")).toThrow();
  act("governor", id, "Review exceptional access");
  expect(rows("governor").find((r) => r.id === id)?.state).toBe("Execution pending");
  expect(rows("governor").some((r) => r.kind === "verification")).toBe(false);
});
test("a temporary hazard requires evidence of reconfirmation", () => {
  const { act, rows } = setup();
  expect(() =>
    act("reviewer", "INC-290", "Expire temporary hazard", { evidence: "expired" }),
  ).toThrow();
  act("coordinator", "INC-290", "Reconfirm hazard");
  expect(() =>
    act("coordinator", "INC-290", "Expire temporary hazard", { evidence: "No delegated power" }),
  ).toThrow();
  act("reviewer", "INC-290", "Expire temporary hazard", { evidence: "Road cleared · visit" });
  expect(rows("coordinator").find((r) => r.id === "INC-290")?.state).toBe("Expired");
});
test("scoped dispatch and platform recovery remain simulations", () => {
  const { act, rows } = setup();
  act("manager", "COM-10", "Submit message");
  expect(() => act("manager", "COM-10", "Approve dispatch")).toThrow();
  act("approver", "COM-10", "Approve dispatch");
  expect(rows("manager").find((r) => r.id === "COM-10")?.state).toBe("Delivery unavailable");
  expect(rows("platform").some((r) => r.kind === "maintenance")).toBe(false);
  act("platform", "SYS-2", "Request recovery review");
  expect(rows("platform").find((r) => r.id === "SYS-2")?.state).toBe("Review requested");
});
