import { expect, test } from "vitest";
import { categoryIds } from "@/features/reporting/taxonomy";
import { catalogue } from "@/features/reporting/subtypes";
import { initial, submission } from "@/features/reporting/observation";
import { citizenService, permitted, countFor, suggestions } from "@/features/citizen/service";
import { createLocalDraft, createDraftRepository, type LocalDraft } from "@/lib/persistence/drafts";
import { personas } from "@/mocks/fixtures";
import { destination } from "@/features/authentication/destinations";
const citizen = personas.citizen;
const scope = { ownerId: citizen.identity.id, organizationId: null };
const draft = (): LocalDraft => ({
  ...createLocalDraft(scope, "RW01", ""),
  observation: {
    ...initial("RW01"),
    confirmed: true,
    road: "Castle Road",
    decision: "confirm",
    match: "castle",
  },
});
test("22 categories retain all examples without minting subtype identifiers", () => {
  expect(Object.keys(catalogue)).toEqual([...categoryIds]);
  expect(Object.values(catalogue).flatMap((c) => c.types)).toHaveLength(126);
  for (const category of categoryIds) {
    const o = { ...initial(category), road: "Sample Road", confirmed: true };
    expect(submission.safeParse(o).success).toBe(category !== "RW22");
    expect(submission.safeParse({ ...o, description: "Unlisted observation" }).success).toBe(true);
  }
});
test("geographic checks and stale category fields", () => {
  const sample = draft().observation!;
  for (const partial of [
    { lat: "-91", lng: "-1" },
    { lat: "0" },
    { confirmed: false },
    { subtype: "Blocked gutters" },
    { observed: "2099-12-31T23:59" },
  ])
    expect(submission.safeParse({ ...sample, ...partial }).success).toBe(false);
  expect(suggestions(sample).map((p) => p.id)).toEqual(["castle"]);
  expect(suggestions({ ...sample, road: "Unrelated Street" })).toHaveLength(0);
});
test("scoped writes reject other identities, absent permissions and unknown report IDs", () => {
  expect(permitted(personas.officer, "citizen_reports.view")).toBe(false);
  expect(permitted({ ...citizen, grants: [] }, "citizen_reports.view")).toBe(false);
  expect(permitted(citizen, "citizen_account.manage", "other")).toBe(false);
  expect(() =>
    citizenService(citizen).submit({ ...draft(), ownerId: "other" }, "normal"),
  ).toThrow();
  expect(() =>
    citizenService(citizen).update("report-two", "citizen_review.request", {
      kind: "Review",
      at: "",
      note: "",
    }),
  ).toThrow();
});
test("receipts are idempotent, different observations do not merge and confirmations are unique", () => {
  const api = citizenService(citizen),
    one = draft();
  expect(() => api.submit(one, "error")).toThrow();
  const receipt = api.submit(one, "normal");
  expect(receipt?.incidentId).toBe("castle");
  expect(api.submit(one, "normal")?.reference).toEqual(receipt?.reference);
  expect(
    api.submit({ ...one, observation: { ...one.observation!, description: "edited" } }, "normal"),
  ).toBeNull();
  expect(api.submit(draft(), "normal")?.id).not.toBe(receipt?.id);
  expect(countFor("castle")).toBe(1);
  for (const decision of ["different", "uncertain"] as const) {
    const record = draft();
    expect(
      api.submit(
        { ...record, observation: { ...record.observation!, decision, match: "" } },
        "normal",
      )?.incidentId,
    ).toBeNull();
  }
});
test("queued draft survives reopening and cannot be deleted from a second scope", async () => {
  const db = createDraftRepository(crypto.randomUUID());
  const record = draft();
  try {
    expect((await db.save(scope, { ...record, sync: { state: "queued" } })).ok).toBe(true);
    db.close();
    const rows = await db.list(scope);
    expect(rows.ok && rows.value[0].observation?.road).toBe("Castle Road");
    expect(await db.remove({ ...scope, ownerId: "other" }, record.id)).toBe(false);
    expect(await db.remove(scope, record.id)).toBe(true);
  } finally {
    await db.destroy();
  }
});
test("deep links allow known paths and discard injected destinations", () => {
  for (const p of ["reports/report-one", "explore/incidents/castle", "account", "notifications"])
    expect(destination("citizen", "/citizen/" + p)).toBe("/citizen/" + p);
  for (const path of [
    "//external",
    "/citizen/explore/incidents/../authority",
    "/citizen/reports/one?next=evil",
    "/authority",
  ])
    expect(destination("citizen", path)).toBe("/citizen");
});
