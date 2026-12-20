import { z } from "zod";
import { incidentSchema } from "./models";
import type { ApiClient } from "@/services/api-client";
import { responseMetaSchema, pageInfoSchema, type ListRequest } from "@/services/contracts";
export const incidentPageSchema = z.object({
  data: z.array(
    incidentSchema
      .pick({ id: true, title: true, categoryId: true, stage: true, updatedAt: true })
      .strict(),
  ),
  meta: responseMetaSchema,
  page: pageInfoSchema,
});
export function createIncidentService(client: ApiClient) {
  return {
    list(filters: ListRequest = {}, signal?: AbortSignal) {
      const params = new URLSearchParams();
      for (const [key, value] of Object.entries(filters))
        if (value !== undefined) params.set(key, String(value));
      return client.request("/incidents?" + params.toString(), incidentPageSchema, { signal });
    },
  };
}
