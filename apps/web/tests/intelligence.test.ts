import { expect, test } from "vitest";
import { personas as p } from "@/mocks/fixtures";
import { createAuthorityService, authorityService } from "@/features/authority/service";
import { areaKm, inside, distance, subset, type Box } from "@/features/authority/spatial";
import {
  defaults,
  previous,
  validWindow,
  matches,
  parseFilters,
} from "@/features/authority/filters";
import { participation } from "@/features/authority/participation";
import { row, allowed } from "@/features/authority/domain";
import { available, analyse, type Domain } from "@/features/authority/analysis";
import { fields, csvCell, generate, type Definition } from "@/features/authority/export";
import { median, p90, repairCost, intervals } from "@/features/authority/metrics";
function model(k: Domain) {
  const api = createAuthorityService(),
    s = p.portfolio;
  const calculate = () => analyse(api.read(s), defaults, k, api.participation(s, defaults));
  return {
    api,
    calculate,
    metric: (key: string) => calculate().measures.find((m) => m.label === key)?.value,
  };
}
test("created flows, dated response and stock have separate cohorts", () => {
  const api = createAuthorityService(),
    s = p.coordinator,
    d = api.read(s);
  const rows = [
    row("incidents", "1", "a", "a", "Acknowledged", { day: "2026-12-01", ack: "2026-12-05" }),
    row("incidents", "2", "b", "a", "Closed", {
      day: "2026-12-07",
      ack: "2026-12-09",
      resolved: "2026-12-12",
      closed: "2026-12-13",
    }),
    row("incidents", "3", "c", "a", "Duplicate", { day: "2026-12-07", mergedInto: "1" }),
    row("incidents", "4", "d", "a", "Routed", { day: "2026-12-18" }),
  ];
  const a = analyse({ ...d, rows }, defaults, "executive", null);
  expect(a.daily.reduce((sum, t) => sum + t.issues, 0)).toBe(2);
  expect(a.measures.slice(0, 6).map((m) => m.value)).toEqual([null, 2, 2, 8.5, 3, 5]);
  expect(identifiers(a.open)).toEqual(["1", "4"]);
  expect(
    analyse({ ...d, rows }, previous(defaults), "executive", null).measures[2].value,
  ).toBeNull();
  expect(intervals([{ ...rows[0], ack: "2026-11-01" }], (r) => r.ack)).toEqual([]);
  expect(median([])).toBeNull();
  expect(p90([2, 3, 6, 9])).toBe(9);
});
function identifiers(rs: { id: string }[]) {
  return rs.map((r) => r.id);
}
test("two submissions by one eligible contributor confirm one canonical incident once", () => {
  const issue = row("incidents", "M", "a", "a", "Routed");
  const duplicate = { ...issue, id: "D", mergedInto: "M" };
  const reports = ["M", "M", "D"].map((id, i) =>
    row("verification", "REP" + i, "c", "case", "Approved", {
      links: [id],
      owner: "private-source",
      confirmation: true,
    }),
  );
  const stats = participation([issue, duplicate, ...reports], defaults);
  expect(stats).toMatchObject({ total: 3, contributors: 1, confirmations: 1, linked: 3 });
  expect(JSON.stringify(stats)).not.toContain("private-source");
});
test("complete costs and inspection eligibility are required", () => {
  const { metric, calculate } = model("inspections");
  const plan = calculate().detail;
  const planned = new Set(plan.map((r) => r.links.find((l) => l.startsWith("AST-"))));
  const completed = new Set(
    plan
      .filter((r) => r.state === "Completed")
      .map((r) => r.links.find((l) => l.startsWith("AST-"))),
  );
  expect(metric("Coverage")).toBe(
    planned.size ? Math.round((1000 * completed.size) / planned.size) / 10 : null,
  );
  const work = row("maintenance", "1", "a", "a", "Verified");
  expect(repairCost([work, { ...work, cost: 0 }])).toBeNull();
  expect(
    repairCost([
      { ...work, cost: 0 },
      { ...work, cost: 100 },
    ]),
  ).toBe(50);
  expect(model("resources").metric("Resource utilization")).toBeNull();
});
test("window boundaries, missing geography and stale scope cannot broaden selection", () => {
  const rows = authorityService.read(p.portfolio).rows;
  const prior = previous(defaults);
  expect([prior.from, prior.to]).toEqual(["2026-11-21", "2026-12-04"]);
  expect(validWindow({ ...defaults, from: "2026-02-30" })).toBe(false);
  const c = parseFilters(new URLSearchParams("district=not-authorized"), rows);
  expect(rows.filter((r) => matches(r, c))).toHaveLength(0);
  expect(
    matches(row("incidents", "a", "", "", "Open"), { ...defaults, district: "Unlocated" }),
  ).toBe(true);
  expect(available(p.crew)).toEqual([]);
  expect(available(p.auditor)).not.toContain("incidents");
  expect(allowed(p.coordinator, "analytics.drilldown")).toBe(false);
  const restricted = structuredClone(p.portfolio);
  restricted.grants.forEach((g) => (g.fields = ["workspace"]));
  expect(authorityService.participation(restricted, defaults)).toBeNull();
  expect(available(restricted)).toEqual([]);
});
test("spatial selection on a sphere and bounding edge inclusion", () => {
  const b: Box = [
    [0, 0],
    [1, 1],
  ];
  expect(distance([0, 0], [1, 0])).toBeCloseTo(111.195, 3);
  expect(areaKm(b)).toBeCloseTo(12363.72, 1);
  expect(inside(b, [1, 0])).toBe(true);
  expect(inside(b, [1.1, 0])).toBe(false);
  const rows = model("geography").calculate().created;
  expect(
    subset(
      rows,
      [
        [-0.5, 5],
        [0, 6],
      ],
      "Rectangle",
      0,
    ),
  ).toHaveLength(rows.filter((r) => r.place).length);
});
test("scoped CSV values match visible filtered records, strip unsupported fields and reject revocation", () => {
  const s = structuredClone(p.portfolio),
    snap = authorityService.read(s);
  const d: Definition = {
    domain: "maintenance",
    c: { ...defaults, work: "Preventive" },
    metrics: ["New orders"],
    detail: true,
    fields: [...fields],
  };
  const f = generate(s, d, "now", snap.stamp, "csv");
  const work = snap.rows.filter((r) => r.kind === "maintenance" && r.group === "Preventive");
  expect(f.count).toBe(work.length);
  for (const r of work) expect(f.body).toContain('"' + r.id + '","' + r.day + '"');
  expect(f.body).not.toMatch(/note|proof|private-source|@/);
  expect(() => generate(s, d, "now", "older", "csv")).toThrow(/changed/);
  s.grants = s.grants.filter((g) => g.permission !== "maintenance.export");
  expect(() => generate(s, d, "now", snap.stamp, "csv")).toThrow();
  expect(() => generate(p.crew, d, "now", snap.stamp, "csv")).toThrow();
  expect(() => generate({ ...s, expiresAt: "2001-01-01" }, d, "now", snap.stamp, "csv")).toThrow();
});
test("formula-like cells and quotes remain text", () => {
  for (const v of ["=1", " +1", "-1", "@x", "\t=2", "\n-2"]) expect(csvCell(v).charAt(1)).toBe("'");
  expect(csvCell('A"B')).toBe('"A""B"');
  expect(csvCell(0)).toBe('"0"');
});
test("cross-module changes reflect once in the scoped portfolio", () => {
  const { api, metric } = model("executive");
  const before = metric("New incidents")!;
  for (const action of ["Review masking", "Verify report", "Approve new incident"]) {
    const r = api.read(p.reviewer).rows.find((r) => r.id === "REV-304")!;
    api.execute(p.reviewer, {
      id: r.id,
      kind: r.kind,
      action,
      key: action,
      reason: "Human assessment",
      values: {},
      version: r.version,
    });
  }
  expect(metric("New incidents")).toBe(before + 1);
  const report = api.participation(p.portfolio, defaults);
  expect(report?.total).toBe(metric("Accepted reports"));
  const snap = api.read(p.portfolio);
  expect(
    Object.entries(snap.daily)
      .filter(([d]) => d >= defaults.from && d <= defaults.to)
      .reduce((n, [, x]) => n + x, 0),
  ).toBe(report?.total);
});
test("assignment-aware moderation, technical reporting and oversight have independent grants", () => {
  expect(available(p.reviewer)).toContain("moderation");
  expect(available(p.technical)).not.toContain("incidents");
  const d: Definition = {
    domain: "technical",
    c: defaults,
    metrics: ["Service records"],
    fields: [],
    detail: false,
  };
  expect(
    generate(p.technical, d, "now", authorityService.read(p.technical).stamp, "csv").count,
  ).toBe(1);
  expect(() =>
    generate(p.portfolio, d, "now", authorityService.read(p.portfolio).stamp, "csv"),
  ).toThrow();
  const s = structuredClone(p.scrutiny);
  expect(allowed(s, "audit.export", undefined, false, "report")).toBe(true);
  expect(allowed(s, "audit.export")).toBe(false);
  s.grants.forEach((g) => (g.fields = g.fields.filter((v) => v !== "export-summary")));
  expect(allowed(s, "audit.export", undefined, false, "report")).toBe(false);
});
test("material reservations and approved work reconcile in the same analytical snapshot", () => {
  const api = createAuthorityService();
  const stats = (domain: Domain) => analyse(api.read(p.portfolio), defaults, domain, null);
  const initial = stats("maintenance").measures.find((m) => m.id === "MET10")!.value!;
  for (const [actor, id, action] of [
    ["planner", "WO-150", "Allocate resource"],
    ["crew", "WO-151", "Start work"],
    ["crew", "WO-151", "Submit completion"],
    ["supervisor", "WO-151", "Approve repair"],
  ] as const) {
    const r = api.read(p[actor]).rows.find((r) => r.id === id)!;
    api.execute(p[actor], {
      action,
      id,
      kind: r.kind,
      key: action,
      reason: "Approved example",
      version: r.version,
      values:
        action === "Allocate resource"
          ? { link: "TEAM-7", quantity: "22" }
          : { evidence: "Reference" },
    });
  }
  expect(stats("maintenance").measures.find((m) => m.id === "MET10")?.value).toBe(initial + 1);
  expect(stats("resources").measures.find((m) => m.id === "MET22")?.value).toBe(22);
});
