import { observation } from "@/features/reporting/observation";
import Dexie, { type EntityTable } from "dexie";
import { z } from "zod";
import { categoryIds } from "@/features/reporting/taxonomy";
export const draftSchema = z
  .object({
    id: z.string().uuid(),
    ownerId: z.string().min(1),
    organizationId: z.string().nullable(),
    categoryId: z.enum(categoryIds),
    note: z.string().max(2000),
    observation: observation.optional(),
    updatedAt: z.iso.datetime(),
    idempotencyKey: z.string().uuid(),
    sync: z.discriminatedUnion("state", [
      z.object({ state: z.literal("local-draft") }),
      z.object({ state: z.literal("queued") }),
      z.object({ state: z.literal("synchronizing") }),
      z.object({
        state: z.literal("accepted"),
        serverReference: z.string().min(1),
        acceptedAt: z.iso.datetime(),
      }),
      z.object({ state: z.literal("failed"), reason: z.string() }),
      z.object({ state: z.literal("conflict"), serverVersion: z.number().int().positive() }),
    ]),
  })
  .strict();
export type LocalDraft = z.infer<typeof draftSchema>;
export interface DraftScope {
  ownerId: string;
  organizationId: string | null;
}
export function createLocalDraft(
  scope: DraftScope,
  categoryId: LocalDraft["categoryId"],
  note: string,
): LocalDraft {
  return draftSchema.parse({
    ...scope,
    categoryId,
    note,
    id: crypto.randomUUID(),
    idempotencyKey: crypto.randomUUID(),
    updatedAt: new Date().toISOString(),
    sync: { state: "local-draft" },
  });
}
type PersistenceResult<T> =
  { ok: true; value: T } | { ok: false; reason: "unavailable" | "invalid" | "scope" };
class DraftDatabase extends Dexie {
  drafts!: EntityTable<LocalDraft, "id">;
  constructor(name: string) {
    super(name);
    this.version(1).stores({ drafts: "id, ownerId" });
  }
}
export function createDraftRepository(name = "roadwatch-foundation-drafts") {
  const db = new DraftDatabase(name);
  const matches = (d: LocalDraft, s: DraftScope) =>
    d.ownerId === s.ownerId && d.organizationId === s.organizationId;
  return {
    async save(scope: DraftScope, input: unknown): Promise<PersistenceResult<LocalDraft>> {
      const parsed = draftSchema.safeParse(input);
      if (!parsed.success) return { ok: false, reason: "invalid" };
      if (!matches(parsed.data, scope)) return { ok: false, reason: "scope" };
      try {
        return await db.transaction("rw", db.drafts, async () => {
          const existing = await db.drafts.get(parsed.data.id);
          if (existing && existing.idempotencyKey !== parsed.data.idempotencyKey)
            return { ok: false, reason: "invalid" } as const;
          if (existing && !matches(existing, scope)) return { ok: false, reason: "scope" } as const;
          await db.drafts.put(parsed.data);
          return { ok: true, value: parsed.data } as const;
        });
      } catch {
        return { ok: false, reason: "unavailable" };
      }
    },
    async list(scope: DraftScope): Promise<PersistenceResult<LocalDraft[]>> {
      try {
        const rows = await db.drafts.where("ownerId").equals(scope.ownerId).toArray();
        return {
          ok: true,
          value: rows.filter((d) => matches(d, scope) && draftSchema.safeParse(d).success),
        };
      } catch {
        return { ok: false, reason: "unavailable" };
      }
    },
    async remove(scope: DraftScope, id: string): Promise<boolean> {
      try {
        return await db.transaction("rw", db.drafts, async () => {
          const row = await db.drafts.get(id);
          if (!row || !matches(row, scope)) return false;
          await db.drafts.delete(id);
          return true;
        });
      } catch {
        return false;
      }
    },
    async clearOwner(ownerId: string): Promise<PersistenceResult<number>> {
      try {
        return { ok: true, value: await db.drafts.where("ownerId").equals(ownerId).delete() };
      } catch {
        return { ok: false, reason: "unavailable" };
      }
    },
    close: () => db.close({ disableAutoOpen: false }),
    destroy: () => db.delete(),
  };
}
// Citizen drafts contain no credentials or evidence blobs.
// Schema validation is not proof of service acceptance; future sync must verify it.
