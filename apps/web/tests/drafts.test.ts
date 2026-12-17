import { expect, it } from "vitest";
import { createLocalDraft, createDraftRepository, draftSchema } from "@/lib/persistence/drafts";
const scope = { ownerId: "citizen-ama", organizationId: null };
const draft = createLocalDraft(scope, "RW04", "Synthetic");
it("isolates drafts by identity and context across reopen and logout", async () => {
  const db = createDraftRepository(crypto.randomUUID());
  try {
    expect((await db.save(scope, draft)).ok).toBe(true);
    db.close();
    const other = { ...scope, ownerId: "citizen-kojo" };
    expect(await db.list(other)).toEqual({ ok: true, value: [] });
    expect(await db.list({ ...scope, organizationId: "org-inland" })).toEqual({
      ok: true,
      value: [],
    });
    expect(await db.save(other, { ...draft, ...other })).toEqual({ ok: false, reason: "scope" });
    expect(await db.list(scope)).toEqual({ ok: true, value: [draft] });
    expect(await db.clearOwner(scope.ownerId)).toEqual({ ok: true, value: 1 });
    expect(await db.list(scope)).toEqual({ ok: true, value: [] });
  } finally {
    await db.destroy();
  }
});
it("rejects secret fields and requires an accepted reference and timestamp", () => {
  expect(draftSchema.safeParse({ ...draft, credentials: "forbidden" }).success).toBe(false);
  expect(draftSchema.safeParse({ ...draft, sync: { state: "accepted" } }).success).toBe(false);
  for (const sync of [
    { state: "queued" },
    { state: "synchronizing" },
    { state: "failed", reason: "offline" },
    { state: "conflict", serverVersion: 2 },
  ]) {
    expect(draftSchema.parse({ ...draft, sync }).sync).toEqual(sync);
  }
});
