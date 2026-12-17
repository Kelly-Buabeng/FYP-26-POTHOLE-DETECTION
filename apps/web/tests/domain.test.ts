import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { incidentSchema, primaryStages, alternativeStates } from "@/features/incidents/models";
import { reportSchema } from "@/features/reporting/models";
import { locationSchema } from "@/features/geospatial/models";
import { categoryIds } from "@/features/reporting/taxonomy";
import { roleIds, permissionCatalogue } from "@/features/authentication/permission-catalogue";
import { canIndependentlyReview } from "@/features/maintenance/models";
import {
  reports,
  incidents,
  assets,
  inspections,
  workOrders,
  workLinks,
  evidence,
  repairReviews,
  moderationCases,
  assignments,
  notifications,
} from "@/mocks/fixtures";
import { formatDistance, formatCurrency, formatTimestamp } from "@/lib/formatting";
describe("domain contracts and protected vocabulary", () => {
  it("retains 22 categories, 15 roles, 115 draft permissions, and 13+8 incident labels", () => {
    expect(categoryIds).toHaveLength(22);
    expect(roleIds).toHaveLength(15);
    expect(Object.keys(permissionCatalogue)).toHaveLength(115);
    const doc = readFileSync("docs/requirements/permissions-matrix.md", "utf8");
    for (const [id, rule] of Object.entries(permissionCatalogue)) {
      const row = doc
        .split(/\r?\n/)
        .find((l) => l.startsWith("| `" + id + "` |") && l.split("|").length === 6);
      expect(row, id).toBeDefined();
      const cells = row!.split("|");
      expect(rule.allowed).toEqual(cells[2].match(/R\d{2}/g) ?? []);
      expect(rule.conditional).toEqual(cells[3].match(/R\d{2}/g) ?? []);
    }
    expect(primaryStages).toHaveLength(13);
    expect(alternativeStates).toHaveLength(8);
  });
  it("validates connected synthetic records without conflating reports and incidents", () => {
    reports.forEach((r) => {
      expect(reportSchema.safeParse(r).success).toBe(true);
      expect(incidents.some((i) => i.id === r.incidentId && i.reportIds.includes(r.id))).toBe(true);
    });
    incidents.forEach((i) => expect(incidentSchema.safeParse(i).success).toBe(true));
    expect(reports.filter((r) => r.incidentId === "incident-drain")).toHaveLength(2);
    workLinks.forEach((l) => {
      expect(workOrders.some((w) => w.id === l.workOrderId)).toBe(true);
      expect(incidents.some((i) => i.id === l.incidentId)).toBe(true);
    });
    inspections.forEach((i) => expect(assets.some((a) => a.id === i.assetId)).toBe(true));
    evidence.forEach((e) => expect(reports.some((r) => r.id === e.reportId)).toBe(true));
    moderationCases.forEach((c) => expect(reports.some((r) => r.id === c.reportId)).toBe(true));
    assignments.forEach((a) => expect(workOrders.some((w) => w.id === a.recordId)).toBe(true));
    notifications.forEach((n) => expect(incidents.some((i) => i.id === n.entityId)).toBe(true));
  });
  it("rejects invalid geography and preserves unknown assessment", () => {
    expect(locationSchema.safeParse({ ...incidents[0].location, latitude: 91 }).success).toBe(
      false,
    );
    expect(incidentSchema.parse(incidents[0]).severity).toBeNull();
  });
  it("requires an independent reviewer without closing any incident", () => {
    const before = structuredClone(incidents);
    expect(canIndependentlyReview(repairReviews[0], "contractor-kwame")).toBe(false);
    expect(canIndependentlyReview(repairReviews[0], "inspector-esi")).toBe(true);
    expect(incidents).toEqual(before);
  });
  it("keeps missing dates and money distinct from zero", () => {
    expect(formatDistance(1500, "kilometer")).toContain("1.5");
    expect(formatCurrency(null)).toBeNull();
    expect(formatCurrency(0)).toContain("0.00");
    expect(formatTimestamp("invalid")).toBeNull();
    expect(formatTimestamp("2026-12-16T09:00:00Z")).toContain("2026");
  });
});
