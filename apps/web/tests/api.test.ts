import { it, expect, describe } from "vitest";
import { createApiClient } from "@/services/api-client";
import { createIncidentService } from "@/features/incidents/service";
import { mockApiPath } from "@/config/environment";
import { z } from "zod";
import { createQueryClient, queryKeys } from "@/services/query-client";
import { createSessionStore } from "@/stores/session-store";
import { personas } from "@/mocks/fixtures";
const baseUrl = "http://localhost" + mockApiPath;
const client = (scenario = "normal", org = "org-coastal", persona = "officer") =>
  createApiClient({
    baseUrl,
    headers: () => ({
      "x-mock-persona": persona,
      "x-mock-organization": org,
      "x-mock-scenario": scenario,
    }),
  });
describe("MSW service contracts", () => {
  it("filters, paginates and discloses only scoped summary fields", async () => {
    const service = createIncidentService(client());
    const list = await service.list({ limit: 1, categoryId: "RW04", sort: "updatedAt:asc" });
    expect(list.data.map((i) => i.id)).toEqual(["incident-drain"]);
    expect(list.data[0]).not.toHaveProperty("reportIds");
    expect(list.data[0]).not.toHaveProperty("location");
    expect((await service.list({ categoryId: "RW01" })).data).toEqual([]);
    expect((await service.list({ cursor: "1" })).data).toEqual([]);
  });
  it.each(["empty", "partial", "stale"])("distinguishes %s", async (scenario) => {
    const page = await createIncidentService(client(scenario)).list();
    if (scenario === "empty") expect(page.data).toEqual([]);
    else expect(page.meta.quality).toBe(scenario);
    if (scenario === "partial") expect(page.page.total).toBeNull();
  });
  it.each([
    ["restricted", "forbidden"],
    ["error", "unavailable"],
    ["conflict", "conflict"],
  ])("normalizes %s", async (scenario, code) => {
    await expect(createIncidentService(client(scenario)).list()).rejects.toMatchObject({
      code,
      correlationId: "mock-correlation",
    });
  });
  it("rejects unknown identities and mismatched organizations", async () => {
    await expect(
      createIncidentService(client("normal", "org-inland")).list(),
    ).rejects.toMatchObject({ code: "forbidden" });
    await expect(
      createIncidentService(client("normal", "personal", "unknown")).list(),
    ).rejects.toMatchObject({ code: "unauthorized" });
  });
  it("rejects invalid payloads and handles cancellation", async () => {
    const service = createIncidentService(
      createApiClient({ baseUrl, fetcher: async () => Response.json({ data: null }) }),
    );
    await expect(service.list()).rejects.toMatchObject({ code: "validation" });
    const abort = new AbortController();
    abort.abort();
    await expect(createIncidentService(client()).list({}, abort.signal)).rejects.toMatchObject({
      code: "aborted",
    });
  });
  it("requires a matching idempotency key and conflicts on changed content", async () => {
    const draft = {
      id: crypto.randomUUID(),
      ownerId: "citizen-ama",
      organizationId: null,
      note: "Mock",
      updatedAt: new Date().toISOString(),
      categoryId: "RW04",
      idempotencyKey: crypto.randomUUID(),
      sync: { state: "synchronizing" },
    };
    const send = (note: string, key = draft.idempotencyKey) =>
      client("normal", "personal", "citizen").request(
        "/draft-submissions",
        z.object({ serverReference: z.string(), acceptedAt: z.iso.datetime() }),
        {
          method: "POST",
          headers: { "idempotency-key": key, "Content-Type": "application/json" },
          body: JSON.stringify({ ...draft, note }),
        },
      );
    await expect(send("Mock", "wrong")).rejects.toMatchObject({ status: 400 });
    const accepted = await send("Mock");
    expect(await send("Mock")).toEqual(accepted);
    await expect(send("Changed")).rejects.toMatchObject({ code: "conflict" });
  });
  it("cancels in-flight reads and clears old results on context change", async () => {
    const qc = createQueryClient(),
      store = createSessionStore(qc);
    store.getState().replace(personas.officer);
    const key = queryKeys.incidents(store.getState().session!, {});
    qc.setQueryData(key, ["private"]);
    let aborted = false;
    const pending = qc
      .fetchQuery({
        queryKey: [...key, "next"],
        queryFn: ({ signal }) =>
          new Promise<void>((resolve) =>
            signal.addEventListener("abort", () => {
              aborted = true;
              resolve();
            }),
          ),
      })
      .catch(() => undefined);
    store
      .getState()
      .replace({ ...personas.officer, organizationId: "org-inland", grants: [], memberships: [] });
    await pending;
    expect(aborted).toBe(true);
    expect(qc.getQueryData(key)).toBeUndefined();
    expect(queryKeys.incidents(store.getState().session!, {})).not.toEqual(key);
    store.getState().replace(null);
    expect(store.getState().session).toBeNull();
  });
});
