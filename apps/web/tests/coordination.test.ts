import { test, expect } from "vitest";
import { personas as p, type PersonaId } from "@/mocks/fixtures";
import { createAuthorityService, type Values } from "@/features/authority/service";
import type { Kind } from "@/features/authority/domain";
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
test("only addressed slips travel, responsibility changes on acceptance", () => {
  const { act, rows } = setup();
  expect(rows("receiver")).toHaveLength(0);
  act("coordinator", "INC-220", "Request transfer", { target: "Inland office · overlap" });
  const [slip] = rows("receiver");
  expect(slip.links).toEqual([]);
  expect(() => act("coordinator", slip.id, "Accept transfer")).toThrow();
  act("receiver", slip.id, "Dispute responsibility");
  expect(rows("coordinator").find((x) => x.id === "INC-220")?.state).toBe("Routed");
  act("coordinator", "INC-220", "Clarify responsibility", { scope: "Western section" });
  act("receiver", slip.id, "Accept transfer");
  expect(rows("coordinator").find((x) => x.id === "INC-220")).toMatchObject({
    desk: "Inland office",
    state: "Transferred",
  });
  expect(() => act("coordinator", "INC-220", "Acknowledge")).toThrow();
});
test("loan review reserves capacity, preserves history and prevents premature return", () => {
  const { act, rows } = setup();
  act("planner", "TEAM-6", "Request Inland loan", { quantity: "1" });
  const [ticket] = rows("lender");
  act("lender", ticket.id, "Approve loan");
  act("planner", "WO-150", "Allocate resource", { link: "TEAM-6", quantity: "3" });
  expect(() => act("planner", "TEAM-6", "Return loan")).toThrow();
  expect(rows("planner").find((x) => x.id === "TEAM-6")?.logbook).toHaveLength(2);
  expect(rows("planner").find((x) => x.id === "AST-401")?.links).toContain("PRIOR-0");
});
test("original purpose is specific to one fixture and a hold removes the comparison", () => {
  const { act, rows } = setup();
  expect(() => act("reviewer", "REV-306", "Inspect original for masking")).toThrow();
  act("custodian", "REV-306", "Inspect original for masking");
  expect(
    rows("custodian")
      .filter((r) => r.originalReview)
      .map((r) => r.id),
  ).toEqual(["REV-306"]);
  expect(rows("reviewer").some((r) => r.originalReview)).toBe(false);
  act("custodian", "REV-306", "Report processing failure");
  expect(rows("custodian")[0].proof).toBeUndefined();
  expect(rows("crew").some((r) => r.beforeProof || r.proof)).toBe(false);
});
test("failed activation preserves the live version and rollback requires approval", () => {
  const { act, rows } = setup(),
    id = "CFG-3";
  act("manager", id, "Draft revision", { policy: "Inspect coverage" });
  for (const a of ["Validate draft", "Simulate change", "Submit for approval"])
    act("manager", id, a);
  act("approver", id, "Approve version");
  act("manager", id, "Request activation");
  act("approver", id, "Execute approved activation", { delivery: "Simulate interruption" });
  const policy = () => rows("manager").find((r) => r.id === id);
  expect(policy()?.live).toBe(1);
  act("approver", id, "Execute approved activation", { delivery: "Activate" });
  expect(policy()?.live).toBe(2);
  act("manager", id, "Request rollback", { version: "1" });
  expect(() => act("manager", id, "Approve rollback")).toThrow();
  act("approver", id, "Approve rollback");
  act("approver", id, "Execute rollback");
  expect(policy()).toMatchObject({ live: 1, revision: 2 });
});
test("revoking access closes the old session and privacy decisions never supply personal data", () => {
  const { act, rows } = setup();
  act("manager", "USR-3", "Propose revocation", { permission: "work_orders.view" });
  act("approver", "USR-3", "Review delegated grant");
  act("approver", "USR-3", "Apply reviewed change");
  expect(() => rows("crew")).toThrow();
  expect(() => act("coordinator", "GOV-3", "Record privacy review")).toThrow();
  act("governor", "GOV-3", "Record privacy review");
  act("governor", "GOV-3", "Withhold release");
  expect(rows("governor").find((r) => r.id === "GOV-3")?.state).toBe("Withheld");
});
test("reviewer and sender can clarify and reject without losing source responsibility", () => {
  const { rows, act } = setup();
  act("coordinator", "INC-220", "Request transfer", {
    target: "Inland office · no jurisdiction assigned",
  });
  const [ticket] = rows("receiver");
  act("receiver", ticket.id, "Request clarification");
  act("coordinator", "INC-220", "Clarify responsibility", { scope: "Fictional lane" });
  act("receiver", ticket.id, "Reject transfer");
  expect(rows("coordinator").find((r) => r.id === "INC-220")).toMatchObject({
    transfer: "Rejected",
    state: "Routed",
  });
  expect(rows("lender")).toEqual([]);
  act("planner", "TEAM-6", "Request Inland loan", { quantity: "4" });
  const [loan] = rows("lender");
  expect(() => act("lender", loan.id, "Approve loan")).toThrow(/pool/);
  act("lender", loan.id, "Decline loan");
  expect(rows("planner").find((r) => r.id === "TEAM-6")?.quantity).toBe(2);
});
test("directory provision requires independent review and never issues a session", () => {
  const { act, rows } = setup();
  const id = act(
    "manager",
    "new",
    "Invite member",
    { title: "Synthetic coordinator", role: "R03" },
    "users",
  );
  act("manager", id, "Review invitation");
  expect(() => act("manager", id, "Provision membership")).toThrow();
  act("approver", id, "Provision membership");
  expect(rows("manager").find((r) => r.id === id)).toMatchObject({
    blocked: true,
    permissions: [],
  });
  act("manager", id, "Propose delegated permission", { permission: "incidents.view" });
  act("approver", id, "Review delegated grant");
  act("approver", id, "Apply reviewed change");
  expect(rows("manager").find((r) => r.id === id)).toMatchObject({
    blocked: true,
    permissions: ["incidents.view"],
  });
});
test("reporter restrictions need a second actor and remain case decisions", () => {
  const { act, rows } = setup();
  act("reviewer", "REV-305", "Request restriction review");
  expect(() => act("reviewer", "REV-305", "Refer restriction for execution")).toThrow();
  act("lead", "REV-305", "Refer restriction for execution");
  act("lead", "REV-305", "Simulate restriction");
  expect(rows("lead").find((r) => r.id === "REV-305")?.restriction).toBe(
    "Restricted in simulation",
  );
  act("lead", "REV-305", "Lift simulated restriction");
  expect(p.citizen.identity.status).toBe("active");
});
