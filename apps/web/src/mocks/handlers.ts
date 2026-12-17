import { createEntryFlow } from "./entry-flow";
import { entryRequest } from "./entry-contract";
import { http, HttpResponse } from "msw";
import { z } from "zod";
import { incidents, resolvePersona, fixtureTime, incidentFields } from "./fixtures";
import { evaluateAccess } from "@/features/authentication/access";
import { simulationTime, mockApiPath } from "@/config/environment";
import { draftSchema } from "@/lib/persistence/drafts";
import { categoryIds } from "@/features/reporting/taxonomy";

const listSchema = z.object({
  cursor: z.coerce.number().int().nonnegative().default(0),
  limit: z.coerce.number().int().min(1).max(100).default(20),
  categoryId: z.enum(categoryIds).optional(),
  sort: z.enum(["updatedAt:asc", "updatedAt:desc"]).default("updatedAt:desc"),
});
const error = (status: number) =>
  HttpResponse.json(
    { error: "synthetic-service-error" },
    { status, headers: { "x-correlation-id": "mock-correlation" } },
  );
export function createMockHandlers() {
  const entry = createEntryFlow();
  const accepted = new Map<string, { fingerprint: string; reference: string }>();
  return [
    http.post("*" + mockApiPath + "/entry", async ({ request }) => {
      const result = entryRequest.safeParse(await request.json());
      if (!result.success) return error(400);
      await new Promise((resolve) => setTimeout(resolve, 300));
      if (result.data.scenario === "error") return error(503);
      return HttpResponse.json(entry(result.data));
    }),
    http.get("*" + mockApiPath + "/incidents", ({ request }) => {
      const session = resolvePersona(
        request.headers.get("x-mock-persona"),
        request.headers.get("x-mock-organization"),
      );
      if (!session) return error(401);
      const org = request.headers.get("x-mock-organization");
      if (org !== (session.organizationId ?? "personal")) return error(403);
      const scenario = request.headers.get("x-mock-scenario") ?? "normal";
      if (scenario === "restricted") return error(403);
      if (scenario === "error") return error(503);
      if (scenario === "conflict") return error(409);
      const parsed = listSchema.safeParse(Object.fromEntries(new URL(request.url).searchParams));
      if (!parsed.success) return error(400);
      const { cursor, limit, categoryId, sort } = parsed.data;
      const scoped = incidents
        .filter(
          (i) =>
            evaluateAccess({
              session,
              permission:
                session.audience === "citizen" ? "citizen_infrastructure.view" : "incidents.view",
              target: {
                id: i.id,
                organizationId: session.audience === "citizen" ? null : i.organizationId,
                jurisdictionId: i.jurisdictionId,
              },
              fields: incidentFields,
              now: Date.parse(simulationTime),
              facts: { RESP: true, FIELDS: true },
            }).allowed,
        )
        .filter((i) => !categoryId || i.categoryId === categoryId)
        .toSorted((a, b) =>
          sort === "updatedAt:asc"
            ? a.updatedAt.localeCompare(b.updatedAt)
            : b.updatedAt.localeCompare(a.updatedAt),
        );
      const data =
        scenario === "empty"
          ? []
          : scoped
              .slice(cursor, cursor + limit)
              .map(({ id, title, categoryId, stage, updatedAt }) => ({
                id,
                title,
                categoryId,
                stage,
                updatedAt,
              }));
      return HttpResponse.json({
        data,
        page: {
          nextCursor:
            scenario === "empty" || cursor + limit >= scoped.length ? null : String(cursor + limit),
          total: scenario === "partial" ? null : scenario === "empty" ? 0 : scoped.length,
        },
        meta: {
          correlationId: "mock-correlation",
          asOf: fixtureTime,
          quality: scenario === "partial" || scenario === "stale" ? scenario : "complete",
          source: "synthetic",
        },
      });
    }),
    // Service-contract exercise only. No product reporting or background sync UI.
    http.post("*" + mockApiPath + "/draft-submissions", async ({ request }) => {
      const session = resolvePersona(request.headers.get("x-mock-persona"));
      if (!session || session.audience !== "citizen") return error(401);
      if (request.headers.get("x-mock-organization") !== "personal") return error(403);
      let input: unknown;
      try {
        input = await request.json();
      } catch {
        return error(400);
      }
      const draft = draftSchema.safeParse(input);
      if (!draft.success) return error(400);
      if (draft.data.ownerId !== session.identity.id || draft.data.organizationId !== null)
        return error(403);
      if (draft.data.sync.state !== "synchronizing") return error(409);
      const key = request.headers.get("idempotency-key");
      if (key !== draft.data.idempotencyKey) return error(400);
      if (request.headers.get("x-mock-scenario") === "conflict") return error(409);
      const fingerprint = JSON.stringify({
        categoryId: draft.data.categoryId,
        note: draft.data.note,
        id: draft.data.id,
      });
      const scopedKey = session.identity.id + ":" + key;
      const prior = accepted.get(scopedKey);
      if (prior && prior.fingerprint !== fingerprint) return error(409);
      const result = prior ?? { fingerprint, reference: "synthetic-accepted-" + draft.data.id };
      accepted.set(scopedKey, result);
      return HttpResponse.json(
        { serverReference: result.reference, acceptedAt: fixtureTime },
        { status: prior ? 200 : 201 },
      );
    }),
    http.all("*" + mockApiPath + "/*", () => error(404)),
  ];
}
