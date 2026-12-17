import { describe, expect, it } from "vitest";
import { evaluateAccess, type AccessRequest } from "@/features/authentication/access";
import { personas } from "@/mocks/fixtures";
const base: AccessRequest = {
  session: personas.officer,
  permission: "incidents.view",
  target: { id: "incident-drain", organizationId: "org-coastal", jurisdictionId: "area-coastal" },
  fields: ["id", "title"],
  now: Date.parse("2026-12-16T10:00:00Z"),
  facts: { RESP: true },
};
describe("mock presentation access (not production security)", () => {
  it("allows an explicitly scoped officer", () => expect(evaluateAccess(base).allowed).toBe(true));
  it("denies absent identity, unknown conditions and missing fields", () => {
    expect(evaluateAccess({ ...base, session: null }).allowed).toBe(false);
    expect(evaluateAccess({ ...base, facts: {} }).allowed).toBe(false);
    expect(evaluateAccess({ ...base, fields: [] }).allowed).toBe(false);
  });
  it("denies another organization, geography and record", () => {
    for (const target of [
      { ...base.target, organizationId: "org-inland" },
      { ...base.target, jurisdictionId: "area-inland" },
      { ...base.target, id: "incident-other" },
    ])
      expect(evaluateAccess({ ...base, target }).allowed).toBe(false);
  });
  it("requires exact assignment and geographic scope", () => {
    const request: AccessRequest = {
      ...base,
      permission: "work_progress.record",
      session: personas.contractor,
      target: { ...base.target, id: "work-one", assigneeIds: ["contractor-kwame"] },
      facts: { FLOW: true, LOG: true },
    };
    expect(evaluateAccess(request).allowed).toBe(true);
    expect(
      evaluateAccess({ ...request, target: { ...request.target, assigneeIds: [] } }).allowed,
    ).toBe(false);
    expect(
      evaluateAccess({ ...base, target: { ...base.target, jurisdictionId: undefined } }).allowed,
    ).toBe(false);
  });
  it("denies expired, revoked membership and missing MFA", () => {
    expect(evaluateAccess({ ...base, now: Date.parse("2031-01-01") }).allowed).toBe(false);
    expect(
      evaluateAccess({ ...base, session: { ...personas.officer, memberships: [] } }).allowed,
    ).toBe(false);
    expect(
      evaluateAccess({ ...base, session: { ...personas.officer, mfaComplete: false } }).allowed,
    ).toBe(false);
  });
  it("does not combine grants from unrelated organizations", () => {
    const session = structuredClone(personas.officer);
    session.grants[1].organizationId = "org-inland";
    expect(evaluateAccess({ ...base, session }).allowed).toBe(false);
  });
  it("does not grant super administrator bypass", () =>
    expect(evaluateAccess({ ...base, session: personas.superAdmin }).allowed).toBe(false));
  it("requires own record for citizen report access", () => {
    const request: AccessRequest = {
      ...base,
      session: personas.citizen,
      permission: "citizen_reports.view",
      target: { id: "report-one", organizationId: null, ownerId: "citizen-ama" },
      facts: {},
    };
    expect(evaluateAccess(request).allowed).toBe(true);
    expect(
      evaluateAccess({ ...request, target: { ...request.target, ownerId: "citizen-kojo" } })
        .allowed,
    ).toBe(false);
  });
  it("blocks self-approval and permits only explicitly qualified independent mock review", () => {
    const request: AccessRequest = {
      ...base,
      session: personas.inspector,
      permission: "repair_completion.approve",
      target: { ...base.target, id: "work-one", completedBy: "contractor-kwame" },
      fields: ["decision"],
      facts: { RESP: true, FLOW: true, LOG: true },
    };
    expect(evaluateAccess(request).allowed).toBe(true);
    expect(
      evaluateAccess({ ...request, target: { ...request.target, completedBy: "inspector-esi" } })
        .allowed,
    ).toBe(false);
    expect(
      evaluateAccess({ ...request, target: { ...request.target, completedBy: undefined } }).allowed,
    ).toBe(false);
  });
  it("blocks privilege self-expansion and unresolved operational actions", () => {
    expect(
      evaluateAccess({
        ...base,
        session: personas.administrator,
        permission: "access_grants.assign",
        target: {
          ...base.target,
          id: "grant-request",
          requestedBy: "independent-requester",
          beneficiaryId: personas.administrator.identity.id,
        },
        fields: ["decision"],
        facts: { DELEG: true, GRANT: true, FLOW: true, LOG: true },
      }).allowed,
    ).toBe(false);
    expect(evaluateAccess({ ...base, permission: "incident_status.change" }).allowed).toBe(false);
  });
});

it("requires published public information and denies operational records to visitors", () => {
  const guest: AccessRequest = {
    ...base,
    session: null,
    permission: "public_information.view",
    target: { id: "public-impact", organizationId: null },
    fields: ["publishedTotal"],
    facts: { PUB: true },
  };
  expect(evaluateAccess(guest).allowed).toBe(true);
  expect(evaluateAccess({ ...guest, facts: {} }).allowed).toBe(false);
  expect(evaluateAccess({ ...guest, permission: "citizen_infrastructure.view" }).allowed).toBe(
    false,
  );
});
